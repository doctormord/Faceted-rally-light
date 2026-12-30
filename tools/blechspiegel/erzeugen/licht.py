"""Lichtverteilung der geteilten Lampe mit dem Raytracer (85 % Reflexion) -> ../licht.json"""
import os,sys; ZIEL=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R0=os.path.dirname(os.path.dirname(ZIEL)); sys.path.insert(0,R0+'/optics')
import json,base64,tempfile
import numpy as np, blech_feld as B; from concurrent.futures import ThreadPoolExecutor; from scipy.ndimage import gaussian_filter
d=B.design(); d.yfront=lambda:44.0; x,z,Y=B.feld(d,ext=4.,flansch=True); fn=B.gridfile(d,x,z,Y,os.path.join(tempfile.gettempdir(),'blech_licht.grid')); B.trace(d,0.,{'GRID':fn,'WAND':1.0},n=1000)
with ThreadPoolExecutor(4) as ex: L=np.mean(list(ex.map(lambda s:B.trace(d,0.,{'GRID':fn,'WAND':1.0},n=2_500_000,seed=s),(1,2,3,4))),0)
use=(L/1000*B.OM)[(B.V>-12)&(B.V<1)][:,abs(B.H)<40].sum(); L=gaussian_filter(L,(1.2,.8)); m=L.max(); print('Spitze kcd/klm',m/1000,'nutzbar',use,L.shape,B.H[[0,-1]],B.V[[0,-1]])
json.dump(dict(nh=L.shape[1],nv=L.shape[0],h0=float(B.H[0]),v0=float(B.V[0]),dh=.5,dv=.25,max=float(m),i=base64.b64encode(np.round(np.sqrt(L/m)*65535).astype('<u2').tobytes()).decode()),open(ZIEL+'/licht.json','w'))
