#!/bin/bash
cd "$(dirname "$0")"
export RF=26 YMAX=45 GLW=20000 LAMB=0.05 HV0=0.8 HVS=1.8 RR=85 RRZ=85 RNX=16 RNZ=8 BLOCKZ=3-7 BLOCKX=3-12
SPF=0.08 SPW=40 HSIG=7 python3 optimize_bi2.py design_m2.json > m2.log 2>&1
SPF=0.08 SPW=40 HSIG=6 python3 optimize_bi2.py design_m3.json > m3.log 2>&1
echo fertig > m23_done.txt
