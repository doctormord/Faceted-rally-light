#!/bin/bash
# W1: breite flache Öffnung 200 × 90 mm, Block mittig nahe LED (wie v15)
cd "$(dirname "$0")"
export RF=26 YMAX=45 SPF=0.05 SPW=20 GLW=20000 LAMB=0.05 HV0=0.8 HVS=1.8 RR=100 RRZ=90 RNX=18 RNZ=8
BLOCKZ=3-7 BLOCKX=4-13 HSIG=7 python3 optimize_bi2.py design_w1.json > w1.log 2>&1
# W2: gleiche Öffnung, Block = untere (LED-ferne) Reihen über die volle Breite, Fernlicht-Hotspot enger
BLOCKZ=0-4 BLOCKX=0-17 HSIG=5 python3 optimize_bi2.py design_w2.json > w2.log 2>&1
echo fertig > w_done.txt
