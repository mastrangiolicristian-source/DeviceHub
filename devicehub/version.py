"""Versione della piattaforma, usata da /health e dal controllo aggiornamenti."""

import os

__version__ = "1.4.2"

# Nomi delle variabili che portano il commit servito, in ordine di priorita'.
# Su Render `RENDER_GIT_COMMIT` e' impostata a build time e resta leggibile a
# runtime; gli altri deploy possono impostare `DEVICEHUB_COMMIT` o `GIT_COMMIT`.
_COMMIT_VARS = ("DEVICEHUB_COMMIT", "GIT_COMMIT", "RENDER_GIT_COMMIT", "COMMIT_SHA")


def build_commit() -> str:
    """Commit git del pacchetto in esecuzione, o ``unknown`` se non dichiarato."""
    for name in _COMMIT_VARS:
        value = os.environ.get(name, "").strip()
        if value:
            return value[:64]
    return "unknown"


def short_commit(length: int = 7) -> str:
    """Commit abbreviato per l'etichetta di build in dashboard."""
    commit = build_commit()
    if commit == "unknown":
        return commit
    return commit[:length]
