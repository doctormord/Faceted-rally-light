#!/bin/bash
# M1: Öffnung 170 × 85 mm, 16 × 8 Facetten, Block 10 × 5 mittig nahe LED, Seitenlicht wie W1s
cd "$(dirname "$0")"
export RF=26 YMAX=45 GLW=20000 LAMB=0.05 HV0=0.8 HVS=1.8 RR=85 RRZ=85 RNX=16 RNZ=8 SPF=0.12 SPW=60
BLOCKZ=3-7 BLOCKX=3-12 HSIG=7 python3 optimize_bi2.py design_m1.json > m1.log 2>&1
echo fertig > m_done.txt
