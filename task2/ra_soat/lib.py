import csv, re
D=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','results','')  # bản gốc: D='/home/npdinh/hw05_task2_input/' (ba file .jtl ở đó trùng từng byte với results/)
class R: __slots__=('ts','el','lb','rc','tn','ok','fm','at','cn','t','end','grp')
def load(n):
    out=[]
    with open(D+f'23120031_{n}_20261201.jtl',newline='',encoding='utf-8') as f:
        for r in csv.DictReader(f):
            x=R(); x.ts=int(r['timeStamp']); x.el=int(r['elapsed']); x.lb=r['label'][:3].strip(); x.rc=r['responseCode']; x.tn=r['threadName']
            x.ok=r['success']=='true'; x.fm=r['failureMessage']; x.at=int(r['allThreads']); x.cn=int(r['Connect']); x.grp=re.sub(r' \d+-\d+$','',x.tn)
            out.append(x)
    t0=min(x.ts for x in out)
    for x in out: x.t=(x.ts-t0)/1000; x.end=x.t+x.el/1000
    return out
def pc(v,p):
    v=sorted(v); n=len(v)
    if n==0: return float('nan')
    pos=p*(n+1)/100
    if pos<1: return v[0]
    if pos>=n: return v[-1]
    k=int(pos); return round(v[k-1]+(pos-k)*(v[k]-v[k-1]),2)
def row(v):
    v=list(v)
    if not v: return 'n=0'
    return f"n={len(v)} mean={sum(v)/len(v):.2f} med={pc(v,50):g} p90={pc(v,90):g} p95={pc(v,95):g} p99={pc(v,99):g} max={max(v)}"
LABS=('01','01x','02','03','04','05')
def whole(d):
    for l in LABS:
        g=[x for x in d if x.lb==l]; dur=(max(x.ts+x.el for x in g)-min(x.ts for x in g))/1000
        print(l,row(x.el for x in g),f"err={sum(not x.ok for x in g)} thr={len(g)/dur:.2f}")
    dur=(max(x.ts+x.el for x in d)-min(x.ts for x in d))/1000
    print('ALL',row(x.el for x in d),f"err={sum(not x.ok for x in d)} dur={dur:.1f} thr={len(d)/dur:.2f}")
def W(d,a,b): return [x for x in d if a<=x.t<b]
def win(d,a,b):
    w=W(d,a,b); s=f"[{a},{b}) n={len(w)} thr={len(w)/(b-a):.1f} "
    for l in ('01','02','03','04','05'):
        e=[x.el for x in w if x.lb==l]; s+=f"| {pc(e,50):g}/{pc(e,95):g}/{pc(e,99):g} "
    e=[x.el for x in w]; s+=f"|| all {pc(e,50):g}/{pc(e,95):g}/{pc(e,99):g} err={sum(not x.ok for x in w)}"
    print(s); return w
from collections import Counter
