"""CAD-Teile (STEP) und Blech als Netze für Animation und 3D-Ansicht. Aufruf: python3 netze.py [Teilname ... | blech], ohne Angabe alles (einige Minuten)"""
import os,sys; ZIEL=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R0=os.path.dirname(os.path.dirname(ZIEL)); sys.path.insert(0,R0+'/optics')
import json,base64
import numpy as np, cadquery as cq
from concurrent.futures import ProcessPoolExecutor
B=R0+'/cad/v15b/step/'; G=R0+'/cad/variante_geteilt/step/'; V15=dict(kuehler='kuehlkoerper_alu',led='led_2833_200W')
TEILE='schale frontrahmen klemmrahmen scheibe auflage niederhalter stempel schneidschablone kuehler led'.split()
WAHL=[k for k in sys.argv[1:] if k!='blech'] or ([] if 'blech' in sys.argv else TEILE)
P={k:(B+V15[k]+'.step' if k in V15 else G+k+'.step',.08) for k in WAHL}
def pack(V,N,F):
    lo=V.min(0); s=(V.max(0)-lo).max()/65535; e=lambda a:base64.b64encode(a.tobytes()).decode()
    return dict(lo=lo.tolist(),s=float(s),v=e(np.round((V-lo)/s).astype('<u2')),n=e(np.round(N*127).astype('i1')),f=e(F.astype('<u4')),t=len(F))
def nrm(V,F):
    N=np.zeros_like(V); c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for k in range(3): np.add.at(N,F[:,k],c)
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
def one(k):
    s=cq.importers.importStep(P[k][0]).val(); s.mesh(P[k][1],.25); VV,NN,FF,o=[],[],[],0
    for f in s.Faces():
        v,t=f.tessellate(P[k][1],.25)
        if not t: continue
        V=np.array([p.toTuple() for p in v]); F=np.array(t); VV.append(V); NN.append(nrm(V,F)); FF.append(F+o); o+=len(V)
    V,N,F=map(np.concatenate,(VV,NN,FF)); return k,pack(V,N,F)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: M=dict(ex.map(one,P))
    for k,m in M.items(): json.dump(m,open(f'{ZIEL}/{k}.json','w')); print(k,m['t'],'Dreiecke')
    if WAHL!=TEILE and WAHL: sys.exit()
    M={}
    import blech_feld as BF; from scipy.interpolate import RectBivariateSpline; from blech_zuschnitt import netz
    from shapely.geometry import Polygon,Point,box; from shapely import contains_xy
    d=BF.design(); x0,x1,z0,z1=BF.grenzen(d); n=lambda a,b,h:np.linspace(a,b,int(round((b-a)/h))+1); F={k:RectBivariateSpline(*BF.feld(d,ext=16.,bereich=k)) for k in ('block','schale')}
    t=np.linspace(np.pi,2*np.pi,181); D=Polygon(np.c_[d.R*np.cos(t),d.Rz*np.sin(t)]); T=box(x0,z0,x1,-1.); L=box(x0-.25,z0-.25,x1+.25,1.)
    from shapely import constrained_delaunay_triangles as cdt, polygons
    def blech(f,um,h):      # Rand exakt am Umriss geschnitten statt in Gitterstufen; Normalen 16 Bit, sonst wellen die Spiegelungen
        S=F[f]; b=um.bounds; xs,zs=n(b[0],b[2],h),n(b[1],b[3],h); V,Q=netz(xs,zs,S(xs,zs)); xz=V[:,[0,2]]; P=polygons(xz[Q]); import shapely; shapely.prepare(um)
        voll=shapely.contains(um,P); teil=~voll&shapely.intersects(um,P); neu=[]
        for p in shapely.intersection(P[teil],um):
            for q in getattr(p,'geoms',[p]):
                if q.geom_type=='Polygon' and q.area>1e-6: neu+=[np.array(t.exterior.coords)[:3] for t in cdt(q).geoms]
        neu=np.array(neu); xz=np.r_[xz,neu.reshape(-1,2)]; Q=np.r_[Q[voll],np.arange(len(neu)*3).reshape(-1,3)+len(V)]
        a,c=xz[:,0],xz[:,1]; V=np.c_[a,S(a,c,grid=False),c]; g=np.c_[-S(a,c,dx=1,grid=False),np.ones(len(a)),-S(a,c,dy=1,grid=False)]; N=g/np.linalg.norm(g,axis=1)[:,None]
        K=V[Q]; kehr=np.cross(K[:,1]-K[:,0],K[:,2]-K[:,0])[:,1]<0; Q[kehr]=Q[kehr][:,::-1]
        r=np.round(V,4); _,e,i=np.unique(r,axis=0,return_index=True,return_inverse=True); Q=i.ravel()[Q]; Q=Q[(Q[:,0]!=Q[:,1])&(Q[:,1]!=Q[:,2])&(Q[:,0]!=Q[:,2])]; u,j=np.unique(Q,return_inverse=True); V,N=V[e][u],N[e][u]
        q=V[j.reshape(-1,3)][:,:,[0,2]]; p1,p2=q[:,1]-q[:,0],q[:,2]-q[:,0]; ar=.5*np.abs(p1[:,0]*p2[:,1]-p1[:,1]*p2[:,0]).sum(); print('Fläche Netz/Umriss',round(ar,2),round(um.area,2))
        m=pack(V,N,j.reshape(-1,3)); m['n']=base64.b64encode(np.round(N*32767).astype('<i2').tobytes()).decode(); m['k']=2; return m
    F['schale']=RectBivariateSpline(*BF.feld(d,ext=16.,flansch=True))
    # Blechrand: 4 mm, oben auf 1,1 mm auslaufend, immer 0,4 mm neben der Dichtnut (Nutmitte wie nutlinie() in step_build_schale.py)
    x,z=d.R*np.cos(t),d.Rz*np.sin(t); nx,nz=x/d.R**2,z/d.Rz**2; l=np.hypot(nx,nz); u=np.clip((-2-z)/14,0,1); m=np.minimum(4.,3.1+3.7*u*u*(3-2*u)-1.6-.4)
    rand=Polygon(np.r_[np.c_[x+m*nx/l,z+m*nz/l],[[d.R+m[-1],1],[-d.R-m[0],1]]]).intersection(box(-90,-99,90,-.3)).difference(box(-18,-8,9,1)); assert rand.is_valid
    M['f_teil']=blech('schale',rand,.5); M['f_rand2']=blech('schale',D.buffer(10).difference(rand),.6)
    for k,m in M.items(): json.dump(m,open(f'{ZIEL}/{k}.json','w')); print(k,m['t'],os.path.getsize(f'{ZIEL}/{k}.json')//1000,'kB')
