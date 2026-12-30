"""Schlüsselbilder je Netzpunkt, Schnittlinie, Dichtschnüre, Strahlen, Lichtverteilung -> ../*.json. Vorher umform.py und netze.py laufen lassen"""
import sys,os,json,base64
from umform import *
import blech_zuschnitt as BZ
from shapely.geometry import Polygon
J=lambda n:json.load(open(f'{ZIEL}/{n}.json')); b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def ecken(n): m=J(n); return np.frombuffer(base64.b64decode(m['v']),'<u2').reshape(-1,3)*m['s']+np.array(m['lo']), np.frombuffer(base64.b64decode(m['f']),'<u4').reshape(-1,3)
Q=np.load(NPZ)
# Abwicklung wie blech_zuschnitt.zuschnitt(True)
hh=.7; S=RectBivariateSpline(*BF.feld(d,ext=16.,flansch=True)); t=np.linspace(np.pi,2*np.pi,181); teil=Polygon(np.c_[d.R*np.cos(t),d.Rz*np.sin(t)]); um=teil.buffer(10.); bb=um.bounds
from shapely import contains_xy
nn=lambda p,q:np.linspace(p,q,int(round((q-p)/hh))+1); xa,za=nn(bb[0]-1,bb[2]+1),nn(bb[1]-1,bb[3]+1); P,T=BZ.netz(xa,za,S(xa,za)); T=T[contains_xy(um.buffer(1.),P[:,0],P[:,2])[T].all(1)]; u,inv=np.unique(T,return_inverse=True); P,T=P[u],inv.reshape(-1,3)
U,zug,_,_=BZ.abwickeln(P,T,200); A0=P[:,[0,2]]; m0,m1=U.mean(0),A0.mean(0); W,s,Vt=np.linalg.svd((U-m0).T@(A0-m1)); Rq=(W@Vt); U=(U-m0)@Rq+m1; print('Zuschnitt',np.ptp(U,0).round(1),'Verschiebung zur Endlage max',np.linalg.norm(U-A0,axis=1).max().round(1))
co=1/np.hypot(1,b); flach=np.c_[U[:,0],(U[:,1]-14)*co+14]          # aufliegendes Blech ist geneigt
g=lambda y:RegularGridInterpolator((Q['xs'],Q['zs']),y,bounds_error=False,fill_value=None)
W3=[(lambda Sp:(lambda p:Sp(p[:,0],p[:,1],grid=False)))(RectBivariateSpline(Q['xs'],Q['zs'],y)) for y in Q['y']]; Fs=lambda p:FX(p[:,0],p[:,1],grid=False)
EB_=lambda p:float(Q['a'])+float(Q['b'])*p[:,1]
fl2=lambda V:.5*np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1).sum()
h3=lambda p,y:np.c_[p[:,0],y,p[:,1]]; aE=fl2(P); aF=fl2(h3(flach,EB_(flach))); lam=[]
def hoehe(k,p):
    sh,st=KEYS[k]; i=((p[:,0]/65.25)**2+(np.minimum(p[:,1],0)/80.25)**2<1)&(p[:,1]<.25); f=Fs(p); w=W3[k](p)-f; auf=((p[:,0]/82.5)**2+(np.minimum(p[:,1],0)/97.5)**2<1)
    return np.where(i&(st>2),f+np.maximum(w,0),np.where(auf|i,f+np.clip(w,0,np.where(i,st,sh)),f+w))      # frei gespannt: glatt lassen, nahe der Endlage genau an die Facetten
for k in range(len(KEYS)):
    if k==len(KEYS)-1: lam.append(1.); break
    lo,hi=0.,1.; fort=max(0,(k-7)/(len(KEYS)-8))
    for _ in range(14):
        m=(lo+hi)/2; p=flach+(A0-flach)*m; ziel=aF+(aE-aF)*fort
        if fl2(h3(p,hoehe(k,p)))>ziel: lo=m
        else: hi=m
    lam.append(max((lo+hi)/2,lam[-1] if lam else 0))
print('Einzug',np.round(lam,2),'Fläche flach/geformt',round(aF),round(aE))
I=LinearNDInterpolator(A0,flach); aus={}
for n in ('f_teil','f_rand2'):
    V,_=ecken(n); p1=V[:,[0,2]]; p0=I(p1); assert np.isfinite(p0).all(),n
    Y=[EB_(p0)]+[hoehe(k,p0+(p1-p0)*lam[k]) for k in range(len(KEYS)-1)]+[V[:,1]]; Y=np.array(Y); print(n,'Abweichung letzte Stufe',np.abs(Y[-2]-Y[-1]).max().round(2)); lo,sc=float(Y.min()),float(np.ptp(Y)/65535)
    aus[n]=dict(xz=b64(p0.astype('<f4')),y=[b64(np.round((y-lo)/sc).astype('<u2')) for y in Y],lo=lo,s=sc)
json.dump(dict(keys=[[60,99]]+[list(k) for k in KEYS],lam=[0.]+lam,netze=aus),open(ZIEL+'/umform.json','w'))
# Linien
import step_build_schale as C; S1=C.S
x,z=d.R*np.cos(t),d.Rz*np.sin(t); nx,nz=x/d.R**2,z/d.Rz**2; l=np.hypot(nx,nz); q=np.clip((-2-z)/14,0,1); m=np.minimum(4.,3.1+3.7*q*q*(3-2*q)-2.0)
rand=Polygon(np.r_[np.c_[x+m*nx/l,z+m*nz/l],[[d.R+m[-1],1],[-d.R-m[0],1]]]).intersection(__import__('shapely').box(-90,-99,90,-.3)).difference(__import__('shapely').box(-18,-8,9,1))
r_=lambda L:np.round(np.asarray(L),2).tolist(); K=np.array(__import__('shapely').segmentize(rand,1.).exterior.coords); schnitt=np.c_[K[:,0],S(K[:,0],K[:,1],grid=False)+.25,K[:,1]]
N=C.nutlinie()[::2]; yn=BF.flansch_hoehe(d,N[:,0],N[:,1])+C.SITZ-C.STUFE; nut=np.c_[N[:,0],yn+.98,N[:,1]]; nut[[0,-1],2]=.9
_,ip=S1.seal_ring(0,1); kk=np.array(__import__('shapely').segmentize(ip.buffer(C.GROOVE_C),2.).exterior.coords); kk=np.c_[kk,np.full(len(kk),1.65)]
D_=teil.buffer(C.FG_C); yF=S1.yF+C.VOR; gl=np.array(__import__('shapely').segmentize(D_,2.).exterior.coords); gl=np.c_[gl[:,0],np.full(len(gl),yF-3-.95),gl[:,1]]
schr=[[*map(float,(x,z,y))] for x,z,y in C.schrauben(None)]
# Strahlen: LED -> Spiegel -> Front
rng=np.random.default_rng(3); n=60000; o=np.c_[rng.uniform(-4.1,4.1,n),rng.uniform(-8.5,-.3,n),np.zeros(n)]; ct=np.sqrt(rng.random(n)); ph=2*np.pi*rng.random(n); st=np.sqrt(1-ct**2); v=np.c_[st*np.cos(ph),st*np.sin(ph),-ct]
hit=np.full(n,np.nan); innen=lambda p:(p[:,0]/65)**2+(p[:,2]/80)**2<1
for k in range(1,1100):
    w=k*.12; p=o+v*w; j=np.isnan(hit)&innen(p)&(p[:,2]<0); j[j]=p[j][:,1]<S(p[j][:,0],p[j][:,2],grid=False); hit[j]=w
j=np.isfinite(hit); o,v,p=o[j],v[j],(o+v*hit[:,None])[j]; G=np.c_[-S(p[:,0],p[:,2],dx=1,grid=False),np.ones(len(p)),-S(p[:,0],p[:,2],dy=1,grid=False)]; G/=np.linalg.norm(G,axis=1)[:,None]; r=v-2*(v*G).sum(1)[:,None]*G
e=p+r*((44-p[:,1])/np.maximum(r[:,1],1e-6))[:,None]; ok=(r[:,1]>.2)&(e[:,2]<-.8)&((e[:,0]/65)**2+(e[:,2]/80)**2<1); print('Strahlen Spiegel getroffen',j.mean().round(2),'direkt aus der Front',ok.mean().round(2)); w=np.flatnonzero(ok)[:420]
json.dump(dict(schnitt=r_(schnitt),nut=r_(nut),kk=r_(kk),glas=r_(gl),schrauben=r_(schr),tpos=r_(S1.tpos),yF=yF,strahl=r_(np.c_[o[w],p[w],r[w]])),open(ZIEL+'/linien.json','w'))
