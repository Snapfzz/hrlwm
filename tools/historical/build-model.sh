#!/usr/bin/env bash
# Dựng mô hình tầng thô và kiểm toàn bộ gói Đại Việt 1516–1631 từ đầu, theo thứ tự:
#   1. pack.py fetch       tải dữ liệu gói (asset phát hành, sha256 theo pack.lock.json)
#   2. build-records.py    tạo tầng thô từ packs/<pack>/sources/ (ghi đè records/)
#   3. pack.py verify      records/ và mọi tệp dữ liệu phải khớp pack.lock.json từng byte
#   4. lake build (core)
#   5. lake build (gói) và lake exe check (in dòng "Ledger total: N parameters" cuối cùng)
# Thoát khác 0 ở bước đầu tiên thất bại. Chạy từ bất kỳ thư mục nào.
#   bash tools/historical/build-model.sh
set -euo pipefail

case "${1:-}" in
  -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
esac

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PACK=dai-viet-1516-1631
cd "$ROOT"

if [[ -d "$HOME/.elan/bin" ]]; then
  export PATH="$HOME/.elan/bin:$PATH"
fi
command -v lake >/dev/null || { echo "[STOP] không thấy lake (cài elan trước)" >&2; exit 1; }

echo "== 1/5 tải dữ liệu gói"
python3 -I tools/historical/pack.py fetch --pack "$PACK"

echo "== 2/5 tầng thô"
python3 -I tools/historical/build-records.py

echo "== 3/5 kiểm khớp khóa"
python3 -I tools/historical/pack.py verify --pack "$PACK"

echo "== 4/5 lake build (core)"
(cd formal/core && lake build)

echo "== 5/5 lake build và lake exe check (gói)"
(cd "formal/packs/$PACK" && lake build && lake exe check)
