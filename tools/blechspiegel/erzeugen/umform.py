"""Umformung des Blechs als Hindernisproblem (dünne Platte mit Zug zwischen Schale und Werkzeug), Schlüsselbilder für die Animation"""
import os,sys; ZIEL=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R0=os.path.dirname(os.path.dirname(ZIEL)); sys.path.insert(0,R0+'/optics')
import json,base64,tempfile
NPZ=os.path.join(tempfile.gettempdir(),'blech_umform.npz')
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.interpolate import RectBivariateSpline, LinearNDInterpolator, RegularGridInterpolator
import blech_feld as BF
d=BF.design(); FX=RectBivariateSpline(*BF.feld(d,ext=32.,flansch=True)); h=1.25
xs=np.arange(-93.75,93.76,h); zs=np.arange(-102.5,27.6,h); X,Z=np.meshgrid(xs,zs,indexing='ij'); F=FX(xs,zs); n=F.size
inn=(((X/65.25)**2+(np.minimum(Z,0)/80.25)**2)<1)&(Z<.25)                # Stempelfläche, außen Niederhalter
f0=lambda x,z:FX(x,z,grid=False)
# flaches Blech liegt auf: unterer Flansch und obere Ecken
zu,zo=-95.,14.; yu=float(f0(0.,zu)); yo=float(f0(80.,zo)); b=(yo-yu)/(zo-zu); fl=(Z>zu)&(Z<zo)&(((X/82.5)**2+(np.minimum(Z,0)/97.5)**2)<1)
a=float((F-b*Z)[fl].max()); EB=a+b*Z
print('Neigung des aufliegenden Blechs',round(np.degrees(np.arctan(-b)),1),'Grad; tiefste Mitte',round(float((EB-F)[inn].max()),1), 'Niederhalter berührt ab',round(float((EB-F)[~inn&fl].max()),1))
def D(k):
    m=len(k); return sp.diags([np.ones(m-1),-2*np.ones(m),np.ones(m-1)],[-1,0,1]).tolil()
def rand(M): M[0,:]=0; M[-1,:]=0; return M.tocsr()
Ix,Iz=sp.identity(len(xs)),sp.identity(len(zs)); Dx,Dz=rand(D(xs)),rand(D(zs)); e=lambda m:sp.diags([-np.ones(m),np.ones(m)],[0,1],shape=(m-1,m))
Gx,Gz=sp.kron(e(len(xs)),Iz)/h,sp.kron(Ix,e(len(zs)))/h; Lx,Lz=sp.kron(Dx,Iz)/h**2,sp.kron(Ix,Dz)/h**2; Gxz=sp.kron(e(len(xs)),e(len(zs)))/h**2
A=((Lx.T@Lx+Lz.T@Lz+2*Gxz.T@Gxz)*60+(Gx.T@Gx+Gz.T@Gz)*.6+sp.identity(n)*1e-5).tocsc()
def loese(s):
    """s=(Niederhalter, Stempel) Abstand zur Endlage"""
    sh,st=s; lo=np.where(fl|inn,F,-200.).ravel(); up=np.where(inn,F+st,np.where(fl,F+sh,400.)).ravel(); up=np.maximum(up,lo+1e-6); q=1e-5*EB.ravel()+0
    y=np.clip(EB.ravel(),lo,up); alt=None
    for rho in (.01,1.,100.):      # Strafverfahren, Steifigkeit in Stufen
        for it in range(40):
            aU,aL=y>up,y<lo; akt=aU|aL
            if alt is not None and (akt==alt).all() and it: break
            alt=akt; y=sl.spsolve(A+sp.diags(rho*akt.astype(float),format='csc'),q+rho*np.where(aU,up,np.where(aL,lo,0.)))
    y=np.clip(y,lo,up)
    return y.reshape(X.shape),it
KEYS=[(44,99),(36,99),(28,99),(20,99),(12,99),(6,99),(2,99),(0,99),(0,14),(0,10),(0,7),(0,4.5),(0,2.5),(0,1),(0,0)]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    import time; t=time.time(); os.environ['OMP_NUM_THREADS']='1'
    k=KEYS if len(sys.argv)<2 else [KEYS[int(sys.argv[1])]]
    with ProcessPoolExecutor(4) as ex: E=list(ex.map(loese,k))
    for s,(y,it) in zip(k,E): print(s,'Schritte',it,'über Endlage max innen %.1f außen %.1f, unter %.3f'%((y-F)[inn].max(),(y-F)[fl&~inn].max(),(y-F)[fl|inn].min()),round(time.time()-t,1))
    if len(sys.argv)<2: np.savez(NPZ,y=np.array([e[0] for e in E]),F=F,xs=xs,zs=zs,EB=EB,a=a,b=b)
