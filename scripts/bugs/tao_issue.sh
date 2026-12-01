#!/usr/bin/env bash
# Tạo nhãn HW05 và bốn issue BUG-70..BUG-73 trên d1nhnguyen/eshop-sut, rồi đính ảnh.
# Đã chạy một lần ngày 02/12/2026 (Claude chạy theo yêu cầu của sinh viên), tạo #116–#119. Script tự dừng nếu issue mới nhất không còn là #115, nên không tạo trùng.
# Cách đính ảnh giống HW03: `gh issue edit <số> --attach '<file>#<chú thích>'` (cần gh >= 2.102).
# Dùng:  scripts/bugs/tao_issue.sh          # chạy thật
#        DRY=1 scripts/bugs/tao_issue.sh    # chỉ in ra các lệnh sẽ chạy
set -euo pipefail
cd "$(dirname "$0")/../.."
R=d1nhnguyen/eshop-sut
run() { if [ "${DRY:-0}" = 1 ]; then printf 'SẼ CHẠY: %s\n' "$*" >&2; else "$@"; fi; }

[ "$(gh api user --jq .login)" = d1nhnguyen ] || { echo "gh đang dùng tài khoản khác d1nhnguyen: chạy 'gh auth switch -u d1nhnguyen' trước" >&2; exit 2; }
last=$(gh issue list -R $R --state all --limit 1 --json number --jq '.[0].number')
[ "$last" = 115 ] || { echo "Issue mới nhất là #$last, không phải #115: có issue mới từ lúc đối chiếu, kiểm lại số BUG-NN trước khi tạo" >&2; exit 2; }

gh label list -R $R --json name --jq '.[].name' | grep -qx HW05 || \
  run gh label create HW05 -R $R --color 0e8a16 --description "Bug và vấn đề hiệu năng tìm được trong HW05 (Performance Testing)"

mk() { # mk <file nháp> <ảnh#chú thích>...
  local f=$1; shift
  local body; body=$(mktemp)
  python3 scripts/bugs/noi_dung_issue.py --body "$f" > "$body"
  local title; title=$(python3 scripts/bugs/noi_dung_issue.py --title "$f")
  if [ "${DRY:-0}" = 1 ]; then echo "SẼ TẠO: $title  (nội dung $(wc -l < "$body") dòng, $# ảnh)"; return; fi
  local url; url=$(gh issue create -R $R --title "$title" --body-file "$body" --label HW05 --label bug)
  local n=${url##*/}
  local args=(); for a in "$@"; do args+=(--attach "$a"); done
  gh issue edit "$n" -R $R "${args[@]}" >/dev/null
  echo "$(basename "$f" .md) -> $url"
}

E=evidence/bugs
mk bugs/BUG-70_mat_khau_dang_ro.md \
   "$E/BUG-70_01_login_tra_mat_khau.png#BUG-70 ảnh 1: response của POST /api/login có trường password ở dạng rõ"
mk bugs/BUG-71_sql_injection_tim_kiem.md \
   "$E/BUG-71_01_loi_500.png#BUG-71 ảnh 1: dấu nháy đơn làm lộ lỗi SQLITE_ERROR, HTTP 500" \
   "$E/BUG-71_02_union_doc_users.png#BUG-71 ảnh 2: UNION đọc email và mật khẩu từ bảng users"
mk bugs/BUG-72_products_khong_can_token.md \
   "$E/BUG-72_01_post_khong_token.png#BUG-72 ảnh 1: /api/admin/users trả 401 nhưng POST /api/products không token trả 200" \
   "$E/BUG-72_02_put_delete_khong_token.png#BUG-72 ảnh 2: PUT và DELETE /api/products/6 không token đều trả 200"
mk bugs/BUG-73_PERF_qua_tai_tu_2600VU.md \
   "$E/BUG-73_01_response_times_over_time.png#BUG-73 ảnh 1: Response Times Over Time của lượt Stress (HTML report)" \
   "$E/BUG-73_02_active_threads_over_time.png#BUG-73 ảnh 2: Active Threads Over Time của lượt Stress, bậc thang 1000 tới 3000 VU" \
   "evidence/stress/09_summary_report_gui.png#BUG-73 ảnh 3: Summary Report của lượt Stress trong GUI JMeter" \
   "evidence/spike_vuot_nguong/05_giay126_cuoi_dinh_khong_loi.png#BUG-73 ảnh 4: giây 126 của Spike vượt ngưỡng, JMeter và htop cùng khung hình"
