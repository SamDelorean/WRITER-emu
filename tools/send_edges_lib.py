import sys
from collections import Counter
def load(p):
    return [tuple(map(int,l.split())) for l in open(p) if l.strip()]
def bursts(ev):
    # rising edges times; carrier period ~52083ns; burst = run of rising edges with gap<=~80us
    r=[t for t,l in ev if l==1 and t>0]
    out=[];s=r[0];p=r[0];n=1
    for t in r[1:]:
        if t-p>90000:
            out.append((s,p,n));s=t;n=0
        p=t;n+=1
    out.append((s,p,n));return out

B=52083*32/ (32)  # pulse period ns
BIT=32*52083       # ns per bit (32 pulses)
def bits(f):
    b=bursts(load(f)); out=[]
    t0=b[0][0]
    # build per-bit levels: 1 = carrier on
    end=b[-1][1]
    n=int((end-t0)/BIT)+2
    lv=[0]*n
    for s,e,c in b:
        i0=int(round((s-t0)/BIT)); i1=int(round((e+52083-t0)/BIT))
        for i in range(i0,min(i1,n)): lv[i]=1
    return lv
