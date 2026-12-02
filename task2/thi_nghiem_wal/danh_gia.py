#!/usr/bin/env python3
"""Áp tiêu chí của report/19 lên một lượt Stress. Viết và commit TRƯỚC khi có kết quả của hai lượt 02/12.

Dùng:  python3 task2/thi_nghiem_wal/danh_gia.py results/23120031_Stress_DoiChung_20261202 [tiền tố khác ...]

Mốc t = 0 là mẫu đầu tiên của .jtl (cùng mốc với bản phân tích của AI và bản rà soát ở Task 2).
Percentile: vị trí p*(n+1)/100, nội suy tuyến tính (cùng công thức với task2/ra_soat/lib.py).
Một mẫu thuộc cửa sổ hay thuộc một giây nếu nó BẮT ĐẦU trong đó.

Định nghĩa "sụp" (chốt trước): có ít nhất 3 giây LIÊN TIẾP mà trung vị login của các request bắt đầu
trong giây đó >= 1000 ms. Xét riêng ở bậc 2600 (t trong [512, 600)) và ở bậc 3000 (t trong [600, 720)).
"""
import csv, json, os, sys

def pc(v, p):
    v = sorted(v); n = len(v)
    if n == 0: return float('nan')
    pos = p * (n + 1) / 100
    if pos < 1: return v[0]
    if pos >= n: return v[-1]
    k = int(pos); return round(v[k - 1] + (pos - k) * (v[k] - v[k - 1]), 2)

WINDOWS = (('1000', 32, 118), ('1400', 152, 238), ('1800', 272, 358), ('2200', 392, 478), ('2600', 512, 592), ('3000', 632, 718))
SUP_MS, SUP_RUN = 1000, 3

def collapse(med, a, b):
    """Giây đầu tiên của chuỗi >= SUP_RUN giây liên tiếp có trung vị login >= SUP_MS trong [a, b); None nếu không có."""
    run = 0
    for s in range(a, b):
        if med.get(s, 0) >= SUP_MS:
            run += 1
            if run >= SUP_RUN: return s - SUP_RUN + 1
        else:
            run = 0
    return None

def evaluate(prefix):
    rows = []
    with open(prefix + '.jtl', newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rows.append((int(r['timeStamp']), int(r['elapsed']), r['label'][:3].strip(), r['success'] == 'true', int(r['Connect'])))
    t0 = min(r[0] for r in rows)
    R = [((ts - t0) / 1000, el, lb, ok, cn) for ts, el, lb, ok, cn in rows]
    meta = json.load(open(prefix + '.meta.json')) if os.path.exists(prefix + '.meta.json') else {}
    print('=' * 100)
    print(prefix)
    print('  SUT:', meta.get('sut_dir', '(meta không ghi)'), '| SQLite:', json.dumps(meta.get('sqlite'), ensure_ascii=False))
    print('  nguồn điện lúc bắt đầu:', meta.get('ac_online_at_start'), meta.get('epp_at_start'), '| bắt đầu:', meta.get('started'),
          '| hạ xung do nhiệt:', meta.get('thermal_throttle_events'), '| tràn hàng chờ:', meta.get('listen_overflows'), '| SYN gửi lại:', meta.get('syn_retrans'))
    print(f"  mẫu: {len(R)} | lỗi: {sum(not r[3] for r in R)} | đơn trong DB: {meta.get('orders_in_db_after')} | checkout thành công trong .jtl: {sum(1 for r in R if r[2] == '05' and r[3])}")
    print('  bậc   cửa sổ      req/s   login trung vị/p95/p99   checkout trung vị/p95/p99   lỗi   login có Connect>=900ms')
    res = {}
    for name, a, b in WINDOWS:
        w = [r for r in R if a <= r[0] < b]
        lo = [r[1] for r in w if r[2] == '01']; co = [r[1] for r in w if r[2] == '05']
        five = [r for r in w if r[2] in ('01', '02', '03', '04', '05')]
        res[name] = dict(p95_login=pc(lo, 95), p95_checkout=pc(co, 95), thr=len(five) / (b - a), err=sum(not r[3] for r in w))
        print(f"  {name:>5} [{a},{b})  {len(five)/(b-a):7.1f}   {pc(lo,50):g} / {pc(lo,95):g} / {pc(lo,99):g}".ljust(62)
              + f"{pc(co,50):g} / {pc(co,95):g} / {pc(co,99):g}".ljust(28) + f"{res[name]['err']:<5} {sum(1 for r in w if r[2]=='01' and r[4]>=900)}")
    per = {}
    for t, el, lb, ok, cn in R:
        if lb == '01': per.setdefault(int(t), []).append(el)
    med = {s: pc(v, 50) for s, v in per.items()}
    c5, c6 = collapse(med, 512, 600), collapse(med, 600, 720)
    worst5 = max((med.get(s, 0), s) for s in range(512, 600)); worst6 = max((med.get(s, 0), s) for s in range(600, 720))
    c900 = sorted(t for t, el, lb, ok, cn in R if lb == '01' and cn >= 900)
    print(f"  sụp ở bậc 2600, t trong [512, 600): {'CÓ, từ t = %d' % c5 if c5 is not None else 'không'} (giây xấu nhất: t = {worst5[1]}, trung vị login {worst5[0]:g} ms)")
    print(f"  sụp ở bậc 3000, t trong [600, 720): {'CÓ, từ t = %d' % c6 if c6 is not None else 'không'} (giây xấu nhất: t = {worst6[1]}, trung vị login {worst6[0]:g} ms)")
    print(f"  lần Connect >= 900 ms đầu tiên: {'t = %.2f' % c900[0] if c900 else 'không có'} (tổng {len(c900)} lần)")
    return dict(prefix=prefix, wal=bool((meta.get('sqlite') or {}).get('journal_mode') == 'wal'), c5=c5, c6=c6, **{'p95_login_2600': res['2600']['p95_login']})

def main():
    out = [evaluate(p) for p in sys.argv[1:]]
    ctl = [o for o in out if not o['wal']]; wal = [o for o in out if o['wal']]
    if len(ctl) == 1 and len(wal) == 1:
        c, w = ctl[0], wal[0]
        print('=' * 100)
        print('ÁP TIÊU CHÍ CỦA report/19, mục 3')
        print(f"  Đối chứng: sụp ở bậc 2600 = {c['c5'] is not None}; sụp ở bậc 3000 = {c['c6'] is not None}; p95 login [512,592) = {c['p95_login_2600']:g} ms")
        print(f"  WAL:       sụp ở bậc 2600 = {w['c5'] is not None}; sụp ở bậc 3000 = {w['c6'] is not None}; p95 login [512,592) = {w['p95_login_2600']:g} ms")
        if c['c5'] is None:
            v = 'KHÔNG KẾT LUẬN ĐƯỢC về giả thuyết ở 2600 VU: lượt đối chứng không sụp ở bậc 2600.'
            if c['c6'] is not None and w['c5'] is None and w['c6'] is None:
                v += ' Ghi nhận phụ: đối chứng sụp ở bậc 3000 còn WAL không sụp ở bậc nào (ủng hộ yếu, xem mục 3).'
        elif w['c5'] is not None:
            v = 'BÁC BỎ: lượt WAL cũng sụp ở bậc 2600.'
        elif w['p95_login_2600'] < 100:
            v = 'ỦNG HỘ: đối chứng sụp ở bậc 2600; WAL không sụp trước t = 600 và p95 login [512,592) dưới 100 ms.'
        else:
            v = 'ỦNG HỘ MỘT PHẦN: đối chứng sụp ở bậc 2600; WAL không sụp trước t = 600 nhưng p95 login [512,592) từ 100 ms trở lên.'
        print('  KẾT QUẢ:', v)

if __name__ == '__main__':
    main()
