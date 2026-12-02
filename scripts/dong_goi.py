#!/usr/bin/env python3
"""Xuất PDF và đóng gói bài nộp HW05.

    python3 scripts/dong_goi.py pdf     # xuất PDF cùng tên, cùng thư mục với sáu file Markdown chính
    python3 scripts/dong_goi.py zip     # dựng nop/ và file zip (chạy sau commit cuối và sau khi có git_log.txt)

PDF: pandoc (gfm -> html, nhúng ảnh) rồi Chrome headless in ra PDF. Trước khi chuyển, mọi liên kết tương đối
(không phải ảnh) được đổi thành link đầy đủ tới repo GitHub, vì PDF không mở được đường dẫn tương đối.

Zip: giữ nguyên cấu trúc thư mục của repo. Trong bản Markdown nằm trong zip, liên kết tương đối tới file có
trong zip được giữ nguyên; liên kết tới file không có trong zip được đổi thành link đầy đủ tới repo GitHub.
Ba file .jtl chính thức được nén gzip (mức 9, không ghi tên và giờ), không sửa nội dung.
"""
import gzip
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/d1nhnguyen/HW05_23120031"
MSSV, DIEM = "23120031", "089"
ZIP_NAME = f"{MSSV}_HW05_AI_Performance_{DIEM}.zip"
NOP = ROOT / "nop"
LIMIT = 20 * 1024 * 1024

MAIN_MD = ["README.md", "report/BAO_CAO_CHINH.md", "report/AI_AUDIT.md", "ai/AI_Critique.md",
           "ai/prompt_log.md", "bugs/00_danh_sach.md"]
OFFICIAL = [f"{MSSV}_{k}_20261201" for k in ("Load", "Stress", "Spike")]

# Nhóm "phụ" bị bỏ dần từ cuối lên nếu zip vượt 20 MB
BAT_BUOC = (
    ["README.md", "README.pdf", "git_log.txt", "report", "ai", "bugs", "data", ".claude/skills/eshop-perf-test",
     "test-plans/fragment_workflow.jmx", "test-plans/fragment_lockout.jmx",
     "evidence/hardware", "evidence/load", "evidence/stress", "evidence/spike", "evidence/bugs"]
    + [f"test-plans/{n}.jmx" for n in OFFICIAL]
    + [f"reports/{n}" for n in OFFICIAL]
)
PHU = ["scripts", "task3", "evidence/task3", "task2", "evidence/thi_nghiem_wal"]

LINK = re.compile(r"(!?)\[((?:[^\]\[]|\[[^\]]*\])*)\]\(([^)\s]+)\)")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


def tracked():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    files = set(out.splitlines())
    dirs = {str(p) for f in files for p in Path(f).parents if str(p) != "."}
    return files, dirs


def rewrite_links(text, md_rel, keep, files, dirs, warn):
    """keep(rel_path, is_image) -> True nếu liên kết tương đối tới rel_path được giữ nguyên."""
    md_dir = Path(md_rel).parent
    out, fence = [], None

    def sub(m):
        bang, label, target = m.groups()
        if re.match(r"^[a-z][a-z0-9+.-]*:|^#|^/", target, re.I):
            return m.group(0)
        path, _, frag = target.partition("#")
        rel = os.path.normpath(str(md_dir / path)) if path else md_rel
        if rel.startswith(".."):
            warn.append(f"{md_rel}: liên kết ra ngoài repo: {target}")
            return m.group(0)
        if keep(rel, bool(bang)):
            return m.group(0)
        if rel in files:
            kind = "raw" if bang else "blob"
        elif rel in dirs:
            kind = "tree"
        else:
            warn.append(f"{md_rel}: đích không có trong repo trên GitHub: {target}")
            return m.group(0)
        url = f"{REPO_URL}/{kind}/main/{rel}" + (f"#{frag}" if frag else "")
        return f"{bang}[{label}]({url})"

    for line in text.splitlines(keepends=True):
        m = FENCE.match(line)
        if m:
            mark = m.group(1)
            if fence is None:
                fence = mark
            elif mark[0] == fence[0] and len(mark) >= len(fence):
                fence = None
            out.append(line)
            continue
        if fence is not None:
            out.append(line)
            continue
        # không đụng vào phần trong dấu ` ... `
        parts = re.split(r"(`+[^`\n]*`+)", line)
        out.append("".join(p if p.startswith("`") else LINK.sub(sub, p) for p in parts))
    return "".join(out)


def build_pdf():
    files, dirs = tracked()
    css = ROOT / "scripts" / "pdf.css"
    warn = []
    for rel in MAIN_MD:
        src = ROOT / rel
        text = rewrite_links(src.read_text(encoding="utf-8"), rel,
                             lambda r, is_img: is_img and (ROOT / r).exists(), files, dirs, warn)
        title = next((l[2:].strip() for l in text.splitlines() if l.startswith("# ")), src.stem)
        with tempfile.TemporaryDirectory() as tmp:
            html = Path(tmp) / "doc.html"
            tmp_md = src.parent / f".{src.stem}.pdf_tmp.md"   # cùng thư mục để ảnh tương đối nhúng được
            tmp_md.write_text(text, encoding="utf-8")
            try:
                subprocess.run(["pandoc", tmp_md.name, "-f", "gfm", "-t", "html5", "-s", "--embed-resources", "--no-highlight",
                                "--css", str(css), "--metadata", f"pagetitle={title}", "-o", str(html)],
                               cwd=src.parent, check=True)
            finally:
                tmp_md.unlink()
            pdf = src.with_suffix(".pdf")
            subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                            f"--print-to-pdf={pdf}", f"file://{html}"], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"{pdf.relative_to(ROOT)}  {pdf.stat().st_size / 1024:.0f} KB")
    for w in warn:
        print("CẢNH BÁO:", w)


def copy_item(rel):
    src, dst = ROOT / rel, NOP / rel
    if not src.exists():
        sys.exit(f"thiếu {rel}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".*.pdf_tmp.md"))
    else:
        shutil.copy2(src, dst)


def stage(items):
    if NOP.exists():
        shutil.rmtree(NOP)
    NOP.mkdir()
    for rel in items:
        copy_item(rel)
    (NOP / "results").mkdir(exist_ok=True)
    for n in OFFICIAL:
        raw = ROOT / "results" / f"{n}.jtl"
        with raw.open("rb") as fi, (NOP / "results" / f"{n}.jtl.gz").open("wb") as fo:
            with gzip.GzipFile(filename="", mode="wb", fileobj=fo, compresslevel=9, mtime=0) as gz:
                shutil.copyfileobj(fi, gz)
    (NOP / "LINK_REPO_VA_VIDEO.txt").write_text(
        f"Repo GitHub (public): {REPO_URL}\n"
        "Video demo (YouTube unlisted): https://youtu.be/o-azgN8YThE\n"
        "Trang issue của SUT (nhãn HW05): https://github.com/d1nhnguyen/eshop-sut/issues?q=label%3AHW05\n",
        encoding="utf-8")
    files, dirs = tracked()
    warn, n_abs = [], 0
    for md in sorted(NOP.rglob("*.md")):
        rel = str(md.relative_to(NOP))
        old = md.read_text(encoding="utf-8")
        new = rewrite_links(old, rel, lambda r, is_img: (NOP / r).exists(), files, dirs, warn)
        if new != old:
            n_abs += 1
            md.write_text(new, encoding="utf-8")
    return warn, n_abs


def make_zip():
    out = ROOT / ZIP_NAME
    if out.exists():
        out.unlink()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(NOP.rglob("*")):
            if p.is_file():
                z.write(p, str(p.relative_to(NOP)))
    return out


def build_zip():
    for rel in MAIN_MD:
        if not (ROOT / rel).with_suffix(".pdf").exists():
            sys.exit(f"chưa có PDF của {rel}; chạy 'pdf' trước")
    phu, dropped = list(PHU), []
    while True:
        warn, n_abs = stage(BAT_BUOC + phu)
        out = make_zip()
        size = out.stat().st_size
        if size < LIMIT or not phu:
            break
        dropped.append(phu.pop())
    print(f"{out.name}: {size} byte = {size / 1024 / 1024:.2f} MB ({'đạt' if size < LIMIT else 'VƯỢT'} giới hạn 20 MB)")
    print(f"số file Markdown có liên kết được đổi sang link GitHub: {n_abs}")
    print("đã bỏ khỏi zip (nhóm phụ):", ", ".join(dropped) if dropped else "không")
    for w in warn:
        print("CẢNH BÁO:", w)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"pdf": build_pdf, "zip": build_zip}.get(cmd, lambda: sys.exit(__doc__))()
