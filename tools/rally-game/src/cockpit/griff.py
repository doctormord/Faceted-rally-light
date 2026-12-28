# Aufruf: python3 griff.py left.glb   (npm: @webxr-input-profiles/assets, dist/profiles/generic-hand/left.glb)
# Greifhaltung aus dem Handmodell „generic-hand“ (webxr-input-profiles, MIT, Copyright 2019 Amazon): Finger schließen sich Glied für Glied, bis sie den Kranz berühren
import base64,json,os,re,struct,sys,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
def lade(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+n]);B=d[28+n:]
    def A(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];T={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        return np.frombuffer(B,T,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],k)
    p=J['meshes'][0]['primitives'][0];t=p['attributes'];S=J['skins'][0];N=J['nodes'];nm=[N[j]['name'] for j in S['joints']]
    W={}
    for j in S['joints']:M=np.eye(4);M[:3,:3]=Ro.from_quat(N[j].get('rotation',[0,0,0,1])).as_matrix();M[:3,3]=N[j].get('translation',[0,0,0]);W[N[j]['name']]=M
    JT=A(t['JOINTS_0']).astype(int);WT=A(t['WEIGHTS_0']).astype(float);WT/=WT.sum(1,keepdims=True)
    return dict(P=A(t['POSITION']).astype(float),N=A(t['NORMAL']).astype(float),UV=A(t['TEXCOORD_0']).astype(float),J=JT,W=WT,I=A(p['indices']).reshape(-1,3).astype(int),nm=nm,IB=A(S['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float),R=W)
from scipy.optimize import least_squares
H=lade(sys.argv[1]);SK=1.09
A=np.array([[-1,0,0],[0,0,-1],[0,-1,0]],float)   # Modell -> a außen, b Daumenseite, c Finger
def M4(R,t):M=np.eye(4);M[:3,:3]=R;M[:3,3]=t;return M
RE={n:M4(A@M[:3,:3],A@M[:3,3]*SK) for n,M in H['R'].items()}
P0=H['P']@A.T*SK;N0=H['N']@A.T;nm=H['nm'];dom=H['J'][np.arange(len(P0)),H['W'].argmax(1)];gw=H['W'].max(1)
def haut(G,P=None):
    P=P0 if P is None else P;ph=np.c_[P,np.ones(len(P))];o=np.zeros((len(P),3))
    T=np.array([G[n]@np.linalg.inv(RE[n]) for n in nm])
    for k in range(4):o+=H['W'][:,k,None]*np.einsum('nij,nj->ni',T[H['J'][:,k]],ph)[:,:3]
    return o
def Rx(a):return M4(Ro.from_rotvec([a,0,0]).as_matrix(),[0,0,0])
def pose(R,r,q,T,phi,dick=.0013,wrist=0):
    # Lage der Hand: Kranzachse durch q in der Handfläche, Neigung T, Drehung phi um den Kranz
    B=M4(Ro.from_rotvec([0,phi,0]).as_matrix()@Ro.from_rotvec([-T,0,0]).as_matrix(),[0,0,0])@M4(np.eye(3),-np.array(q))
    G={n:B@M for n,M in RE.items()}
    def ab(p):return np.hypot(np.hypot(p[:,0]+R,p[:,1])-R,p[:,2])-r-dick
    W=lambda n,M:(np.c_[P0[(dom==nm.index(n))&(gw>.55)],np.ones(((dom==nm.index(n))&(gw>.55)).sum())]@(M@np.linalg.inv(RE[n])).T)[:,:3]
    info={}
    for f,(m0,m1,m2) in {'index':(.95,1.5,.9),'middle':(1.05,1.6,1.0),'ring':(1.15,1.65,1.0),'pinky':(1.2,1.6,1.0)}.items():
        N=[f'{f}-finger-'+s for s in ('metacarpal','phalanx-proximal','phalanx-intermediate','phalanx-distal','tip')];w=[]
        for k,mx in ((1,m0),(2,m1),(3,m2)):
            L=np.linalg.inv(RE[N[k-1]])@RE[N[k]];b=0
            for a in np.arange(0,mx,.02):
                M=G[N[k-1]]@L@Rx(-a);d=ab(W(N[k],M)).min()
                if d<-.0012 and a>0:break
                b=a
            G[N[k]]=G[N[k-1]]@L@Rx(-b);w.append(round(float(b),2))
        G[N[4]]=G[N[3]]@np.linalg.inv(RE[N[3]])@RE[N[4]];info[f]=w
    TN=['thumb-metacarpal','thumb-phalanx-proximal','thumb-phalanx-distal','thumb-tip']
    def daumen(x,G):
        G=dict(G);E=lambda v:M4(Ro.from_rotvec(v).as_matrix(),[0,0,0]);G[TN[0]]=B@RE[TN[0]]@E([x[0],x[1],x[2]])
        for k,v in ((1,[x[3],0,0]),(2,[x[4],0,0])):G[TN[k]]=G[TN[k-1]]@np.linalg.inv(RE[TN[k-1]])@RE[TN[k]]@E(v)
        G[TN[3]]=G[TN[2]]@np.linalg.inv(RE[TN[2]])@RE[TN[3]];return G
    def ziel(x):
        g=daumen(x,G);d=[ab(W(n,g[n])).min() for n in TN[1:3]];t=g[TN[3]][:3,3]-g[TN[1]][:3,3];t/=np.linalg.norm(t);tip=g[TN[3]][:3,3]
        return [300*min(d[0],0),300*(d[1]+.001),200*(d[0]-.0005),1.0*(t[0]-ZD[0]),1.0*(t[1]-ZD[1]),1.0*(t[2]-ZD[2]),*(np.array(x[:3])*np.array([.15,.15,.3])),.6*(x[3]+.22),.6*(x[4]+.30)]
    ZD=np.array([-.18,.97,.02]);s=min((least_squares(ziel,x0) for x0 in ([0,0,0,-.2,-.3],[-.4,0,0,-.2,-.2],[.4,0,0,-.2,-.3],[0,.4,0,-.2,-.3],[0,-.4,0,-.2,-.3])),key=lambda s:s.cost);G=daumen(s.x,G);info['daumen']=[round(v,2) for v in s.x]+[round(s.cost,3)]
    V=haut(G);NN=norm(V);V=V+NN*dick;info['tief']=round(float(ab(V).min()*1e3),1);info['wrist']=G['wrist'][:3,3].round(3).tolist();info['arm']=(-G['wrist'][:3,2]).round(2).tolist();return V,G,info,ab(V)+dick
u,idx=np.unique(P0.round(6),axis=0,return_inverse=True);idx=idx.ravel();F=idx[H['I']];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
erst=np.array([np.where(idx==i)[0][0] for i in range(len(u))])
def norm(V):
    p=V[erst];n=np.zeros_like(p);c=np.cross(p[F[:,1]]-p[F[:,0]],p[F[:,2]]-p[F[:,0]])
    for k in range(3):np.add.at(n,F[:,k],c)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;return n[idx]

# Schreibt die Griffhaltung beider Kränze als kompakte Zahlen: Ruhelage, zwei Haltungen, Eigenschatten, Dreiecke
rng=np.random.default_rng(1)
def ao(V,R,r):
    p=V[erst];n=norm(V)[erst];k=96;i=np.arange(k)+.5;z=1-2*i/k;ph=i*2.399963;D=np.c_[np.sqrt(1-z*z)*np.cos(ph),np.sqrt(1-z*z)*np.sin(ph),z]
    a,b,c=p[F[:,0]],p[F[:,1]],p[F[:,2]];e1,e2=b-a,c-a;out=np.zeros(len(p))
    for v in range(len(p)):
        w=D@n[v];g=w>.08;d=D[g];w=w[g];o=p[v]+n[v]*.0012
        h=np.cross(d[:,None],e2[None]);det=(h*e1).sum(-1);det=np.where(abs(det)<1e-12,1e-12,det);s=o-a;u=(h*s).sum(-1)/det;q=np.cross(s,e1);vv=(d@q.T)/det;t=(q*e2).sum(-1)/det
        hit=((u>=0)&(vv>=0)&(u+vv<=1)&(t>0)&(t<.05)).any(1)
        for st in np.linspace(.001,.05,24):x=o+d*st;hit|=np.hypot(np.hypot(x[:,0]+R,x[:,1])-R,x[:,2])<r
        out[v]=(w*~hit).sum()/w.sum()
    # einmal glätten
    s=out.copy();m=np.ones(len(p))
    for x,y in ((0,1),(1,2),(2,0)):np.add.at(s,F[:,x],out[F[:,y]]);np.add.at(m,F[:,x],1)
    return s/m
S16=lambda x:np.round(x*200000).astype('<i2').tobytes();teile=[S16(P0[erst])];info=[]
for R,r,q in ((.175,.0155,(-.003,0,.024)),(.192,.0115,(0,0,.026))):
    V,G,i,_=pose(R,r,q,.8,.5);O=ao(V,R,r);teile+=[S16(V[erst])];teile+=[np.round(O*255).astype('u1').tobytes()];M=G['wrist'];info.append([M[:3,3].round(4).tolist(),(-M[:3,2]).round(3).tolist(),(M[:3,1]).round(3).tolist()]);print(i,O.min(),O.mean())
b=b''.join(teile);b+=b'\0'*(len(b)%2);b+=F.astype('<u2').tobytes()
# Zeile GRIFF in index.html ersetzen
f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../index.html');s=open(f,encoding='utf8').read()
s=re.sub(r"const GRIFF = .*\n",lambda m:"const GRIFF = { n: [%d, %d], lage: %s, netz: '%s' };\n"%(len(erst),len(F),json.dumps(info),base64.b64encode(b).decode()),s);open(f,'w',encoding='utf8').write(s)
