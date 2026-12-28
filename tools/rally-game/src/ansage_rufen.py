"""Gerufen statt gesprochen. Mehr Stimmkraft heißt: höhere und weiter gespannte Stimme, hellere Obertöne, weiter offener Mund (erster Formant höher), längere Vokale, Anspannung im Hals.
rufen(x, sr, k, rng): k 0 bis 1, x gesprochene Aufnahme"""
import numpy as np, pyworld as pw
def rufen(x,sr,k,rng):
    x=np.asarray(x,float);f0,t=pw.harvest(x,sr,f0_floor=60,f0_ceil=450,frame_period=5);f0=pw.stonemask(x,f0,t,sr);sp=pw.cheaptrick(x,f0,t,sr);ap=pw.d4c(x,f0,t,sr);v=f0>0
    if v.sum()<20:return x
    m=np.exp(np.log(f0[v]).mean());hoch=2**(k*rng.uniform(3.5,5.5)/12);weit=1+k*rng.uniform(.1,.45)
    e=np.log(sp.sum(1)+1e-12);e=(e-e.max());laut=np.clip(1+e/6,0,1)   # betonte Silben gehen am höchsten
    g=np.where(v,m*hoch*(np.maximum(f0,1)/m)**weit*2**(k*1.8*laut/12),0);zitt=np.interp(np.arange(len(g)),np.arange(0,len(g)+8,8),rng.normal(0,1,len(np.arange(0,len(g)+8,8))));g=np.where(v,g*2**(k*.18*zitt/12),0)
    f=np.linspace(0,sr/2,sp.shape[1]);warp=f/(1+k*.13*np.exp(-((np.log2(np.maximum(f,1)/650))/.8)**2)+k*.03);S=np.array([np.interp(warp,f,z) for z in np.log(sp+1e-16)])
    S+=np.log(10)/10*k*np.interp(np.log2(np.maximum(f,20)),np.log2([20,250,700,1500,3000,5000,9000]),[-5,-4,0,6,9,7,3])
    a=ap.copy();a[v]=np.clip(a[v]+k*.10*np.interp(f,[0,1500,4000,9000],[0,.4,1,1]),0,1)
    dehn=np.where(v&(e>-3.2),1+k*rng.uniform(.12,.3),1-k*.12);p=np.concatenate([[0],np.cumsum(dehn)]);q=np.arange(0,p[-1]);j=np.clip(np.interp(q,p,np.arange(len(p))),0,len(f0)-1);n=np.round(j).astype(int)
    y=pw.synthesize(np.ascontiguousarray(g[n]),np.ascontiguousarray(np.exp(S[n])),np.ascontiguousarray(a[n]),sr,5)
    n_=sr//100;r=np.sqrt(np.convolve(y**2,np.ones(n_)/n_,'same'))+1e-6;s=.25*r.max();y=y*np.where(r>s,(r/s)**(-.45*k),1);y/=np.abs(y).max()
    return np.tanh(y*(1+1.2*k))/np.tanh(1+1.2*k)*.9
