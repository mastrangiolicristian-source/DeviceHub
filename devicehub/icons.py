"""Famiglia unica di icone outline (griglia 24 px, tratto 1,5 px).

Le icone sono decorative nel markup: ogni comando importante conserva una
etichetta testuale o un nome accessibile sul pulsante che le contiene.
"""

from __future__ import annotations

PATHS = {
    "dashboard": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    "map": '<path d="M12 21s7-5.4 7-11a7 7 0 1 0-14 0c0 5.6 7 11 7 11Z"/><circle cx="12" cy="10" r="2.4"/>',
    "fleet": '<path d="M3 7h11v9H3zM14 10h4l3 3v3h-7z"/><circle cx="7" cy="18" r="2"/><circle cx="18" cy="18" r="2"/>',
    "census": '<path d="M5.5 18a9 9 0 0 1 13 0M8.5 14.5a5 5 0 0 1 7 0"/><circle cx="12" cy="19" r="1"/><path d="M12 3v6"/>',
    "soc": '<path d="M12 3l9 16H3z"/><path d="M12 9v5"/><circle cx="12" cy="17" r="1"/>',
    "report": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>',
    "maintenance": '<path d="M14.5 6.5a4 4 0 0 0 5 5L11 20l-4 1 1-4z"/><path d="M14.5 6.5l2-2a4 4 0 0 1 3 3l-2 2"/>',
    "driving": '<path d="M4 16a8 8 0 1 1 16 0"/><path d="M12 16l4-4"/><circle cx="12" cy="16" r="1.5"/>',
    "safety": '<path d="M12 3l7 3v6c0 4.2-2.8 7.3-7 9-4.2-1.7-7-4.8-7-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "solutions": '<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="8" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/><path d="M17 13v8M13 17h8"/>',
    "branding": '<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="8" cy="9" r="1.5"/><path d="M4 17l5-5 4 4 3-3 4 4"/>',
    "system": '<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>',
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5.5a3 3 0 0 1 0 5.8M17 20a6 6 0 0 0-2-4.5"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "spatial": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 12l9 5 9-5"/><path d="M3 16l9 5 9-5"/>',
    "view": '<rect x="3" y="4" width="18" height="12" rx="2.5"/><path d="M8 20h8M12 16v4"/>',
    "dossier": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "video": '<rect x="3" y="6" width="12" height="12" rx="2"/><path d="M15 10l6-3v10l-6-3z"/>',
    "logistics": '<path d="M5 21V5a2 2 0 0 1 2-2h6v18"/><path d="M13 9h4a2 2 0 0 1 2 2v10"/><path d="M3 21h18M8 7h2M8 11h2"/>',
    "missions": '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h5a3 3 0 0 0 3-3V9M4 12h4"/>',
    "compliance": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 13l2 2 3-4"/>',
    "moon": '<path d="M19.2 14.6A7.8 7.8 0 0 1 9.4 4.8a7.9 7.9 0 1 0 9.8 9.8Z"/>',
    "bell": '<path d="M6 16V11a6 6 0 1 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',
    "bell-off": '<path d="M6 16V11a6 6 0 0 1 9.6-5M18 11v5l2 2H6"/><path d="M4 4l16 16M10 21h4"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "more": '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "check": '<path d="M5 12l5 5 9-10"/>',
}


def icon(name: str, extra_class: str = "") -> str:
    """Restituisce l'SVG outline coerente; solleva KeyError su nomi ignoti."""
    body = PATHS[name]
    classes = "ui-ico" + (f" {extra_class}" if extra_class else "")
    return (
        f'<svg class="{classes}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true" focusable="false">'
        f"{body}</svg>"
    )


ICONS = {name: icon(name) for name in PATHS}
