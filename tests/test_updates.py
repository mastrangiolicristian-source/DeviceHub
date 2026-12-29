"""Verifica e applicazione dei rilasci dal canale configurato."""

from __future__ import annotations

import hashlib
import json
import os
import stat
import zipfile
from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient

from devicehub import updates
from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.store import TelemetryStore
from devicehub.version import __version__

# Versione di prova del canale: sempre piu' recente di quella installata,
# cosi' il test resta valido a ogni aumento di versione della piattaforma.
TEST_RELEASE = f"{int(__version__.split('.')[0]) + 1}.0.0"


def test_backup_files_are_private(tmp_path):
    install = tmp_path / "install"
    source = install / "devicehub" / "version.py"
    source.parent.mkdir(parents=True)
    source.write_text('__version__ = "1.0.0"\n')
    source.chmod(0o644)
    backup_root = tmp_path / "backups" / "run"
    saved = updates._backup(
        [(Path("devicehub/version.py"), Path("devicehub/version.py"))],
        install,
        backup_root,
    )
    assert saved == [Path("devicehub/version.py")]
    copied = backup_root / "devicehub" / "version.py"
    assert stat.S_IMODE(copied.stat().st_mode) == 0o600


def package_zip(path: Path, version: str) -> str:
    with zipfile.ZipFile(path, "w") as bundle:
        bundle.writestr("devicehub/__init__.py", "")
        bundle.writestr("devicehub/version.py", f'__version__ = "{version}"\n')
        bundle.writestr("devicehub/nuovo.py", "NUOVO = True\n")
        bundle.writestr("README.md", "nuovo\n")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(tmp_path, version=TEST_RELEASE, checksum=None):
    install = tmp_path / "install"
    (install / "devicehub").mkdir(parents=True)
    (install / "devicehub" / "version.py").write_text('__version__ = "1.0.0"\n')
    (install / ".env").write_text("SEGRETO=1\n")
    archive = tmp_path / "release.zip"
    digest = package_zip(archive, version)
    manifest = tmp_path / "latest.json"
    manifest.write_text(
        json.dumps(
            {
                "version": version,
                "notes": "Rilascio di prova",
                "url": archive.as_uri(),
                "sha256": checksum or digest,
                "published_at": "2026-11-20",
            }
        )
    )
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "updates.db"),
        session_secret="k",
        update_url=manifest.as_uri(),
        update_dir=str(install),
    )
    store = TelemetryStore(settings.db_path)
    store.create_user("admin", "password-admin-1", "admin")
    store.create_user("manager", "password-manager-1", "manager")
    client = TestClient(create_app(settings, store))
    assert client.post(
        "/auth/login", json={"username": "admin", "password": "password-admin-1"}
    ).status_code == 200
    return client, store, install


def test_version_order():
    assert updates.is_newer("1.4.1", "1.4.0")
    assert updates.is_newer("v1.10.0", "1.9.9")
    assert not updates.is_newer("1.4", "1.4.0")
    assert not updates.is_newer("1.3.9", "1.4.0")


def test_check_and_apply_update(tmp_path):
    client, store, install = build(tmp_path)

    configured = client.get("/updates").json()
    assert configured["configured"] is True
    assert configured["current"] == __version__

    checked = client.post("/updates/check")
    assert checked.status_code == 200
    assert checked.json()["available"] is True
    assert checked.json()["latest"] == TEST_RELEASE
    assert "Rilascio di prova" in checked.json()["notes"]
    assert store.admin_actions()[0]["action"] == "update_check"

    applied = client.post("/updates/apply", json={"restart": False})
    assert applied.status_code == 200
    payload = applied.json()
    assert payload["version"] == TEST_RELEASE
    assert payload["restart"] is False
    assert payload["installed"] >= 3
    assert (install / "devicehub" / "version.py").read_text() == f'__version__ = "{TEST_RELEASE}"\n'
    assert (install / "devicehub" / "nuovo.py").read_text() == "NUOVO = True\n"
    assert (install / ".env").read_text() == "SEGRETO=1\n"
    assert store.admin_actions()[0]["action"] == "update_apply"

    # Il backup conserva la versione sostituita, fuori dalla cartella copiata.
    backup = Path(payload["backup"])
    assert backup.parent == install / "updates" / "backups"
    assert (backup / "devicehub" / "version.py").read_text() == '__version__ = "1.0.0"\n'

    # Canale allineato alla versione installata: nessun aggiornamento.
    manifest = json.loads((tmp_path / "latest.json").read_text())
    manifest["version"] = __version__
    (tmp_path / "latest.json").write_text(json.dumps(manifest))
    again = client.post("/updates/apply", json={"restart": False})
    assert again.status_code == 409


def test_failed_copy_restores_previous_files(tmp_path):
    client, _, install = build(tmp_path)
    # Un file dove la release vuole una cartella fa fallire la copia a meta'.
    (install / "devicehub" / "already.py").write_text("VECCHIO\n")
    (install / "devicehub" / "tools").write_text("file, non cartella\n")
    blocked = tmp_path / "blocked.zip"
    with zipfile.ZipFile(blocked, "w") as bundle:
        bundle.writestr("devicehub/__init__.py", "")
        bundle.writestr("devicehub/already.py", "NUOVO\n")
        bundle.writestr("devicehub/tools/x.py", "x = 1\n")
        bundle.writestr("devicehub/version.py", '__version__ = "1.7.0"\n')
    manifest = json.loads((tmp_path / "latest.json").read_text())
    manifest["url"] = blocked.as_uri()
    manifest["sha256"] = hashlib.sha256(blocked.read_bytes()).hexdigest()
    (tmp_path / "latest.json").write_text(json.dumps(manifest))

    response = client.post("/updates/apply", json={"restart": False})

    assert response.status_code == 400
    assert "ripristinati" in response.json()["detail"]
    assert (install / "devicehub" / "already.py").read_text() == "VECCHIO\n"
    assert (install / "devicehub" / "version.py").read_text() == '__version__ = "1.0.0"\n'
    # I file gia' copiati dalla release difettosa vengono rimossi.
    assert not (install / "devicehub" / "nuovo.py").exists()
    assert not (install / "devicehub" / "__init__.py").exists()
    assert (install / "devicehub" / "tools").is_file()
    backups = list((install / "updates" / "backups").iterdir())
    assert len(backups) == 1
    assert (backups[0] / "devicehub" / "version.py").read_text() == '__version__ = "1.0.0"\n'
    assert (backups[0] / "devicehub" / "already.py").read_text() == "VECCHIO\n"


def test_invalid_python_is_refused_before_copy(tmp_path):
    client, _, install = build(tmp_path)
    manifest = json.loads((tmp_path / "latest.json").read_text())
    bad = tmp_path / "bad.zip"
    with zipfile.ZipFile(bad, "w") as bundle:
        bundle.writestr("devicehub/version.py", "def rotto(:\n")
    manifest["url"] = bad.as_uri()
    manifest["sha256"] = hashlib.sha256(bad.read_bytes()).hexdigest()
    (tmp_path / "latest.json").write_text(json.dumps(manifest))

    response = client.post("/updates/apply", json={"restart": False})

    assert response.status_code == 400
    assert "non valido" in response.json()["detail"]
    assert (install / "devicehub" / "version.py").read_text() == '__version__ = "1.0.0"\n'
    assert not (install / "updates").exists()


def test_backup_pruning_uses_modification_time(tmp_path):
    root = tmp_path / "backups"
    names = ["1.2.0-1", "1.3.0-1", "1.4.0-1", "1.6.5-1", "1.7.0-1", "1.10.0-1"]
    for index, name in enumerate(names):
        folder = root / name
        folder.mkdir(parents=True)
        stamp = 1_700_000_000 + index
        os.utime(folder, (stamp, stamp))

    updates._prune_backups(root)

    remaining = sorted(
        (entry for entry in root.iterdir()), key=lambda entry: entry.stat().st_mtime
    )
    # Il più vecchio per data sparisce; "1.10.0", che lessicograficamente
    # verrebbe prima di "1.4.0", resta perché è il più recente.
    assert [entry.name for entry in remaining] == names[1:]
    assert len(remaining) == updates.BACKUP_KEEP


def test_checksum_mismatch_is_refused(tmp_path):
    client, _, install = build(tmp_path, checksum="0" * 64)

    response = client.post("/updates/apply", json={"restart": False})

    assert response.status_code == 400
    assert "checksum" in response.json()["detail"]
    assert (install / "devicehub" / "version.py").read_text() == '__version__ = "1.0.0"\n'


def test_unsafe_archive_is_refused(tmp_path):
    client, _, install = build(tmp_path)
    manifest = json.loads((tmp_path / "latest.json").read_text())
    evil = tmp_path / "evil.zip"
    with zipfile.ZipFile(evil, "w") as bundle:
        bundle.writestr("devicehub/version.py", '__version__ = "9.9.9"\n')
        bundle.writestr("../fuori.txt", "no\n")
    manifest["url"] = evil.as_uri()
    manifest["sha256"] = hashlib.sha256(evil.read_bytes()).hexdigest()
    (tmp_path / "latest.json").write_text(json.dumps(manifest))

    response = client.post("/updates/apply", json={"restart": False})

    assert response.status_code == 400
    assert "sicuro" in response.json()["detail"]
    assert not (tmp_path / "fuori.txt").exists()
    assert (install / "devicehub" / "version.py").read_text() == '__version__ = "1.0.0"\n'


def test_only_admin_manages_updates(tmp_path):
    client, *_ = build(tmp_path)
    assert client.post(
        "/auth/login", json={"username": "manager", "password": "password-manager-1"}
    ).status_code == 200

    assert client.get("/updates").status_code == 403
    assert client.post("/updates/check").status_code == 403
    assert client.post("/updates/apply", json={"restart": False}).status_code == 403
