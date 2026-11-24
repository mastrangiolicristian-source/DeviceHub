#!/usr/bin/env bash
# Costruisce l'archivio di rilascio dal commit corrente, con checksum e
# controlli di igiene: nessun segreto, database o cartella di lavoro locale
# deve finire nel pacchetto distribuito.
#
# Uso: ./scripts/build-release.sh
# Esito 0 = pacchetto pronto in dist/; esito 1 = albero sporco o controllo
# d'igiene fallito (in quel caso l'archivio viene rimosso).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

DIST="dist"
ARCHIVE="$DIST/devicehub-release.zip"
CHECKSUM="$ARCHIVE.sha256"
NAME="$(basename "$ARCHIVE")"

# Nomi che non devono mai entrare nel pacchetto.
FORBIDDEN='(^|/)\.env($|\.)|\.pem$|\.key$|\.db$|\.db-wal$|\.db-shm$|(^|/)artifacts/|(^|/)\.venv/|__pycache__|(^|/)dist/|\.pytest_cache/'

say() { printf '%s\n' "$*"; }
fail() { printf 'ERRORE: %s\n' "$*" >&2; exit 1; }

# 1. Albero Git pulito: si rilascia solo cio' che e' committato.
say "[1/6] Controllo dell'albero Git..."
if [ -n "$(git status --porcelain)" ]; then
    git status --short >&2
    fail "l'albero Git non e' pulito: committare o ripristinare le modifiche"
fi
COMMIT="$(git rev-parse --short HEAD)"
say "      albero pulito, commit $COMMIT"

# 2. Cartella di uscita.
say "[2/6] Preparazione di $DIST/..."
mkdir -p "$DIST"

# 3. Archivio dal commit corrente (solo file tracciati).
say "[3/6] Creazione di $ARCHIVE..."
rm -f "$ARCHIVE" "$CHECKSUM"
git archive --format=zip -o "$ARCHIVE" HEAD
[ -s "$ARCHIVE" ] || fail "archivio vuoto: $ARCHIVE"

# 4. Checksum SHA-256 accanto all'archivio.
say "[4/6] Calcolo del checksum SHA-256..."
if command -v sha256sum >/dev/null 2>&1; then
    HASH="$(sha256sum "$ARCHIVE" | awk '{print $1}')"
elif command -v shasum >/dev/null 2>&1; then
    HASH="$(shasum -a 256 "$ARCHIVE" | awk '{print $1}')"
else
    fail "serve sha256sum oppure shasum"
fi
printf '%s  %s\n' "$HASH" "$NAME" > "$CHECKSUM"
if command -v sha256sum >/dev/null 2>&1; then
    ( cd "$DIST" && sha256sum -c "$NAME.sha256" >/dev/null ) \
        || fail "il checksum non corrisponde all'archivio appena creato"
fi

# 5. Igiene: elenco delle voci e ricerca dei nomi vietati.
say "[5/6] Controlli di igiene sull'archivio..."
ENTRIES="$(mktemp)"
trap 'rm -f "$ENTRIES"' EXIT
if command -v unzip >/dev/null 2>&1; then
    unzip -Z1 "$ARCHIVE" > "$ENTRIES"
elif command -v python3 >/dev/null 2>&1; then
    python3 - "$ARCHIVE" > "$ENTRIES" <<'PY'
import sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as archive:
    for name in archive.namelist():
        print(name)
PY
else
    fail "serve unzip oppure python3 per leggere l'archivio"
fi

COUNT="$(wc -l < "$ENTRIES" | tr -d ' ')"
[ "$COUNT" -gt 0 ] || fail "archivio senza voci"

if OFFENDERS="$(grep -Ei "$FORBIDDEN" "$ENTRIES")"; then
    printf '%s\n' "$OFFENDERS" >&2
    rm -f "$ARCHIVE" "$CHECKSUM"
    fail "l'archivio contiene file che non devono essere distribuiti (rimosso)"
fi
say "      nessun .env, .pem, .key, .db/-wal/-shm, artifacts/, .venv/, dist/ o __pycache__"

# 6. Report finale.
BYTES="$(wc -c < "$ARCHIVE" | tr -d ' ')"
say "[6/6] Pacchetto pronto."
say ""
say "  commit    : $COMMIT"
say "  archivio  : $ROOT/$ARCHIVE"
say "  checksum  : $ROOT/$CHECKSUM"
say "  voci      : $COUNT"
say "  dimensione: $BYTES byte"
say "  sha256    : $HASH"
say ""
say "Sul VPS, dalla cartella dell'archivio: sha256sum -c $NAME.sha256"
