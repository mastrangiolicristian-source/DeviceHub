"""Permessi dei file sensibili: database, chiave di firma e backup.

Un database o una chiave leggibili dagli altri utenti locali espongono
telemetria e capacita' di firma a chiunque abbia accesso alla macchina.
DeviceHub crea questi file e li riporta a `600` a ogni apertura, cosi' il
permesso non dipende dalla `umask` del processo (in produzione l'unita'
systemd imposta comunque `UMask=0077`).
"""

from __future__ import annotations

import logging
import os
import stat
from pathlib import Path

log = logging.getLogger(__name__)

PRIVATE_FILE_MODE = stat.S_IRUSR | stat.S_IWUSR  # 0o600


def restrict(path: str | Path, mode: int = PRIVATE_FILE_MODE) -> None:
    """Porta `path` a `mode`; un filesystem che non lo consente non ferma il servizio."""
    file = Path(path)
    try:
        if stat.S_IMODE(file.stat().st_mode) != mode:
            os.chmod(file, mode)
    except FileNotFoundError:
        # File laterali (`-wal`, `-shm`) o database non ancora creati.
        return
    except OSError as error:
        log.warning("permessi non impostati su %s: %s", file, error)
