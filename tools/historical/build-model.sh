#!/usr/bin/env bash
# Build the raw-layer model and check the whole Dai Viet 1516-1631 pack from scratch, in this order:
#   1. pack.py fetch        download the pack data (release asset, sha256 from pack.lock.json)
#   2. build-records.py     build the raw layer from packs/<pack>/sources/ (overwrites records/), write the gap rows
#   3. quote-ladder.py      run the quote ladder over the pack's quotes (exit 1 on a quote not found)
#   4. manifest + reproduce hash inputs and outputs of steps 2-3 into build/<pack>/manifest.json, rebuild them in a
#                           scratch directory and compare (exit 1 on any difference)
#   5. pack.py verify       records/ and every data file must match pack.lock.json byte for byte
#   6. lake build (core)
#   7. lake build (pack) and lake exe check (prints "Ledger total: N parameters" last)
# Exits non-zero at the first failing step. Run from any directory.
#   bash tools/historical/build-model.sh
set -euo pipefail

case "${1:-}" in
  -h|--help) sed -n '2,14p' "$0"; exit 0 ;;
esac

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PACK=dai-viet-1516-1631
cd "$ROOT"

if [[ -d "$HOME/.elan/bin" ]]; then
  export PATH="$HOME/.elan/bin:$PATH"
fi
command -v lake >/dev/null || { echo "[STOP] lake not found (install elan first)" >&2; exit 1; }

echo "== 1/7 fetch pack data"
python3 -I tools/historical/pack.py fetch --pack "$PACK"

echo "== 2/7 raw layer"
python3 -I tools/historical/build-records.py

echo "== 3/7 quote ladder"
python3 -I tools/historical/quote-ladder.py --pack "$PACK"

echo "== 4/7 manifest and reproduce"
PYTHONPATH="$ROOT/python" python3 -m hrlwm manifest write --pack "$PACK"
PYTHONPATH="$ROOT/python" python3 -m hrlwm reproduce --pack "$PACK"

echo "== 5/7 check against the lock"
python3 -I tools/historical/pack.py verify --pack "$PACK"

echo "== 6/7 lake build (core)"
(cd formal/core && lake build)

echo "== 7/7 lake build and lake exe check (pack)"
(cd "formal/packs/$PACK" && lake build && lake exe check)
