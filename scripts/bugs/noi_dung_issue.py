#!/usr/bin/env python3
"""In ra tiêu đề và nội dung dán được của một bản nháp issue trong bugs/.

Dùng:  python3 scripts/bugs/noi_dung_issue.py bugs/BUG-72_products_khong_can_token.md            # in tiêu đề rồi nội dung
       python3 scripts/bugs/noi_dung_issue.py --title bugs/BUG-72_products_khong_can_token.md    # chỉ tiêu đề
       python3 scripts/bugs/noi_dung_issue.py --body  bugs/BUG-72_products_khong_can_token.md | xclip -selection clipboard

Nội dung = file nháp bỏ đi: dòng chú thích <!-- ... --> ở đầu, dòng **Tiêu đề:**, dòng **Nhãn:**,
và mục "Ảnh cần đính kèm" (đó là ghi chú cho người tạo issue; ảnh được kéo vào bằng tay trên GitHub).
Script chỉ đọc file và in ra màn hình; nó không gọi GitHub.
"""
import re
import sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
mode = next((a for a in sys.argv[1:] if a.startswith("--")), "")
if len(args) != 1:
    sys.exit(__doc__)
text = open(args[0], encoding="utf-8").read()
title = re.search(r"^\*\*Tiêu đề:\*\* (.*)$", text, re.M).group(1).strip()
body = re.sub(r"^<!--.*?-->\n", "", text, flags=re.S)
body = re.sub(r"^\*\*Tiêu đề:\*\*.*\n", "", body, flags=re.M)
body = re.sub(r"^\*\*Nhãn:\*\*.*\n", "", body, flags=re.M)
body = re.sub(r"^## Ảnh cần đính kèm.*", "", body, flags=re.S | re.M)
body = re.sub(r"\n{3,}", "\n\n", body).strip() + "\n\n## Ảnh\n\n"
if mode == "--title":
    print(title)
elif mode == "--body":
    print(body, end="")
else:
    print("TIÊU ĐỀ:\n" + title + "\n\nNỘI DUNG:\n" + body)
