// Variante von trace.c für gepresste Bleche: Umgebungsvariablen SLOPE (Winkelfehler der Normalen, Grad), GAP (toter Rand je Facette, mm),
// GRID (Höhenfeld statt Facettenformel, erzeugt mit blech_feld.gridfile) und GDY (Verschiebung des Höhenfelds längs y, mm).
// Monte-Carlo raytracer: down-facing LED array + faceted reflector
// Coordinates: x right, y forward (beam), z up. Design focus F = origin.
// Facette c ist ein Höhenfeld y = Y_c(x,z) (Paraboloid mit eigener Achse + optionaler Wölbung).
// Zellzuordnung:  RAD 0 -> über (x,z) (Stufenwände parallel zur y-Achse)
//                 RAD 1 -> über die Richtung vom Brennpunkt (Stufenwände liegen auf Strahlen aus F)
// Öffnung: Halbellipse Rx (=R) × Rz in der Projektion des Basis-Paraboloids.
// Usage: trace params.txt out.bin
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>

#define NH 240   /* h: -60..60 deg, 0.5 */
#define NV 201   /* v: -30..20 deg, 0.25 */
#define H0 -60.0
#define DH 0.5
#define V0 -30.0
#define DV 0.25

static int nx, nz, nf, radial = 0, wallref = 1;
static double R, Rz, f0, yfront, dx, dz, OY = 0;
static double *AX, *AY, *AZ, *FI, *CX, *CZ, *XC, *ZC, *DY; static int *ACT;

static uint64_t s[2];
static inline uint64_t rotl(const uint64_t x, int k){return (x<<k)|(x>>(64-k));}
static inline double rnd(void){uint64_t s0=s[0],s1=s[1],r=s0+s1;s1^=s0;s[0]=rotl(s0,55)^s1^(s1<<14);s[1]=rotl(s1,36);return (r>>11)*(1.0/9007199254740992.0);}

static inline int cellxz(double xb, double zb){
  if (zb > 0) zb = -1e-9;
  if ((xb/R)*(xb/R) + (zb/Rz)*(zb/Rz) > 1.0) return -1;
  int ix = (int)floor((xb + R)/dx), iz = (int)floor((zb + Rz)/dz);
  if (ix < 0 || ix >= nx || iz < 0 || iz >= nz) return -1;
  int c = iz*nx + ix; return ACT[c] ? c : -1;
}
// Zelle eines Raumpunkts
static inline int cellX(double x, double y, double z){
  if (!radial) return cellxz(x, z);
  // Strahl vom Wand-Ursprung O=(0,OY,0) durch den Punkt, Schnitt mit dem Basis-Paraboloid y=(x²+z²)/4f - f
  double vx = x, vy = y - OY, vz = z, r = sqrt(vx*vx + vy*vy + vz*vz); if (r < 1e-9) return -1;
  double ux = vx/r, uy = vy/r, uz = vz/r;
  double A = (ux*ux + uz*uz)/(4*f0), B = -uy, C = -f0 - OY, t;
  if (A < 1e-12) { if (B >= 0) return -1; t = -C/B; } else { double D = B*B - 4*A*C; if (D < 0) return -1; t = (-B + sqrt(D))/(2*A); }
  return cellxz(t*ux, t*uz);
}
static inline double Ysurf(int c, double x, double z){
  double ax=AX[c], ay=AY[c], az=AZ[c], f=FI[c];
  double cc = ax*x + az*z + 2*f;
  double q = x*x + z*z - cc*cc;
  double disc = ay*ay*cc*cc - (1-ay*ay)*q;
  if (disc < 0) disc = 0;
  double y = q / (ay*cc + sqrt(disc));
  if (CX[c] != 0 || CZ[c] != 0) { double ddx = x - XC[c], ddz = z - ZC[c]; y += CX[c]*ddx*ddx + CZ[c]*ddz*ddz; }
  return y + DY[c];          /* Verschiebung einzelner Facetten längs der Achse (beweglicher Block) */
}
static double GB[3]={-1e9,1e9,-1e9};   /* GBLK: Bereich, der mit GDY verschoben wird (x0 x1 z0) */
static double WAND=1.6;   /* Gehäusewand als (x/R)²+(z/Rz)²; Umgebungsvariable WAND=1.0: Wand direkt an der Spiegelkante bis yfront */
static double SL=0,GAP=0,GS=0,GX0,GZ0,GX1,GZ1; static int GNX,GNZ; static float *GR=0; static double GDY=0;
static inline int ingrid(double x,double z){return GR && x>GX0&&x<GX1&&z>GZ0&&z<GZ1;}
static inline double gy(double x,double z){double u=(x-GX0)/GS,v=(z-GZ0)/GS;int i=(int)u,j=(int)v; if(i>GNX-2)i=GNX-2; if(j>GNZ-2)j=GNZ-2; if(i<0)i=0; if(j<0)j=0; u-=i;v-=j;
 float *p=GR+(size_t)i*GNZ+j; return (p[0]*(1-u)+p[GNZ]*u)*(1-v)+(p[1]*(1-u)+p[GNZ+1]*u)*v+((GDY!=0 && x>GB[0]&&x<GB[1]&&z>GB[2])?GDY:0);}
static inline int inblk(double x,double z){return x>GB[0]&&x<GB[1]&&z>GB[2];}
static double gauss(void){double a=rnd(),b=rnd();return sqrt(-2*log(a+1e-300))*cos(2*M_PI*b);}
static inline int inside(double x, double y, double z, int *cc){
  int c = cellX(x,y,z); *cc = c;
  if (c < 0) return 0;
  if (ingrid(x,z)) return y < gy(x,z);
  return y < Ysurf(c,x,z);
}

int main(int argc, char **argv){
  FILE *fp = fopen(argv[1],"r");
  if(getenv("WAND"))WAND=atof(getenv("WAND")); if(getenv("SLOPE"))SL=atof(getenv("SLOPE"))*M_PI/180; if(getenv("GAP"))GAP=atof(getenv("GAP")); if(getenv("GDY"))GDY=atof(getenv("GDY")); if(getenv("GBLK"))sscanf(getenv("GBLK"),"%lf %lf %lf",GB,GB+1,GB+2);
  if(getenv("GRID")){FILE*g=fopen(getenv("GRID"),"rb");double hd[5];if(fread(hd,8,5,g)!=5)return 9;GX0=hd[0];GZ0=hd[1];GS=hd[2];GNX=hd[3];GNZ=hd[4];GX1=GX0+(GNX-1)*GS;GZ1=GZ0+(GNZ-1)*GS;GR=malloc((size_t)GNX*GNZ*4);if(fread(GR,4,(size_t)GNX*GNZ,g)!=(size_t)GNX*GNZ)return 9;fclose(g);}
  double srcoff, rho; long nrays; long seed; int dies; double die, pitch; int nbox=0; double BX[8][5];
  if (fscanf(fp, "%lf %lf %lf %d %d %lf %lf %ld %ld %d %lf %lf", &f0,&R,&yfront,&nx,&nz,&srcoff,&rho,&nrays,&seed,&dies,&die,&pitch) != 12) return 3;
  Rz = R;
  if (fscanf(fp, " RZ %lf RAD %d OY %lf", &Rz, &radial, &OY) != 3) { Rz = R; radial = 0; OY = 0; }
  if (fscanf(fp, " WR %d", &wallref) != 1) wallref = 1;
  if (fscanf(fp, " R %d", &nbox) == 1) { for (int b=0;b<nbox;b++) if (fscanf(fp,"%lf %lf %lf %lf %lf",&BX[b][0],&BX[b][1],&BX[b][2],&BX[b][3],&BX[b][4])!=5) return 1; } else nbox=0;
  nf = nx*nz; dx = 2*R/nx; dz = Rz/nz;
  AX=malloc(nf*8);AY=malloc(nf*8);AZ=malloc(nf*8);FI=malloc(nf*8);CX=malloc(nf*8);CZ=malloc(nf*8);XC=malloc(nf*8);ZC=malloc(nf*8);ACT=malloc(nf*sizeof(int));
  for (int i=0;i<nf;i++) if (fscanf(fp,"%d %lf %lf %lf %lf %lf %lf %lf %lf",&ACT[i],&AX[i],&AY[i],&AZ[i],&FI[i],&CX[i],&CZ[i],&XC[i],&ZC[i])!=9) return 2;
  DY = calloc(nf, sizeof(double)); { int hasdy = 0; if (fscanf(fp, " DY %d", &hasdy) == 1 && hasdy) for (int i=0;i<nf;i++) if (fscanf(fp, "%lf", &DY[i]) != 1) return 4; }
  fclose(fp);
  s[0]=0x9E3779B97F4A7C15ULL^seed; s[1]=0xD1B54A32D192ED03ULL+seed*7; for(int i=0;i<20;i++) rnd();
  size_t N = (size_t)(nf+1)*NV*NH;
  float *hist = calloc(N, sizeof(float));
  double arr = (dies-1)*pitch + die;
  double cy = -srcoff - arr/2;
  double e_wr=0,e_rel=0,e_dom=0,e_out=0,e_dir=0,e_abs=0,e_wall=0,e_up=0,e_top=0,e_off=0;
  const double dt = 0.3;
  for (long n=0;n<nrays;n++){
    int di = (int)(rnd()*dies), dj = (int)(rnd()*dies);
    double x = -arr/2 + di*pitch + rnd()*die;
    double y = cy - arr/2 + dj*pitch + rnd()*die;
    double z = 0;
    double ct = sqrt(rnd()), st = sqrt(1-ct*ct), ph = 2*M_PI*rnd();
    double ux = st*cos(ph), uy = st*sin(ph), uz = -ct;
    double w = 1.0; int first = -1, bounces = 0, dead = 0;
    for(;;){
      double t = 0; int hit = 0; double px,py,pz;
      for (int k=0;k<6000;k++){
        double tn = t + dt;
        px = x+ux*tn; py = y+uy*tn; pz = z+uz*tn;
        if (py > yfront) { break; }                                     // Fenster
        if (pz > 1e-6 && bounces>0) { e_top += w; dead=1; break; }      // Kühlkörper oben
        if ((px/R)*(px/R) + (pz/Rz)*(pz/Rz) > WAND) { e_wall += w; e_dom += w; dead=1; break; }  // Gehäuse
        int cc;
        if (inside(px,py,pz,&cc)) {
          double a=t, b=tn;
          for (int it=0; it<30; it++){ double m=0.5*(a+b); int c2; if (inside(x+ux*m,y+uy*m,z+uz*m,&c2)) b=m; else a=m; }
          px = x+ux*a; py = y+uy*a; pz = z+uz*a;
          int ca = cellX(px, py, pz), cb = cellX(x+ux*b, y+uy*b, z+uz*b);
          if (ca != cb && !(ingrid(px,pz) && ingrid(x+ux*b,z+uz*b) && (GDY==0 || inblk(px,pz)==inblk(x+ux*b,z+uz*b)))) {                                                // Stufenwand: verchromt -> spiegelt
            if (ca < 0 || cb < 0 || radial || !wallref) { e_wall += w; dead=1; break; }
            int ixa = ca % nx, iza = ca / nx, ixb = cb % nx, izb = cb / nx;
            if (ixa != ixb) ux = -ux; else uz = -uz;
            (void)iza; (void)izb;
            if (first < 0) first = ca;
            e_wr += w*(1 - rho); w *= rho; bounces++; e_wall += 0;
            x = px - (ixa != ixb ? 0 : 0) + ux*1e-4; y = py + uy*1e-4; z = pz + uz*1e-4;
            hit = 1; break;
          }
          { int inb=0; for (int q=0;q<nbox;q++) if (px>BX[q][0]&&px<BX[q][1]&&py>BX[q][2]&&py<BX[q][3]&&pz>BX[q][4]) inb=1;
            if (inb) { e_wall += w; e_rel += w; dead=1; break; } }
          hit = 1;
          const double e = 1e-3;
          double gx = (Ysurf(cb, px+e, pz) - Ysurf(cb, px-e, pz))/(2*e), gz = (Ysurf(cb, px, pz+e) - Ysurf(cb, px, pz-e))/(2*e);
          if (ingrid(px,pz)) { double q=0.1; gx=(gy(px+q,pz)-gy(px-q,pz))/(2*q); gz=(gy(px,pz+q)-gy(px,pz-q))/(2*q); }
          if (GAP>0) { double fx=(px+R)/dx, fz=(pz+Rz)/dz; fx=fabs(fx-rint(fx))*dx; fz=fabs(fz-rint(fz))*dz; if (fx<GAP||fz<GAP) { e_wall += w; dead=1; break; } }
          double nxv = gx, nyv = -1.0, nzv = gz;
          double nn = sqrt(nxv*nxv+nyv*nyv+nzv*nzv); nxv/=nn; nyv/=nn; nzv/=nn; if (SL>0) { nxv+=SL*gauss(); nyv+=SL*gauss(); nzv+=SL*gauss(); nn=sqrt(nxv*nxv+nyv*nyv+nzv*nzv); nxv/=nn; nyv/=nn; nzv/=nn; }
          double dd = ux*nxv+uy*nyv+uz*nzv;
          ux -= 2*dd*nxv; uy -= 2*dd*nyv; uz -= 2*dd*nzv;
          if (first < 0) first = cb;
          w *= rho; bounces++;
          x = px + ux*1e-4; y = py + uy*1e-4; z = pz + uz*1e-4;
          break;
        }
        t = tn;
      }
      if (dead) break;
      if (hit) { if (bounces > 4) { e_abs += w; dead=1; break; } continue; }
      break;
    }
    e_abs += (1.0 - w);
    if (dead) continue;
    double h = atan2(ux, uy)*180/M_PI;
    double v = atan2(uz, sqrt(ux*ux+uy*uy))*180/M_PI;
    if (uy <= 0) { e_off += w; continue; }
    if (first < 0) e_dir += w; else e_out += w;
    if (v > 0) e_up += w;
    int ih = (int)floor((h - H0)/DH), iv = (int)floor((v - V0)/DV);
    if (ih<0||ih>=NH||iv<0||iv>=NV){ e_off += w; continue; }
    int slot = first < 0 ? nf : first;
    hist[((size_t)slot*NV + iv)*NH + ih] += (float)w;
  }
  FILE *fo = fopen(argv[2],"wb"); fwrite(hist, sizeof(float), N, fo); fclose(fo);
  printf("{\"n\":%ld,\"refl_out\":%.6f,\"direct\":%.6f,\"refl_loss\":%.6f,\"wall\":%.6f,\"top\":%.6f,\"above_h\":%.6g,\"off_grid\":%.6f,\"dom\":%.6f,\"relief\":%.6f,\"wall_refl\":%.6f}\n",
    nrays, e_out/nrays, e_dir/nrays, e_abs/nrays, e_wall/nrays, e_top/nrays, e_up/nrays, e_off/nrays, e_dom/nrays, e_rel/nrays, e_wr/nrays);
  return 0;
}
