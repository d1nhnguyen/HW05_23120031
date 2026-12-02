#!/usr/bin/env python3
"""So một lượt ỨNG VIÊN với một lượt BASELINE chạy cùng phiên (cặp A/B), theo mô hình ở report/21.

Dùng:  python3 task3/so_baseline.py <tiền tố baseline> <tiền tố ứng viên> [--vu 1000] [--window 32:118]
       (tiền tố là đường dẫn không có đuôi, ví dụ results/23120031_Stress_DoiChung_20261202)

Đọc .jtl thô, .meta.json và .monitor.csv của hai lượt. Không dùng số của HTML report.
Mốc t = 0 là mẫu đầu tiên của .jtl; một mẫu thuộc cửa sổ nếu nó bắt đầu trong cửa sổ.
Percentile: vị trí p*(n+1)/100, nội suy tuyến tính (công thức của JMeter).

Quy tắc (report/21, mục 9: phiên AI rà soát khuyến nghị, sinh viên đồng ý):
  Q0   một endpoint "đổi" nếu p95 lệch từ 1,5 lần trở lên VÀ chênh từ 10 ms trở lên.
       Ứng viên chậm hơn  -> CẢNH BÁO HỒI QUY (chỉ cảnh báo, không chặn merge).
       Ứng viên nhanh hơn -> THÔNG BÁO CẢI THIỆN (và là lúc cập nhật số tham chiếu của nhánh chính).
  Vượt từ 10 lần trở lên ở ít nhất một endpoint -> kết luận ngay, không cần cặp A/B thứ hai.
  Lượt không hợp lệ nếu: không cắm sạc, epp khác balance_performance, CPU của tiến trình khác trong cửa sổ > 0,7 lõi
       (0,7 là phán đoán, xem report/21 mục 6), hoặc số thread trong cửa sổ khác thiết kế.
  Lượt hỏng nếu: có mẫu lỗi trong cửa sổ, số đơn trong DB khác số checkout thành công, hoặc throughput < 99% lý tưởng.

Mã thoát:  0 không đổi | 10 cải thiện | 11 cải thiện từ 10 lần (không cần xác nhận)
           1 nghi hồi quy, cần cặp A/B thứ hai | 3 hồi quy từ 10 lần (không cần xác nhận)
           2 một trong hai lượt hỏng | 78 một trong hai lượt không hợp lệ
"""
import argparse, csv, json, sys

EP = ('01', '02', '03', '04', '05')
EPN = {'01': 'login', '02': 'search', '03': 'chi tiết', '04': 'cart', '05': 'checkout'}
K, FLOOR, K_SKIP, OTHER_CPU_MAX, THR_MIN = 1.5, 10, 10.0, 0.7, 0.99

def pc(v, p):
    v = sorted(v); n = len(v)
    if n == 0: return float('nan')
    pos = p * (n + 1) / 100
    if pos < 1: return v[0]
    if pos >= n: return v[-1]
    k = int(pos); return round(v[k - 1] + (pos - k) * (v[k] - v[k - 1]), 2)

def measure(prefix, a, b, vu):
    rows = []
    with open(prefix + '.jtl', newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rows.append((int(r['timeStamp']), int(r['elapsed']), r['label'][:3].strip(), r['success'] == 'true', int(r['allThreads'])))
    t0 = min(r[0] for r in rows)
    w = [r for r in rows if a <= (r[0] - t0) / 1000 < b]
    meta = json.load(open(prefix + '.meta.json'))
    m = {'p95': {e: pc([r[1] for r in w if r[2] == e], 95) for e in EP},
         'err': sum(not r[3] for r in w),
         'rps': sum(1 for r in w if r[2] in EP) / (b - a),
         'threads': max(r[4] for r in w) if w else 0,
         'orders_db': meta.get('orders_in_db_after'),
         'checkout_ok': sum(1 for r in rows if r[2] == '05' and r[3]),
         'ac': str(meta.get('ac_online_at_start', meta.get('ac_online'))), 'epp': meta.get('epp_at_start', meta.get('epp')),
         'sut': meta.get('sut_dir', '(meta không ghi)')}
    oc = []
    with open(prefix + '.monitor.csv') as f:
        for r in csv.DictReader(f):
            t = (int(r['ts_ms']) - t0) / 1000
            if a <= t < b and r['sys_busy']:
                g = lambda k: float(r[k]) if r[k] not in ('', None) else 0.0
                oc.append((g('sys_busy') * 8 - g('node_cpu') - g('java_cpu')) / 100)
    m['other_cpu'] = sum(oc) / len(oc) if oc else float('nan')
    invalid = []
    if m['ac'] != '1': invalid.append(f"không cắm sạc (ac_online = {m['ac']})")
    if m['epp'] != 'balance_performance': invalid.append(f"epp = {m['epp']}")
    if m['other_cpu'] > OTHER_CPU_MAX: invalid.append(f"CPU tiến trình khác {m['other_cpu']:.2f} lõi > {OTHER_CPU_MAX}")
    if m['threads'] != vu + 2: invalid.append(f"số thread trong cửa sổ là {m['threads']}, thiết kế {vu + 2}")
    broken = []
    if m['err']: broken.append(f"{m['err']} mẫu lỗi trong cửa sổ")
    if m['orders_db'] != m['checkout_ok']: broken.append(f"đơn trong DB {m['orders_db']} khác checkout thành công {m['checkout_ok']}")
    if m['rps'] < THR_MIN * vu / 2: broken.append(f"throughput {m['rps']:.1f} < {THR_MIN * vu / 2:.1f} request/giây")
    m['invalid'], m['broken'] = invalid, broken
    return m

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('baseline'); ap.add_argument('candidate')
    ap.add_argument('--vu', type=int, default=1000); ap.add_argument('--window', default='32:118')
    args = ap.parse_args()
    a, b = (int(x) for x in args.window.split(':'))
    B, C = measure(args.baseline, a, b, args.vu), measure(args.candidate, a, b, args.vu)
    print(f"Cửa sổ [{a}, {b}) giây, {args.vu} VU. Quy tắc Q0: lệch từ {K} lần và từ {FLOOR} ms; bỏ qua xác nhận từ {K_SKIP:g} lần.")
    for name, m, p in (('baseline', B, args.baseline), ('ứng viên', C, args.candidate)):
        print(f"  {name}: {p}")
        print(f"    SUT {m['sut']} | ac {m['ac']} | epp {m['epp']} | CPU tiến trình khác {m['other_cpu']:.2f} lõi | thread {m['threads']} | {m['rps']:.1f} request/giây | lỗi {m['err']} | đơn trong DB {m['orders_db']} / checkout {m['checkout_ok']}")
    print(f"  {'endpoint':<10}{'p95 baseline':>14}{'p95 ứng viên':>14}{'tỉ lệ':>8}{'chênh':>8}  kết quả")
    reg, imp, big = [], [], False
    for e in EP:
        x, y = B['p95'][e], C['p95'][e]
        ratio = (y / x) if x else float('inf'); verdict = 'không đổi'
        if y >= K * x and y - x >= FLOOR: verdict = 'CHẬM ĐI'; reg.append(EPN[e]); big = big or y >= K_SKIP * x
        elif x >= K * y and x - y >= FLOOR: verdict = 'NHANH LÊN'; imp.append(EPN[e]); big = big or x >= K_SKIP * y
        print(f"  {EPN[e]:<10}{x:>14g}{y:>14g}{ratio:>8.2f}{y - x:>+8g}  {verdict}")
    for name, m in (('baseline', B), ('ứng viên', C)):
        if m['invalid']:
            print(f"KẾT QUẢ: LƯỢT KHÔNG HỢP LỆ ({name}): " + '; '.join(m['invalid']) + '. Chạy lại cặp A/B; không tính là hồi quy.'); return 78
    for name, m in (('baseline', B), ('ứng viên', C)):
        if m['broken']:
            print(f"KẾT QUẢ: LƯỢT HỎNG ({name}): " + '; '.join(m['broken']) + '.'); return 2
    if reg:
        if big: print(f"KẾT QUẢ: HỒI QUY p95 ở {', '.join(reg)}; có endpoint vượt từ {K_SKIP:g} lần nên không cần cặp A/B thứ hai. Cảnh báo trên PR."); return 3
        print(f"KẾT QUẢ: NGHI HỒI QUY p95 ở {', '.join(reg)}. Chạy cặp A/B thứ hai để xác nhận; nếu vẫn vượt thì cảnh báo trên PR."); return 1
    if imp:
        print(f"KẾT QUẢ: CẢI THIỆN p95 ở {', '.join(imp)}" + (f" (có endpoint từ {K_SKIP:g} lần, không cần xác nhận)" if big else '') + '. Thông báo trên PR; sau khi merge, cập nhật số tham chiếu của nhánh chính.'); return 11 if big else 10
    print('KẾT QUẢ: KHÔNG ĐỔI. Đạt.'); return 0

if __name__ == '__main__':
    sys.exit(main())
