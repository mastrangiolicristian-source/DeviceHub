"""Controllo di sintassi del JavaScript delle pagine servite.

Un errore di sintassi in un unico letterale uccide tutto lo script della
pagina: i pulsanti smettono di funzionare senza messaggi visibili. Questo test
esegue `node --check` sui blocchi inline, quando node e' disponibile.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from devicehub.api import create_app
from devicehub.config import Settings
from devicehub.store import TelemetryStore

NODE = shutil.which("node")


def client_for(tmp_path) -> TestClient:
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "js.db"),
        session_secret="k",
        environment="demo",
    )
    return TestClient(create_app(settings, TelemetryStore(settings.db_path)))


def inline_scripts(html: str) -> str:
    return "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))


@pytest.mark.skipif(NODE is None, reason="node non disponibile")
@pytest.mark.parametrize("path", ["/", "/controllo", "/login", "/report/1", "/verify"])
def test_inline_script_syntax(tmp_path, path):
    html = client_for(tmp_path).get(path).text
    code = inline_scripts(html)
    assert code.strip(), f"nessuno script inline in {path}"

    script = tmp_path / "page.js"
    script.write_text(code, encoding="utf-8")
    result = subprocess.run(
        [NODE, "--check", str(script)], capture_output=True, text=True
    )

    assert result.returncode == 0, f"sintassi non valida in {path}:\n{result.stderr}"


def test_alert_rows_fall_back_to_vehicle_position(tmp_path):
    html = client_for(tmp_path).get("/").text

    # Gli allarmi conservano la posizione solo per SOS: la riga SOC usa
    # l'ultima posizione del mezzo e, con la privacy, non crea link rotti.
    assert "function alertPosition(" in html
    assert "device.privacy_mode" in html
    assert "posizione oscurata (privacy)" in html


def test_no_duplicate_element_ids(tmp_path):
    html = client_for(tmp_path).get("/").text

    ids = re.findall(r'id="([A-Za-z0-9_-]+)"', html)
    duplicates = {value for value in ids if ids.count(value) > 1}

    assert duplicates == set()
