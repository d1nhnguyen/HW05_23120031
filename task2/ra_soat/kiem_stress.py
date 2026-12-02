from lib import *
import statistics as st
T=load('Stress'); print('== STRESS'); whole(T)
print(Counter(x.rc for x in T if x.lb!='01x'), Counter(x.grp for x in T))
for a,b in ((32,118),(152,238),(272,358),(392,478),(512,592),(632,718)): win(T,a,b)
er=[x for x in T if not x.ok]; print('errors',[(round(x.t,1),x.lb,x.el,x.cn,x.rc) for x in er][:30]); print(Counter(x.fm[:60] for x in er))
print('max10s',max((len(W(T,a,a+10))/10,a) for a in range(0,720,10)))
lo=[x for x in T if x.lb=='01']
for a,b in ((512,592),(512,552),(552,592)): v=[x.el for x in lo if a<=x.t<b]; print('login>500',a,b,sum(e>500 for e in v)/len(v))
for a in range(566,600): v=[x.el for x in lo if a<=x.t<a+1]; print(a,len(v),pc(v,50),max(x.at for x in lo if a<=x.t<a+1),end=' ; ')
print()
c9=sorted(x.t for x in T if x.cn>900); print('first connect>900',c9[:3],sum(1 for t in c9 if t<598),'max connect step5 window',max(x.cn for x in W(T,512,592)))
for g in sorted(Counter(x.grp for x in T)): print(g,min(x.t for x in T if x.grp==g))
w=W(T,632,718)
for l in ('01','05','02','03'):
    v=[x.el for x in w if x.lb==l]; print(l,len(v),'>1s',sum(e>1000 for e in v)/len(v),'>2s',sum(e>2000 for e in v)/len(v),'<50',sum(e<50 for e in v)/len(v))
# connect clusters t>=596
cc=Counter(round(x.cn/1000) for x in lo if x.t>=596 and x.cn>=500); print('connect clusters (rounded s)',sorted(cc.items()))
h=Counter(x.cn//100*100 for x in lo if x.t>=596 and x.cn>=500); print(sorted(h.items()))
# logins completed per second in [632,718)
comp=Counter(int(x.end) for x in lo); print('secs<=5 login completions',sum(comp.get(s,0)<=5 for s in range(632,718)),'max',max(comp.get(s,0) for s in range(632,718)))
cc5=Counter(int(x.end) for x in T if x.lb=='05'); print('checkout completions max/s',max(cc5.values()), 'starts/s top',sorted(Counter(int(x.t) for x in T if x.lb=="05" and x.t>=632).values())[-8:])
for a,b in ((32,118),(152,238),(272,358),(392,478),(512,592),(632,718)):
    c=Counter(int(x.t) for x in lo if a<=x.t<b); v=[c.get(s,0) for s in range(a,b)]; print('cv',a,round(st.pstdev(v)/st.mean(v),2),min(v),max(v))
# pacing
last={}; gaps=[]
for x in sorted(T,key=lambda r:r.ts):
    if x.tn in last: gaps.append(x.ts-last[x.tn])
    last[x.tn]=x.ts+x.el
gaps.sort(); print('gap min/max',gaps[0],gaps[-1],'p0.01',gaps[len(gaps)//10000],gaps[-len(gaps)//10000])
# last 20000 per label
for l in ('01','05','02'): e=[x.el for x in T if x.lb==l][-20000:]; print('last20000',l,pc(e,50),pc(e,90),pc(e,95),pc(e,99))
# wave per second 640-700: login completions & checkout starts
print([(s,comp.get(s,0)) for s in range(640,700)])
print('search starts/s max in 636-700',max(Counter(int(x.t) for x in T if x.lb=="02" and 636<=x.t<700).values()))
# login connect at step 5
v=[x.cn for x in lo if 512<=x.t<592]; print('connect step5',pc(v,50),pc(v,99),max(v))
# 2200 step first vs second half
for a,b in ((392,435),(435,478)): v=[x.el for x in lo if a<=x.t<b]; print('2200 half',a,pc(v,95),pc(v,99))
