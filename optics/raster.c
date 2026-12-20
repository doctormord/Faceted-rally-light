// tiny z-buffer renderer: raster in.bin W H out.pgm  (in.bin: nt, then nt*9 floats in view coords x,y right/up, z toward viewer)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int W=atoi(v[2]),H=atoi(v[3]);int nt;fread(&nt,4,1,f);
float*t=malloc(nt*36);fread(t,36,nt,f);fclose(f);float*zb=malloc(W*H*4);unsigned char*im=malloc(W*H);
for(int i=0;i<W*H;i++){zb[i]=-1e30f;im[i]=255;}
float lx=0.35,ly=0.55,lz=0.75;float ln=sqrtf(lx*lx+ly*ly+lz*lz);lx/=ln;ly/=ln;lz/=ln;
for(int k=0;k<nt;k++){float*p=t+9*k;float ax=p[3]-p[0],ay=p[4]-p[1],az=p[5]-p[2],bx=p[6]-p[0],by=p[7]-p[1],bz=p[8]-p[2];
float nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx;float nn=sqrtf(nx*nx+ny*ny+nz*nz);if(nn<1e-12)continue;nx/=nn;ny/=nn;nz/=nn;
if(nz<0){nx=-nx;ny=-ny;nz=-nz;}
float sh=0.18f+0.82f*fmaxf(0,nx*lx+ny*ly+nz*lz);sh=0.15f+0.6f*sh+0.25f*powf(fmaxf(0,nz),20);
int x0=floorf(fminf(p[0],fminf(p[3],p[6]))),x1=ceilf(fmaxf(p[0],fmaxf(p[3],p[6])));int y0=floorf(fminf(p[1],fminf(p[4],p[7]))),y1=ceilf(fmaxf(p[1],fmaxf(p[4],p[7])));
if(x0<0)x0=0;if(y0<0)y0=0;if(x1>W-1)x1=W-1;if(y1>H-1)y1=H-1;
float d=(p[4]-p[7])*(p[0]-p[6])+(p[6]-p[3])*(p[1]-p[7]);if(fabsf(d)<1e-12)continue;
for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;
float w0=((p[4]-p[7])*(px-p[6])+(p[6]-p[3])*(py-p[7]))/d,w1=((p[7]-p[1])*(px-p[6])+(p[0]-p[6])*(py-p[7]))/d,w2=1-w0-w1;
if(w0<0||w1<0||w2<0)continue;float z=w0*p[2]+w1*p[5]+w2*p[8];int id=(H-1-y)*W+x;if(z>zb[id]){zb[id]=z;im[id]=(unsigned char)fminf(255,sh*255);}}}
f=fopen(v[4],"wb");fprintf(f,"P5 %d %d 255\n",W,H);fwrite(im,1,W*H,f);fclose(f);if(c>5){f=fopen(v[5],"wb");fwrite(zb,4,W*H,f);fclose(f);}return 0;}
