#!/usr/bin/env python3
"""Decode a WRITER_SEND_EDGES file -> prints pair stats and the data bytes (L) as repr; optional out file."""
import sys
sys.path.insert(0,'.')
src=open('decode_send_ir.py').read().split("vals=[v for")[0].replace("__file__.rsplit('/',1)[0]","'.'")
exec(src)
vals=[v for _,_,v in out]
pairs=len(vals)//2
good=sum(1 for k in range(pairs) if vals[2*k]^vals[2*k+1]==0xAA)
L=bytes(vals[0::2]) if True else b''
print("frames",len(vals),"pairs",pairs,"good",good)
import os
if os.environ.get("OUT"): open(os.environ["OUT"],"wb").write(bytes(vals[0:2*pairs:2]))
print(bytes(vals[0:2*pairs:2]))
