#!/usr/bin/env python3
"""Decode WRITER_SEND_EDGES log ("<ns> <level>") into bytes.
Firmware frame (ROM 0x0680): 9 bits per byte, bit period = min edge interval.
Usage: decode_send_edges.py edges.txt  -> prints period, hex of bytes (pairs L, L^AA)."""
import sys
ev=[tuple(map(int,l.split())) for l in open(sys.argv[1]) if l.strip()]
if len(ev)<4: sys.exit("few edges: %d"%len(ev))
gaps=[b[0]-a[0] for a,b in zip(ev,ev[1:]) if b[0]-a[0]>0]
T=min(gaps)
print("edges",len(ev),"bit period ns",T)
# idle gap > 12 bit periods starts a new byte
out=[];i=0
while i<len(ev):
    t0=ev[i][0]; j=i
    while j+1<len(ev) and ev[j+1][0]-ev[j][0]<12*T: j+=1
    bits=[];lvl=1 if i==0 else 1-ev[i][1]
    # sample levels at t0+k*T+T/2
    def at(t):
        l=ev[i][1]^1
        for k in range(i,j+1):
            if ev[k][0]<=t: l=ev[k][1]
        return l
    bits=[at(t0+k*T+T//2) for k in range(10)]
    out.append(bits); i=j+1
print(len(out),"groups")
for b in out[:40]: print("".join(map(str,b)))
