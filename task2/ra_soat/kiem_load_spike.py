from lib import *
L=load('Load'); print('== LOAD'); whole(L)
print(Counter(x.rc for x in L if x.lb=='01x'), Counter(x.rc for x in L if x.lb!='01x'))
win(L,122,418)
q=[];n=[]
for a in range(120,410,10):
    p=pc([x.el for x in W(L,a,a+10)],95); (n if p>=20 else q).append((a,p))
print('noisy',n); print('quiet',len(q),min(p for a,p in q),max(p for a,p in q))
na={a for a,p in n}; m=W(L,120,410)
print('quiet',row(x.el for x in m if int(x.t//10*10) not in na)); print('noisy',row(x.el for x in m if int(x.t//10*10) in na))
e=[x.el for x in L][-20000:]; print('last20000 total',pc(e,90),pc(e,95),pc(e,99))
print('first10s/last10s hold p95',pc([x.el for x in W(L,120,130)],95),pc([x.el for x in W(L,400,410)],95))
S=load('Spike'); print('== SPIKE'); whole(S)
print(Counter(x.rc for x in S if x.lb=='01x'), Counter(x.grp for x in S))
for a,b in ((22,58),(58,72),(72,128),(140,248)): win(S,a,b)
e=[x.el for x in S][-20000:]; print('last20000 total',pc(e,90),pc(e,95),pc(e,99),'tmin',min(x.t for x in S[-20000:]))
bgname=[g for g in Counter(x.grp for x in S) if g.startswith('N')][0]
for a,b in ((22,58),(58,130)): print('bg',a,b,row(x.el for x in W(S,a,b) if x.grp==bgname))
print('>100',sum(x.el>100 for x in S),sum(x.el>100 for x in S)/len(S),sum(x.el>100 and 105<=x.t<110 for x in S))
for a in range(104,112): v=[x.el for x in W(S,a,a+1)]; print(a,len(v),pc(v,95),max(v))
print('connect max peak',max(x.cn for x in W(S,72,128)),'ramp',row(x.el for x in W(S,58,72)))
for g in Counter(x.grp for x in S): v=[x.t for x in S if x.grp==g]; print(g,min(v),max(v))
for a in (126,127,128,129,130,131,132): v=W(S,a,a+1); print('rec',a,len(v),pc([x.el for x in v],95),max(x.at for x in v))
print([(a,pc([x.el for x in W(S,a,a+10)],95)) for a in range(0,250,10)])
