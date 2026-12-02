# So các khoảng 10 giây "nhiễu" của bài Load (theo danh sách của AI) với monitor.csv.
# Chạy: python3 kiem_nhieu_load.py <thư mục results của repo>
import csv, sys
R = sys.argv[1].rstrip('/') + '/'
t0 = int(open(R + '23120031_Load_20261201.jtl').readlines()[1].split(',')[0])
rows = list(csv.DictReader(open(R + '23120031_Load_20261201.monitor.csv')))
noisy = {150, 160, 190, 200, 210, 250, 260, 300, 310, 350, 360}
def mean(w, k):
    v = [float(r[k]) for r in w if r[k] not in ('', None)]
    return sum(v) / len(v)
res = {True: [], False: []}
print('t  nhieu iowait syscw node_cpu java_cpu mhz')
for a in range(120, 410, 10):
    w = [r for r in rows if a <= (int(r['ts_ms']) - t0) / 1000 < a + 10]
    io, sw = mean(w, 'sys_iowait'), mean(w, 'node_syscw')
    res[a in noisy].append((io, sw))
    print(a, 'N' if a in noisy else '.', f"{io:.1f} {sw:.0f} {mean(w,'node_cpu'):.0f} {mean(w,'java_cpu'):.0f} {mean(w,'cpu_mhz'):.0f}")
for k, name in ((True, 'nhieu'), (False, 'yen')):
    io = [x[0] for x in res[k]]; sw = [x[1] for x in res[k]]
    print(name, len(io), f"iowait {min(io):.1f}-{max(io):.1f} tb {sum(io)/len(io):.2f} | syscw {min(sw):.0f}-{max(sw):.0f} tb {sum(sw)/len(sw):.0f}")
