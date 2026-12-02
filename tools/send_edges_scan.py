import sys
from send_edges_lib import load,bursts
T=32.2*52083
f=sys.argv[1]
b=bursts(load(f)); t0=b[0][0]
n=int((b[-1][1]-t0)/T)+3
lv=[0]*n
for s,e,c in b:
    i0=round((s-t0)/T); w=max(1,round((c)/32.2))
    for i in range(i0,min(i0+w,n)): lv[i]=1
print(n,"".join(map(str,lv[:120])))
best=[]
for inv in (0,1):
 L=[x^inv for x in lv]
 for FL in (8,9,10,11):
  for off in range(FL):
   fr=[L[i:i+FL] for i in range(off,len(L)-FL+1,FL)]
   for lo in range(0,FL-7):
    for msb in (0,1):
     vals=[]
     for fb in fr:
       d=fb[lo:lo+8]
       if not msb: d=d[::-1]
       v=0
       for x in d: v=(v<<1)|x
       vals.append(v)
     for ph in (0,1):
       ok=sum(1 for i in range(ph,len(vals)-1,2) if vals[i]^vals[i+1]==0xAA)
       best.append((ok,inv,FL,off,lo,msb,ph,vals))
best.sort(key=lambda x:-x[0])
for ok,inv,FL,off,lo,msb,ph,vals in best[:3]:
    print(ok,len(vals)//2,"inv",inv,"FL",FL,"off",off,"lo",lo,"msb",msb,"ph",ph)
    print(bytes(vals[:50]).hex())
