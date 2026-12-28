/* Nachtrally: mitgehende Musik. Reines Rechnen ohne Browser, damit dieselbe Datei als Vorlage für andere Spielfassungen dient (AudioWorklet, C++, Prüfskript in node).
   Alles ist hier erzeugt: keine Aufnahmen, keine fremden Melodien.

   const { Spannung, Musik } = NR_MUSIK();

   Spannung.schritt(dt, e) -> 0..1, einmal je Bild aufrufen. Eingangswerte (alle wahlfrei):
     tempo    m/s                          quer     Querbeschleunigung in g, aus Tempo² mal Krümmung
     drift    Schwimmwinkel in Grad        rand     Abstand zum Straßenrand in m (0 = Kante)
     gefahr   0..1, was neben der Straße liegt: 0 Wiese, 0.5 Wald, 1 Mauer oder Abgrund
     bremse   0..1                         luft     true, solange alle Räder in der Luft sind
     gegner   Abstand zum Gegner in m      treffer  true in dem Bild, in dem es kracht

   Musik(abtastrate): .setze({ modus, spannung, leise }) jederzeit, .treffer() beim Aufprall, .rechne(L, R, n) füllt n Werte
     modus    'menue' | 'fahrt' | 'ziel' | 'still'
     spannung 0..1 wählt fünf Stufen: Flächen, E-Piano und Bass, leichter Beat, rollender Break mit Congas, Melodie, dichter Break mit Ride. Mehr Spannung heißt mehr Bewegung, nie mehr Verzerrung. Neue Stufen setzen immer auf der Eins ein
     leise    0..1, senkt die Musik ab, solange der Beifahrer spricht */
globalThis.NR_MUSIK = function () {
  const k01 = x => x < 0 ? 0 : x > 1 ? 1 : x, hz = n => 440*Math.pow(2, (n - 69)/12);

  class Spannung {
    constructor() { this.wert = 0; this.ziel = 0; }
    schritt(dt, e) {
      const t = k01((e.tempo || 0)/42), nah = k01(1 - Math.max(0, e.rand ?? 9)/1.6)*(e.gefahr ?? 0.4);
      let z = 0.60*Math.pow(t, 0.85) + 0.20*k01(((e.quer || 0) - 0.25)/0.75) + 0.22*k01(((e.drift || 0) - 6)/24)*k01(t*3) + 0.22*nah*k01(t*2)
        + 0.12*k01(e.bremse || 0)*k01((t - 0.35)*2.5) + (e.luft ? 0.25 : 0) + (e.gegner != null ? 0.14*k01(1 - Math.abs(e.gegner)/30)*k01(t*3) : 0);
      this.ziel = k01(z); if (e.treffer) this.wert *= 0.35;
      this.wert += (this.ziel - this.wert)*(1 - Math.exp(-dt/(this.ziel > this.wert ? 1.3 : 4.5))); return this.wert; }
  }

  // ---- Komposition: atmosphärischer, jazziger Drum and Bass, c-Moll, 170 Schläge je Minute. Alle Töne liegen in der Tonart ----
  const BPM = 170, SWING = 0.07;
  // Basston, Terz, Septime (in Halbtönen), vier Töne für das E-Piano, fünf weit gelegte Töne für die Fläche. Von Akkord zu Akkord bewegt sich jede Flächenstimme höchstens um eine Terz oder bleibt liegen
  const AKK = { C: [36, 3, 10, [51, 55, 58, 62], [51, 58, 62, 67, 74]], F: [41, 3, 10, [56, 60, 63, 67], [51, 56, 60, 67, 72]], A: [44, 4, 11, [55, 58, 60, 63], [51, 55, 60, 67, 70]], G: [43, 3, 10, [53, 58, 60, 62], [50, 58, 60, 65, 74]], E: [39, 4, 11, [55, 58, 62, 65], [50, 55, 58, 65, 74]], B: [34, 4, 10, [56, 60, 63, 65], [51, 56, 60, 65, 72]] };
  const FORM = [['C', 'C', 'C', 'C', 'A', 'A', 'A', 'A'], ['F', 'F', 'F', 'F', 'B', 'B', 'G', 'G'], ['E', 'E', 'E', 'E', 'F', 'F', 'F', 'F'], ['A', 'A', 'G', 'G', 'F', 'F', 'B', 'B']], MENUE = ['C', 'C', 'C', 'C', 'A', 'A', 'F', 'F'];
  // Akkordanschläge je Doppeltakt und Stufe: [Schritt, Stärke]
  const TASTEN = [[[[0, 0.9]], [[6, 0.5]]], [[[0, 0.9], [10, 0.45]], [[6, 0.6]]], [[[0, 0.9], [6, 0.45]], [[3, 0.6], [12, 0.4]]], [[[0, 0.85], [6, 0.5]], [[3, 0.6], [10, 0.45]]], [[[0, 0.85], [3, 0.4], [6, 0.6], [11, 0.4]], [[2, 0.5], [6, 0.55], [10, 0.5], [14, 0.4]]]];
  // Bass je Doppeltakt: [Schritt, Akkordton, Länge]; Akkordton 0 Grundton, 1 Terz, 2 Quinte, 3 Septime, 4 Oktave
  const BASS = [[[[0, 0, 6]], [[6, 2, 2], [10, 0, 4]]], [[[0, 0, 3], [6, 0, 1.5], [10, 2, 3]], [[0, 0, 2.5], [3, 0, 1.5], [8, 4, 2], [12, 2, 1.5], [14, 1, 1.5]]], [[[0, 0, 2], [3, 0, 1], [6, 2, 1.6], [10, 4, 2], [13, 3, 0.9], [14, 2, 1.6]], [[0, 0, 2], [3, 4, 1.4], [6, 2, 1.5], [8, 1, 1.5], [10, 0, 2], [14, 2, 1.6]]]];
  // Melodie im E-Piano, je Teil und Takt: [Schritt, Ton]
  const MEL = [[[], [[6, 67], [8, 70], [11, 72]], [], [[4, 72], [7, 70], [10, 67]], [], [[6, 70], [10, 72], [13, 75]], [], [[4, 74], [8, 70]]], [[], [[8, 74], [11, 72]], [[0, 72]], [], [], [[6, 75], [9, 74], [12, 70]], [[2, 72]], []],
    [[], [], [], [], [], [], [], []], [[[6, 72], [10, 75]], [], [[4, 74], [8, 70]], [], [[6, 72], [9, 70], [12, 67]], [], [], [[6, 70], [10, 74]]]];
  // Breaks: K große Trommel, S kleine, g leise Zwischenschläge mit Stärke
  const LEICHT = [{ K: [0, 10], S: [4, 12], g: [] }, { K: [0, 10], S: [4, 12], g: [[7, 0.2]] }], ROLL = [{ K: [0, 10], S: [4, 12], g: [[7, 0.35], [9, 0.3], [15, 0.25]] }, { K: [0, 2, 10], S: [4, 12], g: [[7, 0.35], [9, 0.25], [14, 0.2]] }, { K: [0, 10, 11], S: [4, 12], g: [[1, 0.2], [7, 0.4], [9, 0.3], [15, 0.3]] }, { K: [0, 2, 10], S: [4, 14], g: [[7, 0.4], [9, 0.35], [11, 0.3], [12, 0.25]] }];
  // Congas und Rand: [Schritt, Art, Stärke], Art 0 Rand, 1 hohe, 2 tiefe Conga
  const HAND = [[[6, 1, 0.5], [7, 1, 0.3], [10, 2, 0.6]], [[3, 1, 0.45], [6, 2, 0.5], [13, 1, 0.35], [14, 1, 0.5]], [[6, 1, 0.5], [10, 2, 0.6], [11, 2, 0.3]], [[2, 1, 0.35], [3, 1, 0.5], [8, 2, 0.5], [11, 1, 0.4], [14, 2, 0.6]]], RAND = [[[4, 0, 0.7], [12, 0, 0.7]], [[4, 0, 0.7], [11, 0, 0.4], [12, 0, 0.7]]];

  // ---- Bausteine ----
  // Sägezahn mit geglättetem Sprung (kein Aliasing)
  const saw = (p, d) => { let v = 2*p - 1; if (p < d) { const t = p/d; v -= t + t - t*t - 1; } else if (p > 1 - d) { const t = (p - 1)/d; v -= t*t + t + t + 1; } return v; };
  // Zustandsfilter nach Zavalishin/Simper: bleibt bei schnellen Fahrten der Eckfrequenz stabil und klingt rund. k = 1/Güte
  class Filt { constructor() { this.a1 = 1; this.a2 = this.a3 = this.x = this.y = this.k = 0; }
    stelle(f, k, sr) { const g = Math.tan(Math.PI*Math.min(f, sr*0.42)/sr); this.k = k; this.a1 = 1/(1 + g*(g + k)); this.a2 = g*this.a1; this.a3 = g*this.a2; }
    lp(i) { const c = i - this.y, b = this.a1*this.x + this.a2*c, l = this.y + this.a2*this.x + this.a3*c; this.x = 2*b - this.x; this.y = 2*l - this.y; return l; }
    bp(i) { const c = i - this.y, b = this.a1*this.x + this.a2*c, l = this.y + this.a2*this.x + this.a3*c; this.x = 2*b - this.x; this.y = 2*l - this.y; return b*this.k; }
    hp(i) { const c = i - this.y, b = this.a1*this.x + this.a2*c, l = this.y + this.a2*this.x + this.a3*c; this.x = 2*b - this.x; this.y = 2*l - this.y; return i - this.k*b - l; } }
  // Hall: acht verkoppelte Verzögerungen mit Höhendämpfung, zwei davon schweben leicht. Davor zwei Allpässe, damit nichts klappert
  class Hall { constructor(sr, rt) { const f = sr/48000; this.L = [1423, 1777, 2137, 2503, 2917, 3301, 3769, 4211].map(n => { const m = Math.round(n*f); return { b: new Float32Array(m + 32), m: m + 32, i: 0, d: 0, g: Math.pow(10, -3*m/(sr*rt)) }; }); this.A = [337, 521].map(n => ({ b: new Float32Array(Math.round(n*f)), i: 0 })); this.v = new Float32Array(Math.round(sr*0.022)); this.vi = 0; this.p = 0; this.dp = 0.7/sr; this.o = new Float64Array(8); this.l = this.r = 0; }
    rechne(x) { const t = this.v[this.vi]; this.v[this.vi] = x; if (++this.vi >= this.v.length) this.vi = 0; x = t; for (const a of this.A) { const y = a.b[a.i], u = x + y*0.6; a.b[a.i] = u; x = y - u*0.6; if (++a.i >= a.b.length) a.i = 0; }
      this.p += this.dp; if (this.p > 1) this.p--; const w = this.p < 0.5 ? 4*this.p - 1 : 3 - 4*this.p, o = this.o; let s = 0;
      for (let j = 0; j < 8; j++) { const c = this.L[j], q = j === 2 ? 15 + 12*w : j === 5 ? 15 - 12*w : 0, qi = q | 0, fr = q - qi; let a = c.i + qi; if (a >= c.m) a -= c.m; let y = c.b[a]; if (q) { let b = a + 1; if (b >= c.m) b -= c.m; y += (c.b[b] - y)*fr; } c.d += 0.42*(y - c.d); o[j] = c.d*c.g; s += o[j]; }
      s *= 0.25; for (let j = 0; j < 8; j++) { const c = this.L[j]; c.b[c.i] = x*(j & 1 ? 0.35 : -0.35) + o[j] - s + 1e-20; if (++c.i >= c.m) c.i = 0; } this.l = o[0] - o[2] + o[4] - o[6]; this.r = o[1] - o[3] + o[5] - o[7]; } }

  // Fläche nach Art der geschichteten Streicher- und Chorklänge der frühen Neunziger. Zwei Bänke blenden ineinander, Töne gleiten nie.
  // Je Ton drei verstimmte Sägen mit eigener langsamer Drift, darunter ein Hauch Chor aus Sinustönen und Atem. Danach Filter, Ensemble-Chor mit drei wandernden Abgriffen, Hochpass für den Bass. Läuft mit halber Abtastrate, darüber ist ohnehin nichts
  class Flaeche {
    constructor(sr) { this.sr = sr/2; this.B = [0, 1].map(() => ({ a: 0, z: 0, n: Array.from({ length: 5 }, (_, i) => ({ d: 0, p: [Math.random(), Math.random(), Math.random()], q: Math.random(), w: Math.random(), pan: [0.5, 0.25, 0.75, 0.35, 0.65][i], g: [0.8, 0.9, 1, 0.85, 0.5][i] })) })); this.wahl = 0; this.name = '';
      this.F = Array.from({ length: 6 }, () => new Filt()); this.b = new Float32Array(2048); this.c = new Float32Array(2048); this.i = 0; this.p1 = 0; this.p2 = 0; this.auf = 0; this.zeit = 0; this.halb = 0; this.l = this.r = this.l0 = this.r0 = this.lz = this.rz = 0; this.t = [0, 0, 0]; }
    greife(name, T) { const alt = this.B[this.wahl]; if (name === this.name && alt.z) return; alt.z = 0; const B = this.B[this.wahl ^= 1]; B.z = 1; if (B.a < 0.02) for (const n of B.n) n.p = n.p.map(() => Math.random()); B.n.forEach((n, i) => { n.d = hz(T[i])/this.sr; }); this.name = name; }
    los() { this.B[0].z = this.B[1].z = 0; this.name = ''; }
    get an() { return this.B[0].z || this.B[1].z; }
    // einmal je 16 Werte: C Sekunden, S Spannung
    stelle(C, S) { const sr = this.sr, pi2 = 2*Math.PI; this.zeit += C; this.auf += ((this.an ? 1 : 0) - this.auf)*(1 - Math.exp(-C/(this.an ? 3.2 : 2.0))); const w = Math.sin(pi2*0.061*this.zeit), v = Math.sin(pi2*0.047*this.zeit + 1.3), f = 850 + 2300*this.auf + 1100*S;
      this.F[0].stelle(f*(1 + 0.28*w), 1.15, sr); this.F[1].stelle(f*(1 + 0.28*w), 1.4, sr); this.F[2].stelle(f*(1 + 0.28*v), 1.15, sr); this.F[3].stelle(f*(1 + 0.28*v), 1.4, sr); this.F[4].stelle(190, 1.3, sr); this.F[5].stelle(190, 1.3, sr);
      for (const B of this.B) for (const n of B.n) { n.w += 0.11*C*(1 + n.pan); n.x = 1 + 0.0016*Math.sin(pi2*n.w); n.y = 0.75 + 0.25*Math.sin(pi2*(n.w*1.7 + n.pan)); }
      this.p1 += 0.53*C; this.p2 += 5.7*C; for (let k = 0; k < 3; k++) this.t[k] = (0.0088 + 0.0030*Math.sin(pi2*(this.p1 + k/3)) + 0.00022*Math.sin(pi2*(this.p2 + k/3)))*sr; }
    rechne(w) { if (this.halb ^= 1) { this.l = (this.l0 + this.lz)/2; this.r = (this.r0 + this.rz)/2; return; }
      this.l0 = this.lz; this.r0 = this.rz; let x = 0, y = 0, ch = 0; const pi2 = 2*Math.PI, up = 1 - Math.exp(-1/(this.sr*0.75)), ab = 1 - Math.exp(-1/(this.sr*0.95));
      for (const B of this.B) { B.a += (B.z - B.a)*(B.z ? up : ab); if (B.a < 0.0008) continue; const A = B.a; for (const n of B.n) { const d = n.d*n.x, q = n.p, d0 = d*0.9958, d2 = d*1.0043; q[0] += d0; if (q[0] >= 1) q[0]--; q[1] += d; if (q[1] >= 1) q[1]--; q[2] += d2; if (q[2] >= 1) q[2]--; const a = saw(q[0], d0), b = saw(q[1], d)*0.7, c = saw(q[2], d2), g = n.g*A; x += (a*(1 - n.pan) + c*n.pan*0.5 + b*0.5)*g; y += (c*n.pan + a*(1 - n.pan)*0.5 + b*0.5)*g;
          n.q += d; if (n.q >= 1) n.q--; ch += (Math.sin(pi2*n.q) + 0.35*Math.sin(2*pi2*n.q))*g*n.y; } }
      const at = w*0.05*this.auf*(this.B[0].a + this.B[1].a); x = this.F[1].lp(this.F[0].lp(x + at)) + ch*0.30; y = this.F[3].lp(this.F[2].lp(y - at)) + ch*0.30;
      const i = this.i; this.b[i] = x; this.c[i] = y; this.i = (i + 1) & 2047; const tap = (b, z) => { const k = z | 0, u = b[(i - k) & 2047]; return u + (b[(i - k - 1) & 2047] - u)*(z - k); }, m = this.t, t1 = tap(this.b, m[0]), t2 = tap(this.c, m[1]), t3 = tap(this.c, m[2]), t4 = tap(this.b, m[1]);
      this.lz = this.F[4].hp(x*0.55 + t1*0.8 + t2*0.45); this.rz = this.F[5].hp(y*0.55 + t3*0.8 + t4*0.45); this.l = this.l0; this.r = this.r0; } }

  class Musik {
    constructor(sr) { this.sr = sr; this.p = { modus: 'menue', spannung: 0, leise: 0 }; this.T = sr*60/BPM/4; this.bis = 0; this.st = 0; this.takt = 0; this.stufe = 0; this.S = 0; this.modus = 'menue'; this.rz = 22222; this.bruch = 0; this.leis = 0; this.vol = 0;
      const F = n => Array.from({ length: n }, () => new Filt()), zz = n => Array.from({ length: n }, () => Math.random());
      this.kick = { a: 0, t: 9, p: 0, v: 1 }; this.snare = { a: 0, p: 0, q: 0, v: 1, t: 9, f: F(2) }; this.geist = { a: 0, v: 0, p: 0, f: F(1) }; this.hat = { a: 0, d: 0.03, v: 1, l: 0.8, r: 1, p: zz(6), f: F(2) }; this.ride = { a: 0, p: zz(4), f: F(1) }; this.crash = { a: 0, f: F(2) };
      this.bass = { p: 0, a: 0, z: 0, e: 0, f: 65, w: 65, halt: 0, F: F(1) }; this.ep = Array.from({ length: 12 }, () => ({ a: 0, t: 0, p: 0, q: 0, z: 0, f: 440, v: 0, k: 1, i: 0, n: 0, mel: false })); this.ei = 0; this.trem = 0; this.eF = F(2);
      this.hand = [0, 1, 2].map(() => ({ a: 0, t: 9, p: 0, art: 0, v: 0, l: 1, r: 1, f: new Filt() })); this.hi = 0; this.dF = F(2);
      this.dn = Math.round(this.T*3); this.dl = new Float32Array(this.dn); this.dr = new Float32Array(this.dn); this.di = 0; this.fl = this.fr = this.ul = this.ur = 0; this.hall = new Hall(sr, 1.7); this.weit = new Hall(sr, 5.0); this.fl2 = new Flaeche(sr); this.lf = 0; this.ctl = 0; this.druck = 1; this.hu = [0, 0];
      this.g = { pad: 0, bass: 0, ep: 0, mel: 0, hand: 0, dr: 0, hat: 0, ride: 0 }; this.zg = { ...this.g }; this.lp = [0, 0]; }
    setze(o) { const m = o.modus; if (m && m !== this.gew) this.gew = this.p.modus = m; if (o.spannung != null) this.p.spannung = k01(o.spannung); if (o.leise != null) this.p.leise = k01(o.leise); }   // Nach dem Zieleinlauf geht die Musik von selbst in die ruhige Fassung über
    treffer() { this.bruch = 1; }
    rausch() { this.rz ^= this.rz << 13; this.rz ^= this.rz >>> 17; this.rz ^= this.rz << 5; return this.rz/2147483648; }
    zufall() { return this.rausch()*0.5 + 0.5; }
    // Eine Taste im E-Piano; n: kleine Verzögerung in s, damit Akkorde nicht maschinell klingen
    taste(ton, v, n, mel) { const e = this.ep[this.ei = (this.ei + 1) % this.ep.length]; e.f = hz(ton); e.v = v; e.a = 1; e.t = -n; e.p = e.q = e.z = 0; e.mel = mel; e.k = Math.exp(-1/(this.sr*(mel ? 0.75 : 1.15)*Math.pow(2, (60 - ton)/30))); }
    akkord(T, v) { const kD = Math.exp(-1/(this.sr*0.09)); for (const e of this.ep) if (!e.mel) e.k = Math.min(e.k, kD); T.forEach((t, i) => this.taste(t, v*(0.85 + 0.15*this.zufall()), i*0.006 + 0.004*this.zufall(), false)); }   // Der neue Akkord dämpft den alten, nichts verschwimmt
    // Einmal je Sechzehntel: hier steht, was wann spielt
    schlag() {
      const s = this.st, P = this.p, K = this.kick, N = this.snare;
      if (P.modus !== this.modus) { const alt = this.modus; this.modus = P.modus; if (P.modus === 'fahrt') { if (alt !== 'pause') this.takt = 0; this.stufe = 0; this.st = 0; } if (P.modus === 'ziel') { this.st = 0; this.takt = 0; K.a = K.v = 1; K.t = 0; this.crash.a = 0.7; } if (P.modus !== 'fahrt') this.stufe = 0; return this.schlag(); }
      const m = this.modus, fa = m === 'fahrt', ta = this.takt, teil = (ta >> 3) & 3, bar = ta & 7, name = m === 'ziel' ? (ta < 2 ? 'F' : ta < 4 ? 'B' : 'E') : fa ? FORM[teil][bar] : MENUE[bar], A = AKK[name], mensch = x => x*(0.86 + 0.14*this.zufall());
      if (s === 0) { // auf der Eins: Stufe wählen; eine hinauf, hinunter erst mit Abstand
        const X = P.spannung, G = [0.16, 0.34, 0.52, 0.70]; let zi = 0; while (zi < 4 && X > G[zi] - (this.stufe > zi ? 0.09 : 0)) zi++;
        const alt = this.stufe; if (fa) { this.stufe = zi > alt ? alt + 1 : zi < alt && !(ta & 1) ? alt - 1 : alt; if (this.stufe > alt && this.stufe > 1 || bar === 0 && this.stufe > 1) this.crash.a = 0.35 + 0.08*this.stufe; }
        const f = this.stufe, Z = this.zg, ruhig = m === 'menue';
        // Flächen kommen und gehen: ruhig sechs von acht Takten, im Beat nur in einzelnen Teilen
        const da = m === 'still' ? false : m === 'ziel' ? ta < 8 : ruhig || f < 2 ? bar < 6 : f === 2 ? teil !== 2 && bar < 6 : f === 3 ? (teil & 1) === 1 && bar < 6 : teil === 0 ? bar > 3 : teil !== 2 && bar < 7; if (da) this.fl2.greife(name, A[4]); else this.fl2.los();
        Z.pad = m === 'still' ? 0 : fa ? [1, 0.9, 0.75, 0.7, 0.68][f] : 1;
        Z.ep = m === 'still' ? 0 : fa ? [1, 0.95, 0.85, 0.8, 0.8][f] : 1; Z.mel = fa ? [0, 0, 0.5, 1, 1][f] : 0; Z.bass = m === 'still' ? 0 : fa ? [0.8, 0.95, 1, 1, 1][f] : 0.75; Z.hand = fa ? [0.7, 0.6, 0.85, 0.8, 0.9][f] : ruhig ? 0.55 : 0; Z.dr = fa ? [0, 0.7, 0.9, 1, 1.1][f] : m === 'ziel' && ta < 5 ? 0.9 : 0; Z.hat = fa ? [0.35, 0.55, 0.75, 0.85, 1][f] : ruhig ? 0.3 : 0; Z.ride = fa ? [0, 0, 0, 0.5, 1][f] : 0; }
      const f = this.stufe, M = !fa || !f ? null : f === 1 ? LEICHT[ta & 1] : ROLL[(ta + (f === 4 ? teil : 0)) & 3], wirbel = fa && f >= 2 && bar === 7 && s >= 12;
      // Schlagzeug
      if (M) { if (M.K.includes(s)) { K.a = 1; K.t = 0; K.p = 0; K.v = s ? mensch(0.85) : 1; } const g = M.g.find(q => q[0] === s);
        if (M.S.includes(s) && !(wirbel && s === 12)) { N.a = 1; N.t = 0; N.v = mensch(1); } else if (wirbel || g) { this.geist.a = 1; this.geist.v = wirbel ? 0.35 + 0.13*(s - 12) : mensch(g[1]*(f === 4 ? 1.25 : 1)); } }
      if (fa || m === 'menue') { const H = this.hat; if (f < 2 ? s % 4 === 2 || f && s % 4 === 0 : f === 2 ? s % 2 === 0 || s === 7 : true) { const off = s % 4 === 2; H.a = 1; H.v = mensch(off ? 0.9 : s % 2 ? 0.32 : 0.55)*(0.8 + 0.3*this.zufall()); H.d = off && f > 1 ? 0.06 : 0.018 + 0.015*this.zufall(); const w = this.zufall()*0.3; H.l = 1 - w; H.r = 0.7 + w; } if (f > 2 && s % 4 === 0) this.ride.a = mensch(s % 8 ? 0.8 : 1); }
      if (m !== 'still' && m !== 'ziel') for (const [q, art, v] of (fa && f > 1 ? HAND[ta & 3] : RAND[ta & 1])) if (q === s) { const h = this.hand[this.hi = (this.hi + 1) % 3]; h.a = 1; h.t = 0; h.p = 0; h.art = art; h.v = mensch(v); h.l = art === 1 ? 0.6 : 1; h.r = art === 2 ? 0.6 : 1; }
      // Bass
      if (m !== 'still') { const Q = BASS[fa ? (f === 0 ? 0 : f < 3 ? 1 : 2) : 0][ta & 1], B = this.bass; if (m !== 'ziel' || ta < 8) for (const [q, i, l] of Q) if (q === s) { B.w = hz(A[0] + [0, A[1], 7, A[2], 12][i]); B.z = mensch(1); B.e = 1; B.halt = l; if (B.a < 0.05) { B.f = B.w; B.p = 0; } } }
      // E-Piano: Akkorde und Melodie
      if (m === 'ziel') { if (s === 0 && (ta === 0 || ta === 2 || ta === 4)) this.akkord(A[3], 1); if (ta === 4) for (const [q, n] of [[4, 70], [7, 74], [10, 77]]) if (q === s) this.taste(n, 0.6, 0, true); if (ta === 4 && !s) { K.a = K.v = 1; K.t = K.p = 0; this.crash.a = 0.6; } if (ta < 4 && s % 8 === 4) { N.a = 1; N.t = 0; N.v = 0.8; } if (ta < 4 && (s === 10 || s === 0)) { K.a = 1; K.v = 0.85; K.t = K.p = 0; } this.zg.mel = 1; if (ta >= 9 && s === 0) this.modus = this.p.modus = 'menue'; }
      else if (m !== 'still') { for (const [q, v] of TASTEN[fa ? f : 0][ta & 1]) if (q === s) this.akkord(A[3], mensch(v)); if (fa && f > 1) for (const [q, n] of MEL[teil][bar]) if (q === s) this.taste(n, mensch(0.62), 0, true); }
      this.schwung = s & 1 ? 1 - SWING : 1 + SWING; if (++this.st > 15) { this.st = 0; this.takt++; } }
    // Klangerzeugung. Eckfrequenzen und langsame Hüllkurven alle 16 Werte, Schwingungen je Wert
    rechne(L, R, n) {
      const sr = this.sr, dt = 1/sr, P = this.p, G = this.g, Z = this.zg, pi2 = 2*Math.PI, C = 16*dt, zv = P.modus === 'still' ? 0 : 1, jeT = 1/this.T;
      this.bruch = Math.max(0, this.bruch - n*dt/1.6); const br = this.bruch > 0.45 ? 1 : this.bruch/0.45, dd = 1 - br;
      this.S += (P.spannung - this.S)*(1 - Math.exp(-n*dt/0.4)); const S = this.modus === 'fahrt' ? this.S : this.modus === 'ziel' ? 0.5 : 0.1;
      const kl = 1 - Math.exp(-dt/0.12), kSn = Math.exp(-dt/0.085), kGe = Math.exp(-dt/0.03), kC = Math.exp(-dt/0.9), kRi = Math.exp(-dt/0.16), glide = 1 - Math.exp(-dt/0.022), an = 1 - Math.exp(-dt/0.005), ab = 1 - Math.exp(-dt/0.035), kH = Math.exp(-dt/Math.max(this.hat.d, 0.012)), lz = 1 - Math.exp(-pi2*(br > 0 ? 18000*Math.pow(0.018, br) : 18000)/sr), hoch = 1 - Math.exp(-pi2*28/sr), kI = Math.exp(-dt/0.32), kTi = Math.exp(-dt/0.045);
      const K = this.kick, N = this.snare, E = this.geist, H = this.hat, I = this.ride, Y = this.crash, B = this.bass, X = this.hall, HF = [205.3, 304.4, 369.6, 522.7, 540, 800], IF = [1047, 1481, 2213, 3109];
      for (let i = 0; i < n; i++) {
        if (this.bis <= 0) { this.schlag(); this.bis += this.T*this.schwung; } this.bis--;
        if (this.ctl-- <= 0) { this.ctl = 15; const kg = 1 - Math.exp(-C/0.12); for (const k in G) G[k] += (Z[k] - G[k])*kg;
          this.lf += 4.3*C; if (this.lf > 1) this.lf--; this.fl2.stelle(C, S); this.trem = 0.22*Math.sin(pi2*this.lf); B.e *= Math.exp(-C/0.28); B.F[0].stelle(420 + (700 + 500*S)*B.e, 0.9, sr); this.eF[0].stelle(2100 + 1900*S, 1.2, sr); this.eF[1].stelle(2100 + 1900*S, 1.2, sr); this.dF[0].stelle(9500 + 5000*S, 1.3, sr); this.dF[1].stelle(9500 + 5000*S, 1.3, sr);
          N.f[0].stelle(1750, 0.7, sr); N.f[1].stelle(4300, 1.2, sr); E.f[0].stelle(2100, 0.9, sr); H.f[0].stelle(7800, 1.1, sr); H.f[1].stelle(9800, 1.0, sr); I.f[0].stelle(5600, 1.1, sr); Y.f[0].stelle(3600, 1.2, sr); Y.f[1].stelle(7800, 1.0, sr); for (const h of this.hand) h.f.stelle(h.art ? 900 : 1900, 0.4, sr); }
        const w = this.rausch(); let l = 0, r = 0, sl = 0, sq = 0;   // sl, sq: Anteil für Hall und Echo
        // Große Trommel: rund, mit hörbarem Fell um 200 Hz
        let k = 0; K.t += dt; if (K.a > 0.0008) { const t = K.t; K.p += (54 + 90*Math.exp(-t*42) + 260*Math.exp(-t*160))*dt; const h = t < 0.03 ? 1 : Math.exp(-(t - 0.03)*19); K.a = h; const x = Math.sin(pi2*K.p)*h; k = (x + 0.18*x*x)*0.50 + Math.sin(pi2*196*t)*0.20*Math.exp(-t*42) + w*0.05*Math.exp(-t*260); k *= K.v; }
        const du = K.t < 0.3 ? Math.min(1, K.t*300)*Math.exp(-K.t/0.07)*Math.min(1, G.dr)*0.55 : 0; N.t += dt;
        // Kleine Trommel wie aus einem alten Break: trockenes Fell, Teppich, etwas Raum
        let sn = 0; if (N.a > 0.0008) { const t = N.t; N.p += (196 + 90*Math.exp(-t*90))*dt; N.q += 349*dt; N.a *= kSn; sn = (Math.sin(pi2*N.p)*0.60*Math.exp(-t*24) + Math.sin(pi2*N.q)*0.20*Math.exp(-t*36) + N.f[0].bp(w)*1.15*Math.exp(-t*26) + N.f[1].hp(w)*0.34*N.a)*N.v*0.62; }
        if (E.a > 0.0008) { E.p += 208*dt; E.a *= kGe; sn += (E.f[0].bp(w)*1.0 + Math.sin(pi2*E.p)*0.30)*E.a*E.v*0.75; }
        let h = 0; if (H.a > 0.0008) { let m = 0; const q = H.p; for (let j = 0; j < 6; j++) { q[j] += HF[j]*1.62*dt; if (q[j] >= 1) q[j]--; m += q[j] < 0.5 ? 1 : -1; } h = H.f[1].hp(H.f[0].hp(m*0.055 + w*0.45))*H.a*H.v*1.15; H.a *= kH; }
        let ri = 0; if (I.a > 0.0008) { let m = 0; for (let j = 0; j < 4; j++) { I.p[j] += IF[j]*dt; if (I.p[j] >= 1) I.p[j]--; m += I.p[j] < 0.5 ? 1 : -1; } ri = I.f[0].hp(m*0.14 + w*0.2)*I.a*0.42*G.ride; I.a *= kRi; }
        let cr = 0; if (Y.a > 0.0008) { cr = (Y.f[1].hp(w)*0.6 + Y.f[0].bp(w)*0.3)*Y.a*0.26; Y.a *= kC; }
        const dr = G.dr*dd, hh = h*G.hat*dd; let xl = (k + sn)*dr + hh*H.l + (ri*0.75 + cr)*dd, xr = (k + sn)*dr + hh*H.r + (ri + cr*0.8)*dd; sl += sn*0.26*dr + cr*0.2;
        // Congas und Rand
        for (const q of this.hand) if (q.a > 0.001) { const t = q.t += dt, a = q.art, fr = a === 1 ? 311 : a === 2 ? 196 : 1175; q.p += fr*(1 + 0.25*Math.exp(-t*60))*dt; q.a = Math.exp(-t*(a === 1 ? 26 : a === 2 ? 17 : 85)); const x = (Math.sin(pi2*q.p)*(a ? 0.8 : 0.5) + q.f.bp(w)*0.8*Math.exp(-t*140))*q.a*q.v*0.62*G.hand*dd; xl += x*q.l; xr += x*q.r; sl += x*0.30; if (!a) sq += x*0.30; }
        l = this.dF[0].lp(xl); r = this.dF[1].lp(xr);
        // Bass: runder Sinus mit weichen Obertönen (Oktave, Duodezime). Die trägt auch ein Handylautsprecher
        B.halt -= jeT; if (B.halt < 0) B.z = 0; B.a += (B.z - B.a)*(B.z > B.a ? an : ab); if (B.a > 0.0005) { B.f += (B.w - B.f)*glide; B.p += B.f*dt; if (B.p >= 1) B.p--; const a = pi2*B.p, x = 0.68*Math.sin(a) + B.F[0].lp(0.70*Math.sin(2*a + 0.3) + 0.46*Math.sin(3*a) + 0.24*Math.sin(4*a) + 0.12*Math.sin(5*a)), o = x*(0.62 + 0.38*B.e)*B.a*0.25*G.bass*(1 - du); l += o; r += o; }
        // E-Piano: weicher Stab aus einfacher Frequenzmodulation, kurzer heller Anschlag, langsames Wandern im Stereobild
        let el0 = 0, me = 0; for (const e of this.ep) if (e.a > 0.0008) { if (e.t < 0) { e.t += dt; if (e.t >= 0) { e.i = 1; e.n = 1; } continue; } if (e.t === 0 && !e.p) { e.i = 1; e.n = 1; } e.t += dt; const d = e.f*dt; e.p += d; if (e.p >= 1) e.p--; e.q += d*1.0006; if (e.q >= 1) e.q--; e.z += d*7.01; if (e.z >= 1) e.z--; e.a *= e.k; e.i *= kI; e.n *= kTi; const o = Math.sin(pi2*e.p + (0.25 + (0.55 + 0.7*e.v)*e.i)*Math.sin(pi2*e.q) + 0.10*e.n*e.v*Math.sin(pi2*e.z))*e.a*e.v*Math.min(1, e.t*600); if (e.mel) me += o; else el0 += o; }
        { const c = el0*0.185*G.ep, q = me*0.26*G.mel, x = (c + q)*(1 - 0.25*du)*dd, a = this.eF[0].lp(x*(1 + this.trem)), b = this.eF[1].lp(x*(1 - this.trem)); l += a; r += b; sl += (a + b)*0.42; sq += c*0.22 + q*0.65; }
        // Fläche: überwiegend über den langen Hall, darum weich und weit hinten
        this.fl2.rechne(w); const ga = 0.118*G.pad*(1 - 0.30*du)*dd, pa = this.fl2.l*ga, pb = this.fl2.r*ga; l += pa; r += pb; this.weit.rechne((pa + pb)*0.55 + sl*0.10); l += this.weit.l*0.62; r += this.weit.r*0.62;
        // Echo über Kreuz, mit jeder Runde dunkler und schlanker, dann Hall
        const el = this.dl[this.di], er = this.dr[this.di]; this.fl += 0.24*(el - this.fl); this.fr += 0.24*(er - this.fr); this.ul += 0.03*(this.fl - this.ul); this.ur += 0.03*(this.fr - this.ur); const e1 = this.fl - this.ul, e2 = this.fr - this.ur; this.dl[this.di] = sq + e2*0.45; this.dr[this.di] = e1*0.45 + sq*0.15; if (++this.di >= this.dn) this.di = 0; l += e1*0.55; r += e2*0.55; X.rechne((sl + (e1 + e2)*0.25)*0.5); l += X.l*0.50; r += X.r*0.50;
        // Ausgang: Tiefstes weg, sanfter Summenkompressor, kaum Sättigung
        this.vol += (zv - this.vol)*kl*0.35; this.leis += (P.leise - this.leis)*kl; const q = this.lp, u = this.hu; u[0] += hoch*(l - u[0]); u[1] += hoch*(r - u[1]); l -= u[0]; r -= u[1]; const sp = Math.max(Math.abs(l), Math.abs(r)), zi = sp > 0.40 ? Math.pow(0.40/sp, 0.4) : 1; this.druck += (zi - this.druck)*(zi < this.druck ? 0.002 : 0.00012); q[0] += lz*(l - q[0]); q[1] += lz*(r - q[1]); const v = this.vol*(1 - 0.5*this.leis)*(1 - 0.35*br)*this.druck*1.45; L[i] = Math.tanh(q[0]*v)*0.97; R[i] = Math.tanh(q[1]*v)*0.97; } }
  }
  return { Spannung, Musik, BPM };
};
