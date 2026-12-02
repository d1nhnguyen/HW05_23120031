#!/usr/bin/env python3
"""Xuất PDF và đóng gói bài nộp HW05.

    python3 scripts/dong_goi.py pdf     # xuất PDF cùng tên, cùng thư mục với sáu file Markdown chính
    python3 scripts/dong_goi.py zip     # dựng nop/ và file zip (chạy sau commit cuối và sau khi có git_log.txt)

PDF: pandoc (gfm -> html, nhúng ảnh) rồi Chrome headless in ra PDF. Trước khi chuyển, mọi liên kết tương đối
(không phải ảnh) được đổi thành link đầy đủ tới repo GitHub, vì PDF không mở được đường dẫn tương đối.

Zip: giữ nguyên cấu trúc thư mục của repo. Trong bản Markdown nằm trong zip, liên kết tương đối tới file có
trong zip được giữ nguyên; liên kết tới file không có trong zip được đổi thành link đầy đủ tới repo GitHub.
Ba file .jtl chính thức được nén gzip bằng `pigz -11 -n` (định dạng gzip chuẩn, giải nén bằng gunzip);
script giải nén lại và so SHA-256 với bản thô. Ảnh PNG trong zip là bản giảm còn 128 màu, giữ nguyên tên và
kích thước; ảnh gốc nằm ở repo. Cả hai việc này chỉ để zip nhỏ hơn 20 MB.
"""
import hashlib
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
LIMIT = 20_000_000   # 20 MB tính theo hệ thập phân, chặt hơn 20 MiB
PNG_COLORS = 128

MAIN_MD = ["README.md", "report/BAO_CAO_CHINH.md", "report/AI_AUDIT.md", "ai/AI_Critique.md",
           "ai/prompt_log.md", "bugs/00_danh_sach.md"]
OFFICIAL = [f"{MSSV}_{k}_20261201" for k in ("Load", "Stress", "Spike")]

# Nhóm "phụ" bị bỏ dần từ cuối lên nếu zip vượt 20 MB
BAT_BUOC = (
    ["README.md", "README.pdf", "git_log.txt", "report", "ai", "bugs", "data", ".claude/skills/eshop-perf-test",
     "test-plans/fragment_workflow.jmx", "test-plans/fragment_lockout.jmx",
     "evidence/hardware", "evidence/load", "evidence/stress", "evidence/spike"]
    + [f"test-plans/{n}.jmx" for n in OFFICIAL]
    + [f"reports/{n}" for n in OFFICIAL]
)
PHU = ["scripts", "task3", "task2", "evidence/task3", "evidence/bugs", "evidence/thi_nghiem_wal"]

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
        # không đụng vào liên kết nằm TRONG một đoạn mã `...`; nhãn liên kết có chứa `...` thì vẫn xử lý
        spans = [m.span() for m in re.finditer(r"(`+)[^`\n]*?\1", line)]
        inside = lambda pos: any(a < pos < b for a, b in spans)
        out.append(LINK.sub(lambda m: m.group(0) if inside(m.start()) else sub(m), line))
    return "".join(out)


def shrink_images(text, md_dir, tmp):
    """Ảnh nhúng vào PDF: bản JPEG rộng tối đa 900 px; ảnh quá cao được cắt thành nhiều khúc vừa trang giấy
    để chữ trong ảnh vẫn đọc được (chỉ cắt cho PDF, file ảnh không đổi)."""
    from PIL import Image
    W, H = 900, 1170

    def sub(m):
        label, target = m.group(1), m.group(2)
        src = md_dir / target
        if re.match(r"^[a-z]+:", target) or not src.exists():
            return m.group(0)
        im = Image.open(src).convert("RGB")
        if im.width > W:
            im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
        stem = re.sub(r"[^A-Za-z0-9_.-]", "_", target)
        n = max(1, -(-im.height // H))
        parts = []
        for k in range(n):
            out = tmp / f"{stem}.{k + 1}.jpg"
            im.crop((0, k * H, im.width, min(im.height, (k + 1) * H))).save(out, "JPEG", quality=45, optimize=True)
            parts.append(f"![{label}" + (f" (phần {k + 1}/{n})" if n > 1 else "") + f"]({out})")
        return "\n\n".join(parts)

    return re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", sub, text)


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
            text = shrink_images(text, src.parent, Path(tmp))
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
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".*.pdf_tmp.md", "bench_*.sqlite*"))
    else:
        shutil.copy2(src, dst)


def sha256(path_or_bytes):
    h = hashlib.sha256()
    if isinstance(path_or_bytes, bytes):
        h.update(path_or_bytes)
    else:
        with open(path_or_bytes, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()


def gzip_official(cache):
    """Nén ba .jtl chính thức một lần, kiểm lại bằng cách giải nén và so SHA-256 với bản thô."""
    lines = []
    for n in OFFICIAL:
        raw, gz = ROOT / "results" / f"{n}.jtl", cache / f"{n}.jtl.gz"
        with gz.open("wb") as fo:
            subprocess.run(["pigz", "-11", "-n", "-c", str(raw)], stdout=fo, check=True)
        h_raw, h = sha256(raw), hashlib.sha256()
        with gzip.open(gz, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        if h.hexdigest() != h_raw:
            sys.exit(f"giải nén {gz.name} không khớp bản thô")
        lines.append(f"{h_raw}  results/{n}.jtl  (bản thô, {raw.stat().st_size} byte; trong zip: results/{n}.jtl.gz)")
        print(f"results/{n}.jtl.gz  {gz.stat().st_size / 1048576:.2f} MiB, giải nén khớp SHA-256 bản thô")
    return lines


def quantize_pngs():
    from PIL import Image
    import warnings
    warnings.simplefilter("ignore")
    n = 0
    for f in sorted(NOP.rglob("*.png")):
        q = Image.open(f).convert("RGB").quantize(colors=PNG_COLORS, method=Image.Quantize.MEDIANCUT,
                                                   dither=Image.Dither.NONE)
        q.save(f, "PNG", optimize=True)
        n += 1
    return n


def stage(items, cache, sha_lines, dropped):
    if NOP.exists():
        shutil.rmtree(NOP)
    NOP.mkdir()
    for rel in items:
        copy_item(rel)
    (NOP / "results").mkdir(exist_ok=True)
    for n in OFFICIAL:
        shutil.copy2(cache / f"{n}.jtl.gz", NOP / "results" / f"{n}.jtl.gz")
    n_png = quantize_pngs()
    note = [
        f"Bài nộp HW05 - Performance Testing - MSSV {MSSV}",
        "",
        f"Zip này dựng bằng scripts/dong_goi.py từ repo {REPO_URL} (nhánh main), giữ nguyên cấu trúc thư mục của repo.",
        "",
        "1. File .jtl",
        "   Ba file .jtl chính thức nằm ở results/*.jtl.gz, nén gzip nguyên vẹn (gunzip để lấy lại bản thô).",
        "   SHA-256 của bản thô:",
        *[f"   {l}" for l in sha_lines],
        "",
        "2. Ảnh PNG",
        f"   {n_png} ảnh PNG trong zip là bản giảm còn {PNG_COLORS} màu để zip nhỏ hơn 20 MB; tên file, kích thước và nội dung",
        f"   hình không đổi. Ảnh gốc: {REPO_URL}/tree/main/evidence và {REPO_URL}/tree/main/bugs/screenshots_github",
        "",
        "3. Phần có trong repo nhưng không đưa vào zip (trong các file Markdown, liên kết tới chúng đã đổi thành link GitHub)",
        *[f"   - {d}: {REPO_URL}/tree/main/{d}" for d in dropped],
        f"   - .jtl, HTML report và ảnh của các lượt không chính thức (Baseline, Probe, Soak, Spike vượt ngưỡng, thí nghiệm WAL,",
        f"     Load quay video): {REPO_URL}/tree/main/results , {REPO_URL}/tree/main/reports , {REPO_URL}/tree/main/evidence",
        f"   - test plan của các lượt không chính thức: {REPO_URL}/tree/main/test-plans",
        "",
        "4. PDF",
        "   Mỗi file Markdown chính có bản PDF cùng tên, cùng thư mục: README, report/BAO_CAO_CHINH, report/AI_AUDIT,",
        "   ai/AI_Critique, ai/prompt_log, bugs/00_danh_sach.",
        "",
    ]
    (NOP / "GHI_CHU_DONG_GOI.txt").write_text("\n".join(note), encoding="utf-8")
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
    cache = Path(tempfile.mkdtemp(prefix="hw05_gz_"))
    sha_lines = gzip_official(cache)
    # Thêm lần lượt từng mục phụ theo thứ tự ưu tiên; mục nào làm zip vượt giới hạn thì bỏ mục đó
    chosen = []
    for cand in [None] + phu:
        trial = chosen + ([cand] if cand else [])
        rest = [x for x in phu if x not in trial]
        warn, n_abs = stage(BAT_BUOC + trial, cache, sha_lines, rest)
        out = make_zip()
        size = out.stat().st_size
        if cand is None:
            if size >= LIMIT:
                break
        elif size < LIMIT:
            chosen = trial
    dropped = [x for x in phu if x not in chosen]
    warn, n_abs = stage(BAT_BUOC + chosen, cache, sha_lines, dropped)
    out = make_zip()
    size = out.stat().st_size
    shutil.rmtree(cache)
    print(f"{out.name}: {size} byte = {size / 1e6:.2f} MB = {size / 1048576:.2f} MiB "
          f"({'đạt' if size < LIMIT else 'VƯỢT'} giới hạn 20 MB)")
    print(f"số file Markdown có liên kết được đổi sang link GitHub: {n_abs}")
    print("đã bỏ khỏi zip (nhóm phụ):", ", ".join(dropped) if dropped else "không")
    for w in warn:
        print("CẢNH BÁO:", w)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"pdf": build_pdf, "zip": build_zip}.get(cmd, lambda: sys.exit(__doc__))()
