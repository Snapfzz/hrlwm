#!/usr/bin/env bash
# Build the raw-layer model and check the whole Dai Viet 1516-1631 pack from scratch, in this order:
#   1. pack.py fetch        download the pack data (release asset, sha256 from pack.lock.json)
#   2. build-records.py     build the raw layer from packs/<pack>/sources/ (overwrites records/), write the gap rows
#   3. quote-ladder.py      run the quote ladder over the pack's quotes (exit 1 on a quote not found)
#   4. manifest + reproduce hash inputs and outputs of steps 2-3 into build/<pack>/manifest.json, rebuild them in a
#                           scratch directory and compare (exit 1 on any difference)
#   5. pack.py verify       records/ and every data file must match pack.lock.json byte for byte
#   6. gen check, world     the committed generated Lean equals a fresh generation; the pack world's references check
#   7. rederive             the independent Rust derivation of the raw layer matches every record (needs cargo; skipped
#                           with a notice when cargo is absent)
#   8. lake build (core)
#   9. lake build (pack, and DaiVietGen: the executed cross-checks), hrlwm audit all (lint and axioms of every proved theorem)
#  10. lake exe check (prints "Ledger total: N parameters" last)
# Exits non-zero at the first failing step. Run from any directory.
#   bash packages/tools/historical/build-model.sh
set -euo pipefail

case "${1:-}" in
  -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
esac

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
PACK=dai-viet-1516-1631
cd "$ROOT"

if [[ -d "$HOME/.elan/bin" ]]; then
  export PATH="$HOME/.elan/bin:$PATH"
fi
command -v lake >/dev/null || { echo "[STOP] lake not found (install elan first)" >&2; exit 1; }

echo "== 1/10 fetch pack data"
python3 -I packages/tools/historical/pack.py fetch --pack "$PACK"

echo "== 2/10 raw layer"
python3 -I packages/tools/historical/build-records.py

echo "== 3/10 quote ladder"
python3 -I packages/tools/historical/quote-ladder.py --pack "$PACK"

echo "== 4/10 manifest and reproduce"
PYTHONPATH="$ROOT/packages/python" python3 -m hrlwm manifest write --pack "$PACK"
PYTHONPATH="$ROOT/packages/python" python3 -m hrlwm reproduce --pack "$PACK"

echo "== 5/10 check against the lock"
python3 -I packages/tools/historical/pack.py verify --pack "$PACK"

echo "== 6/10 generated Lean in sync, pack world references"
PYTHONPATH="$ROOT/packages/python" python3 -m hrlwm gen check --pack "$PACK"
PYTHONPATH="$ROOT/packages/python" python3 -m hrlwm world check --pack "$PACK"

echo "== 7/10 rederive (Rust vs Python raw layer)"
if command -v cargo >/dev/null; then
  PYTHONPATH="$ROOT/packages/python" python3 -m hrlwm rederive --pack "$PACK"
else
  echo "[skip] cargo not found: the independent re-derivation was not run"
fi

echo "== 8/10 lake build (core)"
(cd packages/formal/core && lake build)

echo "== 9/10 lake build (pack) and audit"
(cd "packages/formal/packs/$PACK" && lake build && lake build DaiVietGen)
PYTHONPATH="$ROOT/packages/python" python3 -m hrlwm audit all --pack "$PACK"

echo "== 10/10 lake exe check (pack)"
(cd "packages/formal/packs/$PACK" && lake exe check)
