#!/usr/bin/env python3
"""Decode WRITER_SEND_EDGES log. Firmware (ROM 0x0680): per byte 1 start bit (carrier ON),
8 data bits LSB first (bit 0 = carrier ON, bit 1 = quiet), 2 stop bits quiet; unit = 31 carrier
loops (~32.2 pulses of 52.08 us). Bytes are sent as pairs L, L^AA.
Usage: decode_send_ir.py edges.txt [maxbytes]"""
import sys
sys.path.insert(0, __file__.rsplit('/',1)[0])
from send_edges_lib import load, bursts
PER=52083; T=32.2*PER
b=bursts(load(sys.argv[1])); mx=int(sys.argv[2]) if len(sys.argv)>2 else 10**9
def on(t):
    for s,e,c in b:
        if s-0.3*T<=t<=e+PER+0.3*T: return True
        if s>t+T: break
    return False
out=[];i=0
while i<len(b) and len(out)<mx:
    s=b[i][0]; bits=[0 if on(s+(k+0.5)*T) else 1 for k in range(11)]
    # bit0 start (should be 0)
    v=sum(bits[1+k]<<k for k in range(8)); out.append((s,bits[0],v))
    nxt=s+10.5*T
    while i<len(b) and b[i][0]<nxt: i+=1
vals=[v for _,_,v in out]
print("frames",len(vals),"start-bit ok",sum(1 for _,st,_ in out if st==0))
pairs=len(vals)//2
print("pairs L^L2==AA:",sum(1 for k in range(pairs) if vals[2*k]^vals[2*k+1]==0xAA),"/",pairs)
print(bytes(vals[0:80:2]).hex())
print(bytes(vals[0:80]).hex())
