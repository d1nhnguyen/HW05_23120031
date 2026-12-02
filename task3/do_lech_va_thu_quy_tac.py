#!/usr/bin/env python3
"""Task 3: đo độ lệch p95 giữa các lượt chạy CÙNG CODE, rồi thử quy tắc báo hồi quy lên dữ liệu thật của repo.

Dùng (từ gốc repo):  python3 task3/do_lech_va_thu_quy_tac.py > task3/do_lech_va_thu_quy_tac.out.txt

Chỉ đọc .jtl thô, .meta.json và .monitor.csv trong results/. Không dùng số của HTML report.
Mốc t = 0 của mỗi lượt là mẫu đầu tiên của .jtl. Một mẫu thuộc cửa sổ nếu nó BẮT ĐẦU trong cửa sổ.
Percentile: vị trí p*(n+1)/100, nội suy tuyến tính (công thức của JMeter, giống task2/ra_soat/lib.py).

Phần 1  p95 từng endpoint ở cửa sổ giữ tải 1000 VU của mọi lượt.
Phần 2  điều kiện máy của từng cửa sổ (để biết lượt nào "không sạch").
Phần 3  thử quy tắc Q0 (ghi trong report/21 trước khi chạy script này) lên các cặp lượt.
Phần 4  lưới ngưỡng: số lần báo sai và báo đúng của nhiều cặp (hệ số, sàn tuyệt đối), để không phải tin vào một ngưỡng.
"""
import csv, json, os, itertools

R = 'results/'
RUNS = {  # tên ngắn -> (tiền tố file, backend)
    'Load_0112':     (R + '23120031_Load_20261201', 'gốc'),
    'Stress_0112':   (R + '23120031_Stress_20261201', 'gốc'),
    'DoiChung_0212': (R + '23120031_Stress_DoiChung_20261202', 'gốc'),
    'WAL_0212':      (R + '23120031_Stress_WAL_20261202', 'WAL'),
}
STEPS = {1000: (32, 118), 1400: (152, 238), 1800: (272, 358), 2200: (392, 478), 2600: (512, 592), 3000: (632, 718)}
LOAD_HOLD = (122, 418)                                   # Load: ramp 120 s, giữ tới 420 s
LOAD_THIRDS = {'a': (122, 208), 'b': (208, 294), 'c': (294, 380)}   # ba đoạn 86 giây, bằng độ dài một bậc của Stress
EP = ('01', '02', '03', '04', '05')
EPN = {'01': 'login', '02': 'search', '03': 'chi tiết', '04': 'cart', '05': 'checkout'}

def pc(v, p):
    v = sorted(v); n = len(v)
    if n == 0: return float('nan')
    pos = p * (n + 1) / 100
    if pos < 1: return v[0]
    if pos >= n: return v[-1]
    k = int(pos); return round(v[k - 1] + (pos - k) * (v[k] - v[k - 1]), 2)

_cache = {}
def load(name):
    if name in _cache: return _cache[name]
    prefix = RUNS[name][0]; rows = []
    with open(prefix + '.jtl', newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rows.append((int(r['timeStamp']), int(r['elapsed']), r['label'][:3].strip(), r['success'] == 'true'))
    t0 = min(r[0] for r in rows)
    mon = []
    with open(prefix + '.monitor.csv') as f:
        for r in csv.DictReader(f):
            mon.append(((int(r['ts_ms']) - t0) / 1000, r))
    _cache[name] = ([((ts - t0) / 1000, el, lb, ok) for ts, el, lb, ok in rows], mon, json.load(open(prefix + '.meta.json')))
    return _cache[name]

def window(name, a, b):
    rows, mon, meta = load(name)
    w = [r for r in rows if a <= r[0] < b]
    out = {'n': len(w), 'err': sum(not r[3] for r in w), 'rps': sum(1 for r in w if r[2] in EP) / (b - a)}
    for e in EP:
        v = [r[1] for r in w if r[2] == e]
        out[e] = {'med': pc(v, 50), 'p95': pc(v, 95), 'p99': pc(v, 99), 'max': max(v) if v else None}
        # p95 theo từng khoảng 10 giây, rồi lấy trung vị của các p95 đó (thử một chỉ số ít nhạy với đợt nhiễu)
        buckets = {}
        for t, el, lb, ok in w:
            if lb == e: buckets.setdefault(int((t - a) // 10), []).append(el)
        full = [pc(x, 95) for k, x in sorted(buckets.items()) if (k + 1) * 10 <= (b - a)]
        out[e]['p95_10s_med'] = pc(full, 50) if full else float('nan')
    m = [r for t, r in mon if a <= t < b and r['sys_busy']]
    f = lambda r, k: float(r[k]) if r[k] not in ('', None) else 0.0
    if m:
        out['other_cpu'] = sum(f(r, 'sys_busy') * 8 - f(r, 'node_cpu') - f(r, 'java_cpu') for r in m) / len(m) / 100
        out['temp_max'] = max(f(r, 'cpu_temp_c') for r in m)
        out['throttle'] = int(sum(f(r, 'cpu_throttle') for r in m))
        out['mhz'] = sum(f(r, 'cpu_mhz') for r in m) / len(m)
        out['iowait'] = sum(f(r, 'sys_iowait') for r in m) / len(m)
    out['ac'] = meta.get('ac_online')
    return out

# ---------------------------------------------------------------- Phần 1 và 2
print('PHẦN 1. p95 (ms) từng endpoint ở cửa sổ giữ tải 1000 VU. Mốc: mẫu đầu tiên của .jtl.')
W1000 = [('Load_0112 cả 296 giây giữ', 'Load_0112', LOAD_HOLD)]
W1000 += [(f'Load_0112 đoạn {k} (86 giây)', 'Load_0112', v) for k, v in LOAD_THIRDS.items()]
W1000 += [(f'{n} bậc 1 (86 giây)', n, STEPS[1000]) for n in ('Stress_0112', 'DoiChung_0212', 'WAL_0212')]
res = {}
print(f"  {'cửa sổ':<34}{'backend':<8}{'mẫu':>7}{'req/s':>8}{'lỗi':>5}  " + ''.join(f"{EPN[e]:>10}" for e in EP) + '   | trung vị của p95 theo 10 giây: ' + ' '.join(EPN[e] for e in EP))
for label, name, (a, b) in W1000:
    r = window(name, a, b); res[label] = r
    print(f"  {label:<34}{RUNS[name][1]:<8}{r['n']:>7}{r['rps']:>8.1f}{r['err']:>5}  " + ''.join(f"{r[e]['p95']:>10g}" for e in EP)
          + '   | ' + ' '.join(f"{r[e]['p95_10s_med']:g}" for e in EP))
same = ['Load_0112 cả 296 giây giữ', 'Stress_0112 bậc 1 (86 giây)', 'DoiChung_0212 bậc 1 (86 giây)']
print('\n  Độ lệch giữa BA LƯỢT cùng code (backend gốc), cửa sổ 1000 VU:')
print(f"  {'endpoint':<10}{'p95 nhỏ nhất':>14}{'p95 lớn nhất':>14}{'lớn/nhỏ':>10}{'chênh (ms)':>12}   | trung vị của p95 theo 10 giây: nhỏ nhất, lớn nhất, lớn/nhỏ")
for e in EP:
    v = [res[s][e]['p95'] for s in same]; u = [res[s][e]['p95_10s_med'] for s in same]
    print(f"  {EPN[e]:<10}{min(v):>14g}{max(v):>14g}{max(v)/min(v):>10.2f}{max(v)-min(v):>12g}   | {min(u):g}, {max(u):g}, {max(u)/min(u):.2f}")
allsame = same + [f'Load_0112 đoạn {k} (86 giây)' for k in LOAD_THIRDS]
print('\n  Thêm ba đoạn 86 giây của chính lượt Load (cùng code, cùng lượt): 5 cửa sổ 86 giây + cả lượt Load')
for e in EP:
    v = [res[s][e]['p95'] for s in allsame if s != same[0]]
    print(f"  {EPN[e]:<10} p95 của 5 cửa sổ 86 giây: {sorted(v)}  lớn/nhỏ = {max(v)/min(v):.2f}")

print('\nPHẦN 2. Điều kiện máy trong từng cửa sổ 1000 VU')
print(f"  {'cửa sổ':<34}{'ac':>3}{'CPU tiến trình khác (lõi)':>27}{'nhiệt độ max':>14}{'hạ xung':>9}{'MHz TB':>8}{'iowait %':>10}")
for label, name, (a, b) in W1000:
    r = res[label]
    print(f"  {label:<34}{r['ac']:>3}{r['other_cpu']:>27.2f}{r['temp_max']:>14.0f}{r['throttle']:>9}{r['mhz']:>8.0f}{r['iowait']:>10.1f}")

# ---------------------------------------------------------------- Phần 3 và 4
def verdict(base, cand, k, floor):
    """So một cửa sổ ứng viên với một cửa sổ baseline. Trả (hồi quy?, cải thiện?, danh sách endpoint)."""
    reg, imp = [], []
    for e in EP:
        b, c = base[e]['p95'], cand[e]['p95']
        if c >= k * b and c - b >= floor: reg.append(f"{EPN[e]} {b:g}→{c:g}")
        if b >= k * c and b - c >= floor: imp.append(f"{EPN[e]} {b:g}→{c:g}")
    return bool(reg), bool(imp), reg, imp

CASES = []   # (nhóm, mô tả, baseline, ứng viên, kỳ vọng) ; kỳ vọng: 'không' | 'hồi quy' | 'cải thiện'
w = {lab: res[lab] for lab in res}
s3 = same
for x, y in itertools.permutations(s3, 2):
    CASES.append(('A1 cùng code, 1000 VU, ba lượt', f'{x}  ⇒  {y}', w[x], w[y], 'không'))
thirds = [f'Load_0112 đoạn {k} (86 giây)' for k in LOAD_THIRDS]
for x, y in itertools.permutations(thirds, 2):
    CASES.append(('A2 cùng code, cùng lượt Load, ba đoạn 86 giây', f'{x}  ⇒  {y}', w[x], w[y], 'không'))
# A4 được THÊM SAU lần chạy đầu (xem report/21, mục 4.3): mọi cặp giữa năm cửa sổ 86 giây cùng code,
# gồm cả cặp "một đoạn của Load" với "bậc 1 của Stress", là so sánh công bằng nhất về độ dài cửa sổ.
five = thirds + ['Stress_0112 bậc 1 (86 giây)', 'DoiChung_0212 bậc 1 (86 giây)']
for x, y in itertools.permutations(five, 2):
    CASES.append(('A4 cùng code, 1000 VU, năm cửa sổ 86 giây (thêm sau lần chạy đầu)', f'{x}  ⇒  {y}', w[x], w[y], 'không'))
for vu in (1400, 1800, 2200, 2600, 3000):
    a = window('Stress_0112', *STEPS[vu]); b = window('DoiChung_0212', *STEPS[vu])
    CASES.append((f'A3 cùng code, Stress 01/12 ⇄ đối chứng 02/12, bậc cao hơn', f'{vu} VU: Stress_0112 ⇒ DoiChung_0212', a, b, 'không'))
    CASES.append((f'A3 cùng code, Stress 01/12 ⇄ đối chứng 02/12, bậc cao hơn', f'{vu} VU: DoiChung_0212 ⇒ Stress_0112', b, a, 'không'))
for vu in (1000, 1400, 1800, 2200, 2600, 3000):
    c = window('DoiChung_0212', *STEPS[vu]); x = window('WAL_0212', *STEPS[vu])
    CASES.append(('B khác code, đối chứng ⇄ WAL 02/12', f'{vu} VU: WAL ⇒ gốc (hồi quy giả lập)', x, c, 'hồi quy'))
    CASES.append(('B khác code, đối chứng ⇄ WAL 02/12', f'{vu} VU: gốc ⇒ WAL (cải thiện)', c, x, 'cải thiện'))

def score(k, floor, show=False):
    stat = {}
    for grp, desc, base, cand, exp in CASES:
        reg, imp, lr, li = verdict(base, cand, k, floor)
        got = 'hồi quy' if reg else ('cải thiện' if imp else 'không')
        ok = (got == exp)
        g = grp.split(' ')[0]
        s = stat.setdefault(g, [0, 0]); s[0] += ok; s[1] += 1
        if show:
            print(f"  [{'ĐÚNG' if ok else 'SAI '}] {grp} | {desc} | kỳ vọng: {exp} | quy tắc báo: {got}" + (f"  ({'; '.join(lr or li)})" if (lr or li) else ''))
    return stat

print('\nPHẦN 3. Quy tắc Q0: báo HỒI QUY ở một endpoint nếu p95 ứng viên >= 1,5 lần p95 baseline VÀ chênh >= 10 ms; báo cho lượt nếu có ít nhất một endpoint báo.')
st = score(1.5, 10, show=True)
print('  Tổng kết Q0: ' + '; '.join(f"{g}: đúng {a}/{b}" for g, (a, b) in sorted(st.items())))

print('\nPHẦN 4. Lưới ngưỡng (số trường hợp quy tắc cho kết quả ĐÚNG với kỳ vọng / tổng số trường hợp của nhóm)')
GRP = ('A1', 'A2', 'A4', 'A3', 'B')
print(f"  {'hệ số':>6}{'sàn (ms)':>10}   " + '   '.join(f"{g:>10}" for g in GRP))
for k in (1.2, 1.3, 1.5, 2.0, 3.0):
    for floor in (0, 5, 10, 20):
        st = score(k, floor)
        print(f"  {k:>6}{floor:>10}   " + '   '.join(f"{st[g][0]:>4}/{st[g][1]:<5}" for g in GRP))
print('\n  Các trường hợp A4 mà quy tắc (1,5 ; 5 ms) báo sai:')
for grp, desc, base, cand, exp in CASES:
    if grp.startswith('A4'):
        reg, imp, lr, li = verdict(base, cand, 1.5, 5)
        if reg or imp: print('   ', desc, '|', '; '.join(lr or li))
print('  Riêng nhóm B chỉ ở bậc 1000 VU (2 trường hợp), theo từng ngưỡng: ' + ', '.join(
    f"({k}; {fl}): {sum((verdict(b_, c_, k, fl)[0] and e_ == 'hồi quy') or (verdict(b_, c_, k, fl)[1] and not verdict(b_, c_, k, fl)[0] and e_ == 'cải thiện') for g_, d_, b_, c_, e_ in CASES if g_.startswith('B') and d_.startswith('1000 VU'))}/2"
    for k in (1.5, 2.0, 3.0) for fl in (5, 10)))

print('\nPHẦN 5. Riêng nhóm A3 và B ở bậc 1000 VU: p95 login và checkout của từng lượt, để đọc cùng Phần 3')
for vu in (1000, 1400, 1800, 2200, 2600, 3000):
    row = []
    for n in ('Stress_0112', 'DoiChung_0212', 'WAL_0212'):
        r = window(n, *STEPS[vu]); row.append(f"{n}: login {r['01']['p95']:g} / checkout {r['05']['p95']:g} / req/s {r['rps']:.1f} / lỗi {r['err']} / CPU khác {r['other_cpu']:.2f} lõi / max {r['temp_max']:.0f}°C / hạ xung {r['throttle']}")
    print(f"  {vu} VU | " + ' | '.join(row))
