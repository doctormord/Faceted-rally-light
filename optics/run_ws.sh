#!/bin/bash
cd "$(dirname "$0")"
export RF=26 YMAX=45 GLW=20000 LAMB=0.05 HV0=0.8 HVS=1.8 RR=100 RRZ=90 RNX=18 RNZ=8 SPF=0.12 SPW=60
BLOCKZ=3-7 BLOCKX=4-13 HSIG=7 python3 optimize_bi2.py design_w1s.json > w1s.log 2>&1
BLOCKZ=0-4 BLOCKX=0-17 HSIG=5 python3 optimize_bi2.py design_w2s.json > w2s.log 2>&1
echo fertig > ws_done.txt
