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
     spannung 0..1 wählt die Schichten: Flächen und Glocken, Tiefbass, Schlagzeug, Arpeggio, tiefe Bläser. Ab der vierten Schicht wechselt die Harmonie ins Dunkle. Neue Schichten setzen immer auf der Eins ein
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

  // ---- Komposition: a-Moll, 126 Schläge je Minute ----
  const BPM = 126;
  const AKK = { a: [33, 57, 60, 64, 67], F: [29, 57, 60, 65, 67], C: [36, 55, 60, 64, 67], G: [31, 55, 59, 62, 67], e: [28, 55, 59, 64, 66], d: [26, 57, 60, 62, 65], E: [28, 56, 59, 64, 68], A: [33, 57, 61, 64, 71] };
  const FORM = [['a', 'F', 'C', 'G', 'a', 'F', 'C', 'G'], ['a', 'F', 'C', 'G', 'a', 'F', 'C', 'e'], ['F', 'G', 'a', 'a', 'F', 'G', 'e', 'e'], ['d', 'F', 'a', 'a', 'd', 'F', 'E', 'E']], MENUE = ['a', 'a', 'F', 'F', 'C', 'C', 'e', 'e'];
  // Bei hoher Spannung: dunklere Folge ohne die hellen Durakkorde, dazu statt einer Melodie lange, tiefe Bläsertöne mit Halbtonschritten. [Schritt, Ton, Länge] je Takt
  const DUNKEL = [['a', 'a', 'F', 'F', 'a', 'a', 'd', 'E'], ['a', 'a', 'F', 'F', 'd', 'F', 'E', 'E'], ['F', 'F', 'a', 'a', 'F', 'F', 'd', 'E'], ['d', 'd', 'a', 'a', 'F', 'F', 'E', 'E']];
  const HORN = [
    [[[0, 57, 14]], [[8, 60, 3], [12, 59, 4]], [[0, 60, 14]], [[8, 57, 8]], [[0, 64, 14]], [[8, 65, 3], [12, 64, 4]], [[0, 62, 10], [12, 60, 4]], [[0, 59, 7], [8, 56, 8]]],
    [[[0, 57, 14]], [[0, 52, 14]], [[0, 53, 14]], [[8, 57, 8]], [[0, 62, 14]], [[0, 60, 7], [8, 57, 8]], [[0, 59, 14]], [[0, 56, 14]]],
    [[], [], [], [[8, 57, 8]], [], [[8, 60, 8]], [[0, 62, 14]], [[0, 64, 14]]],
    [[[0, 62, 14]], [[8, 65, 8]], [[0, 64, 14]], [[8, 60, 8]], [[0, 65, 14]], [[8, 69, 8]], [[0, 68, 14]], [[0, 64, 14]]]];
  // Treibende Figur der oberen Schichten: tief und gedämpft. Halbtöne über dem Grundton, 99 = Pause
  const TRIEB = [[0, 0, 12, 0, 0, 7, 0, 12, 0, 0, 12, 0, 10, 0, 7, 0], [0, 99, 0, 12, 99, 0, 7, 0, 0, 99, 0, 12, 99, 0, 10, 7]];
  const ARP = [[0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 3, 1, 2], [3, 1, 0, 1, 3, 1, 2, 1, 3, 1, 0, 1, 2, 3, 2, 1], [0, 2, 1, 3, 0, 2, 1, 3, 1, 2, 3, 2, 1, 3, 2, 1], [0, 0, 2, 1, 3, 3, 2, 1, 0, 0, 2, 1, 3, 2, 3, 2]];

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

  class Musik {
    constructor(sr) { this.sr = sr; this.p = { modus: 'menue', spannung: 0, leise: 0 }; this.T = sr*60/BPM/4; this.bis = 0; this.st = 0; this.takt = 0; this.stufe = 0; this.S = 0; this.modus = 'menue'; this.rz = 22222; this.bruch = 0; this.duck = 0; this.leis = 0; this.vol = 0; this.zielT = 0;
      const F = n => Array.from({ length: n }, () => new Filt()), zz = n => Array.from({ length: n }, () => Math.random());
      this.kick = { a: 0, t: 9, p: 0, v: 1 }; this.snare = { a: 0, p: 0, q: 0, v: 1, t: 9, f: F(2) }; this.hat = { a: 0, d: 0.03, v: 1, p: zz(6), f: F(2) }; this.crash = { a: 0, f: F(2) };
      this.bass = { p: 0, q: 0, s: 0, a: 0, z: 0, e: 0, f: 55, halt: 0, F: F(2) };
      this.pad = [57, 60, 64, 67].map(n => ({ f: hz(n), z: hz(n), p: zz(4) })); this.pF = F(4); this.cb = new Float32Array(4096); this.cr = new Float32Array(4096); this.ci = 0; this.cp = 0;
      this.arp = [0, 1, 2].map(() => ({ p: 0, q: 0.4, s: 0, e: 0, a: 0, f: 440, v: 1, l: 0.7, r: 0.7, F: F(2) })); this.ai = 0;
      this.gl = [0, 1, 2, 3, 4, 5].map(() => ({ an: 0, a: 0, p: 0, q: 0, w: 0, m: 0, f: 440, pan: 0.5 })); this.gi = 0;
      this.lead = { p: zz(5), s: 0, a: 0, e: 0, f: 440, z: 440, halt: 0, v: 0, t: 0, g: 0, F: F(4) }; this.riser = 0; this.rl = 0; this.rF = new Filt();
      this.dn = Math.round(this.T*3); this.dl = new Float32Array(this.dn); this.dr = new Float32Array(this.dn); this.di = 0; this.fl = this.fr = this.ul = this.ur = 0; this.hall = new Hall(sr, 2.6); this.lf = [0, 0.37]; this.ctl = 0; this.druck = 1; this.hu = [0, 0, 0, 0];
      this.g = { pad: 0, bass: 0, arp: 0, lead: 0, dr: 0, hat: 0 }; this.zg = { ...this.g }; this.lp = [0, 0]; this.dc = [0, 0, 0, 0]; }
    setze(o) { const m = o.modus; if (m && m !== this.gew) this.gew = this.p.modus = m; if (o.spannung != null) this.p.spannung = k01(o.spannung); if (o.leise != null) this.p.leise = k01(o.leise); }   // Nach dem Zieleinlauf geht die Musik von selbst in die ruhige Fassung über
    treffer() { this.bruch = 1; }
    rausch() { this.rz ^= this.rz << 13; this.rz ^= this.rz >>> 17; this.rz ^= this.rz << 5; return this.rz/2147483648; }
    zufall() { return this.rausch()*0.5 + 0.5; }
    glocke(n, a) { const v = this.gl[this.gi = (this.gi + 1) % this.gl.length]; v.an = a; v.a = 0; v.f = hz(n); v.m = 1; v.pan = 0.2 + 0.6*this.zufall(); }
    // Einmal je Sechzehntel: hier steht, was wann spielt
    schlag() {
      const s = this.st, P = this.p;
      if (P.modus !== this.modus) { const alt = this.modus; this.modus = P.modus; if (P.modus === 'fahrt') { if (alt !== 'pause') this.takt = 0; this.stufe = 0; this.st = 0; this.neu = true; } if (P.modus === 'ziel') { this.st = 0; this.takt = 0; this.kick.a = this.kick.v = 1; this.kick.t = 0; this.crash.a = 1; } if (P.modus !== 'fahrt') this.stufe = 0; return this.schlag(); }
      const m = this.modus, ta = this.takt, teil = (ta >> 3) & 3, bar = ta & 7; let name = m === 'ziel' ? (ta < 1 ? 'F' : ta < 2 ? 'G' : 'A') : m === 'fahrt' ? (this.stufe > 2 ? DUNKEL : FORM)[teil][bar] : MENUE[bar], A = AKK[name];
      if (s === 0) { // auf der Eins: Harmonie, dann Schichten; eine Stufe hinauf, hinunter erst mit Abstand
        const X = P.spannung, G = [0.16, 0.34, 0.52, 0.70]; let zi = 0; while (zi < 4 && X > G[zi] - (this.stufe > zi ? 0.09 : 0)) zi++;
        const alt = this.stufe; if (m === 'fahrt') { this.stufe = zi > alt ? alt + 1 : zi < alt && !(ta & 1) ? alt - 1 : alt; if (this.stufe > alt && this.stufe >= 2) this.crash.a = 0.5 + 0.12*this.stufe; } else this.stufe = 0;
        if (m === 'fahrt') A = AKK[name = (this.stufe > 2 ? DUNKEL : FORM)[teil][bar]];
        this.riser = m === 'fahrt' && (zi > this.stufe || bar === 7 && this.stufe >= 2) ? 1 : 0; this.rl = 0;
        this.pad.forEach((v, i) => { v.z = hz(A[i + 1]); }); const f = this.stufe, Z = this.zg;
        Z.pad = m === 'still' ? 0 : m === 'ziel' ? (ta < 4 ? 0.9 : 0.55) : m === 'menue' ? 1.3 : [1.35, 1.0, 0.7, 0.58, 0.55][f]; Z.bass = m === 'fahrt' ? [0.55, 0.8, 0.9, 1, 1][f] : m === 'ziel' && ta < 4 ? 0.8 : m === 'menue' ? 0.5 : 0; Z.dr = m === 'fahrt' ? [0, 0.55, 0.9, 1, 1.08][f] : 0; Z.hat = m === 'fahrt' ? [0, 0.35, 0.6, 0.85, 1][f] : 0; Z.arp = m === 'fahrt' ? [0, 0.45, 0.7, 0.8, 0.8][f] : m === 'menue' ? 0.3 : 0; Z.lead = m === 'fahrt' && f > 2 ? (f > 3 ? 1 : 0.55) : 0; }
      const f = this.stufe, B = this.bass, mensch = x => x*(0.86 + 0.14*this.zufall()), bs = (o, a, h) => { B.f = hz(A[0] + (A[0] < 31 ? 12 : 0) + o); B.z = a*(0.93 + 0.07*this.zufall()); B.e = mensch(1); B.halt = h; };
      // Schlagzeug: halbes Tempo, dann durchgehend, zuletzt mit Zwischenschlägen
      if (m === 'fahrt') { const K = f === 1 ? s === 0 || s === 10 : f >= 2 && s % 4 === 0 || f === 4 && s === 14 && (ta & 1), fuell = bar === 7 && s >= 12 && f >= 2; if (K) { this.kick.a = 1; this.kick.t = 0; this.kick.p = 0; this.kick.v = s ? mensch(0.98) : 1; } if (f === 1 && s === 8 || f >= 2 && s % 8 === 4 || fuell && f >= 3) { this.snare.a = 1; this.snare.t = 0; this.snare.v = fuell ? 0.5 + 0.13*(s - 12) : mensch(1); } else if (f >= 3 && (s === 7 || s === 15) && (ta & 1)) { this.snare.a = 1; this.snare.t = 0; this.snare.v = mensch(0.24); }
        if (f === 1 ? s % 4 === 2 : f === 2 ? s % 2 === 0 : f > 2) { const off = s % 4 === 2; this.hat.a = 1; this.hat.v = mensch(off ? 1 : s % 2 ? 0.32 : 0.52)*(0.9 + 0.2*this.zufall()); this.hat.d = off && f >= 2 ? 0.13 : 0.03 + 0.02*this.zufall(); } }
      // Bass: Liegeton, Achtel, Galopp
      if (m === 'ziel') { if (ta < 3 && s === 0) bs(0, 1, ta === 2 ? 40 : 14); } else if (m !== 'still') { if (f === 0) { if (s === 0) bs(0, 0.8, 14); } else if (f === 1) { if (s === 0 || s === 6 || s === 10) bs(0, 0.9, 3); } else if (f === 2) { if (s % 2 === 0) bs(s % 4 === 2 ? 12 : 0, s % 4 ? 0.8 : 0.95, 1.4); } else if (s % 4 !== 1) bs(s % 4 === 3 ? 12 : bar === 7 && s >= 8 ? 7 : 0, s % 4 === 0 ? 0.8 : 1, 0.8); }
      // Arpeggio
      if (m === 'fahrt' && f > 0 && (f > 1 || s % 2 === 0) || m === 'menue' && s % 4 === 0) { const i = ARP[(teil + (ta >> 2)) & 3][s], dunkel = m === 'fahrt' && f > 2, tr = dunkel ? TRIEB[(ta >> 1) & 1][s] : 0; if (tr < 99) { const a = this.arp[this.ai = (this.ai + 1) % 3], w = 0.5 + (s % 2 ? 0.28 : -0.28)*(s % 8 < 4 ? 1 : 0.5); a.f = hz(dunkel ? A[0] + (A[0] < 31 ? 24 : 12) + tr : A[1 + i] + 12); a.tief = dunkel ? 1 : 0; a.e = 1; a.a = 0; a.v = mensch(s % 4 === 0 ? 1 : 0.72); a.l = Math.cos(w*Math.PI/2); a.r = Math.sin(w*Math.PI/2); } }
      // Glocken: verstreut, in der Ruhe öfter
      if (m === 'ziel' ? ta >= 2 && ta < 7 && s % 4 === 0 : s % 2 === 0 && this.zufall() < (m === 'menue' ? 0.17 : [0.2, 0.11, 0.05, 0, 0][f])) { const i = 1 + Math.floor(this.zufall()*4); this.glocke(A[i] + 24 - (this.zufall() < 0.4 ? 12 : 0), 0.35 + 0.4*this.zufall()); }
      // Bläser
      if (m === 'fahrt' && f > 2) for (const [q, n, l] of HORN[teil][bar]) if (q === s) { const v = this.lead; v.z = hz(n); if (v.a < 0.05) v.f = v.z; v.halt = l*0.92; v.a = Math.max(v.a, 0.02); v.e *= 0.35; v.t = 0; }
      if (m === 'ziel') { const Z = [[[0, 60]], [[0, 62], [8, 67]], [[0, 69]]][ta]; if (Z) for (const [q, n] of Z) if (q === s) { const v = this.lead; v.z = hz(n); v.halt = ta === 2 ? 22 : 7.5; v.a = Math.max(v.a, 0.02); v.e *= 0.35; v.t = 0; this.zg.lead = 0.9; } if (ta === 2 && s === 0) { this.crash.a = 1; this.kick.a = 1; this.kick.t = 0; } if (ta >= 5) this.zg.lead = 0; if (ta >= 14 && s === 0) this.modus = this.p.modus = 'menue'; }
      if (++this.st > 15) { this.st = 0; this.takt++; } }
    // Klangerzeugung. Eckfrequenzen und langsame Hüllkurven alle 16 Werte, Schwingungen je Wert
    rechne(L, R, n) {
      const sr = this.sr, dt = 1/sr, P = this.p, G = this.g, Z = this.zg, pi2 = 2*Math.PI, C = 16*dt, zv = P.modus === 'still' ? 0 : 1;
      this.bruch = Math.max(0, this.bruch - n*dt/1.6); const br = this.bruch > 0.45 ? 1 : this.bruch/0.45, dd = 1 - br;
      this.S += (P.spannung - this.S)*(1 - Math.exp(-n*dt/0.4)); const S = this.modus === 'fahrt' ? this.S : this.modus === 'ziel' ? 0.75 : 0.12;
      const kl = 1 - Math.exp(-dt/0.12), kSn = Math.exp(-dt/0.10), kSt = Math.exp(-dt/0.055), kC = Math.exp(-dt/0.8), kG = Math.exp(-dt/1.1), kGm = Math.exp(-dt/0.28), glide = 1 - Math.exp(-dt/0.024), la = 1 - Math.exp(-dt/0.018), lr = 1 - Math.exp(-dt/0.11), at = 1 - Math.exp(-dt/0.0012), ab = 1 - Math.exp(-dt/0.02), kH = Math.exp(-dt/Math.max(this.hat.d, 0.02)), lz = 1 - Math.exp(-pi2*(br > 0 ? 18000*Math.pow(0.018, br) : 18000)/sr), hoch = 1 - Math.exp(-pi2*26/sr);
      const K = this.kick, N = this.snare, H = this.hat, Y = this.crash, B = this.bass, E = this.lead, X = this.hall, lf = this.lf, HF = [205.3, 304.4, 369.6, 522.7, 540, 800], fK = 47;
      for (let i = 0; i < n; i++) {
        if (this.bis <= 0) { this.schlag(); this.bis += this.T; } this.bis--;
        if (this.ctl-- <= 0) { this.ctl = 15; const kg = 1 - Math.exp(-C/0.25); for (const k in G) G[k] += (Z[k] - G[k])*kg;
          lf[0] += 0.083*C; lf[1] += 0.127*C; if (lf[0] > 1) lf[0]--; if (lf[1] > 1) lf[1]--; const m1 = Math.sin(pi2*lf[0]), m2 = Math.sin(pi2*lf[1]);
          // Flächen: zwei Pole je Seite doppelt, Eckfrequenz wandert langsam und gegenläufig
          const fp = 1150 + 2900*S; this.pF[0].stelle(fp*(1 + 0.32*m1), 1.25, sr); this.pF[1].stelle(fp*(1 + 0.32*m1), 0.95, sr); this.pF[2].stelle(fp*(1 - 0.32*m2), 1.25, sr); this.pF[3].stelle(fp*(1 - 0.32*m2), 0.95, sr);
          B.e *= Math.exp(-C/0.115); const fb = 130 + 240*S + (1300 + 3400*S)*B.e*B.e; B.F[0].stelle(fb, 0.75, sr); B.F[1].stelle(fb*1.1, 1.3, sr);
          for (const a of this.arp) if (a.e > 0.001) { a.e *= Math.exp(-C/(0.10 + 0.05*S)); const f = a.tief ? 150 + (500 + 3000*S)*a.v*a.e*a.e + a.f : 380 + (2600 + 4600*S)*a.v*a.e*a.e + a.f*1.2; a.F[0].stelle(f, a.tief ? 0.8 : 0.55, sr); a.F[1].stelle(f, 1.35, sr); }
          E.e += ((E.halt > 0 ? 1 : 0.25) - E.e)*(1 - Math.exp(-C/0.32)); const fe = 210 + E.f*0.9 + (300 + 1500*S)*E.e*E.e; for (const q of E.F) q.stelle(fe, 1.15, sr);
          N.f[0].stelle(1900, 0.9, sr); N.f[1].stelle(5200, 1.2, sr); H.f[0].stelle(7600, 1.0, sr); H.f[1].stelle(10500, 0.8, sr); Y.f[0].stelle(3600, 1.2, sr); Y.f[1].stelle(8800, 0.9, sr); this.rF.stelle(500 + 7000*this.rl*this.rl, 0.35, sr); }
        const w = this.rausch(); let l = 0, r = 0, sl = 0, sq = 0;   // sl, sq: Anteil für Hall und Echo
        // Bassdrum: fallender Ton, kurzer Anschlag, Sättigung. Alles andere weicht ihr aus
        let k = 0; K.t += dt; if (K.a > 0.0008) { const t = K.t; K.p += (fK + 95*Math.exp(-t*24) + 420*Math.exp(-t*150))*dt; const h = t < 0.05 ? 1 : Math.exp(-(t - 0.05)*11); K.a = h; k = Math.sin(pi2*K.p)*h; k = Math.tanh((k + 0.12*k*k)*2.1)*0.42 + (t < 0.012 ? w*0.10*(1 - t/0.012) : 0); k *= K.v; }
        const du = K.t < 0.4 ? Math.min(1, K.t*260)*Math.exp(-K.t/0.105)*Math.min(1, G.dr*1.1) : 0, D = 1 - 0.80*du;
        // Kleine Trommel: zwei Felltöne, Teppich, drei schnelle Klatscher dahinter
        let sn = 0; if (N.a > 0.0008) { N.t += dt; const t = N.t; N.p += (186 + 90*Math.exp(-t*70))*dt; N.q += 331*dt; N.a *= kSn; const kt = Math.exp(-t/0.055), cl = t < 0.034 ? Math.exp(-(t % 0.0113)*230) : Math.exp(-(t - 0.034)*13); sn = (Math.sin(pi2*N.p)*0.42 + Math.sin(pi2*N.q)*0.16)*kt + N.f[0].bp(w)*1.35*cl + N.f[1].hp(w)*0.42*N.a; sn = Math.tanh(sn*1.5*N.v)*0.55; }
        // Becken: sechs krumme Rechtecke statt Rauschen, klingt nach Blech
        let h = 0; if (H.a > 0.0008) { let m = 0; const q = H.p; for (let j = 0; j < 6; j++) { q[j] += HF[j]*1.62*dt; if (q[j] >= 1) q[j]--; m += q[j] < 0.5 ? 1 : -1; } h = H.f[1].hp(H.f[0].hp(m*0.16 + w*0.35))*H.a*H.v*0.95; H.a *= kH; }
        let cr = 0; if (Y.a > 0.0008) { cr = (Y.f[1].hp(w)*0.7 + Y.f[0].bp(w)*0.35)*Y.a*0.42; Y.a *= kC; }
        if (this.riser) { this.rl = Math.min(1, this.rl + 1/(this.T*16)); const q = this.rF.bp(w)*this.rl*this.rl*0.30; cr += q; sl += q*0.5; } else if (this.rl) this.rl = 0;
        const dr = G.dr*dd, hh = h*G.hat*dd; l += (k + sn*0.82)*dr + hh*0.8 + cr; r += (k + sn*0.82)*dr + hh*1.05 + cr*0.8; sl += sn*0.34*dr + hh*0.10 + cr*0.35;
        // Bass: zwei leicht verstimmte Sägen durch den Filter, Sinus darunter bleibt gerade
        B.halt -= 1/this.T; if (B.halt < 0) B.z = 0; B.a += (B.z - B.a)*(B.z > B.a ? at : ab); if (B.a > 0.0005) { B.p += B.f*1.0025*dt; if (B.p >= 1) B.p--; B.q += B.f*0.9975*dt; if (B.q >= 1) B.q--; B.s += B.f*dt; if (B.s >= 1) B.s--; const x = Math.tanh((saw(B.p, B.f*dt) + saw(B.q, B.f*dt))*0.62), y = B.F[1].lp(B.F[0].lp(x)), o = (Math.tanh(y*1.9)*0.31 + Math.sin(pi2*B.s)*0.17)*B.a*G.bass*(1 - 0.92*du); l += o; r += o; }
        // Flächen: vier Sägen je Ton, breit gestellt, dann Ensemble-Chor
        if (G.pad > 0.001) { let pl = 0, pr = 0; for (let j = 0; j < 4; j++) { const v = this.pad[j], q = v.p; v.f += (v.z - v.f)*glide*0.35; const d = v.f*dt, d0 = d*1.0052, d1 = d*0.9951, d2 = d*1.0019, d3 = d*0.9979; q[0] += d0; if (q[0] >= 1) q[0]--; q[1] += d1; if (q[1] >= 1) q[1]--; q[2] += d2; if (q[2] >= 1) q[2]--; q[3] += d3; if (q[3] >= 1) q[3]--; const a = saw(q[0], d0), b = saw(q[1], d1), c = saw(q[2], d2), e = saw(q[3], d3), u = j & 1 ? 0.45 : 1, z = j & 1 ? 1 : 0.45; pl += (a + c*0.8)*u + e*0.12; pr += (b + e*0.8)*z + c*0.12; }
          pl = this.pF[1].lp(this.pF[0].lp(pl)); pr = this.pF[3].lp(this.pF[2].lp(pr)); const c = this.ci; this.cb[c] = pl; this.cr[c] = pr; this.ci = (c + 1) & 4095; this.cp += 0.62*dt; if (this.cp > 1) this.cp--; const t = this.cp < 0.5 ? 4*this.cp - 1 : 3 - 4*this.cp, tr = 1.5*t - 0.5*t*t*t, tap = (b, m) => { const z = (0.0095 + 0.0026*m)*sr, y = z | 0, x = b[(c - y) & 4095]; return x + (b[(c - y - 1) & 4095] - x)*(z - y); }; const g = 0.088*G.pad*D, a = (pl + 0.85*tap(this.cr, tr))*g, b = (pr + 0.85*tap(this.cb, -tr))*g; l += a; r += b; sl += (a + b)*0.55; }
        // Arpeggio: drei Stimmen im Wechsel, damit Töne ausklingen
        for (const a of this.arp) if (a.e > 0.001) { const d = a.f*dt, d1 = d*1.0042, d2 = d*0.9963; a.p += d1; if (a.p >= 1) a.p--; a.q += d2; if (a.q >= 1) a.q--; a.s += d*0.5; if (a.s >= 1) a.s--; a.a += (1 - a.a)*at; const x = saw(a.p, d1) + saw(a.q, d2) + Math.sin(pi2*a.s)*0.5; let y = a.F[1].lp(a.F[0].lp(x)); if (a.tief) y = Math.tanh(y*1.8)*0.95; const o = y*a.a*Math.min(1, a.e*1.3)*a.v*(a.tief ? 0.34 : 0.27)*G.arp*(1 - 0.55*du); l += o*a.l; r += o*a.r; sq += o*(a.tief ? 0.22 : 0.6); sl += o*(a.tief ? 0.14 : 0.30); }
        // Glocken: weich angeschlagen, Obertöne verklingen schneller als der Grundton
        for (const v of this.gl) if (v.an > 0.0015) { const d = v.f*dt; v.p += d; if (v.p >= 1) v.p--; v.q += d*2.0014; if (v.q >= 1) v.q--; v.w += d*5.41; if (v.w >= 1) v.w--; v.a += (1 - v.a)*at*0.5; const o = (Math.sin(pi2*v.p + 0.9*v.m*Math.sin(pi2*v.q)) + 0.22*v.m*v.m*Math.sin(pi2*v.w) + 0.25*Math.sin(pi2*v.q)*v.m)*v.an*v.a*0.14; v.an *= kG; v.m *= kGm; l += o*(1 - v.pan); r += o*v.pan; sl += o*1.1; sq += o*0.55; }
        // Bläser: vier Sägen, dazu zwei eine Oktave tiefer, vor dem Filter angezerrt. Der Filter öffnet sich langsam, das macht den Ton groß statt spitz
        if (E.a > 0.0008) { E.halt -= 1/this.T; E.t += dt; E.f += (E.z - E.f)*glide; const an = E.halt > 0; E.a += ((an ? 1 : 0) - E.a)*(an ? la*0.35 : lr*0.45); const d = E.f*dt, q = E.p; let xl = 0, xr = 0; for (let c = 0; c < 4; c++) { const e = d*(1 + (c - 1.5)*0.0034); q[c] += e; if (q[c] >= 1) q[c]--; const y = saw(q[c], e); if (c & 1) { xl += y*0.8; xr += y*0.35; } else { xr += y*0.8; xl += y*0.35; } }
          const e = d*0.4994; E.s += e; if (E.s >= 1) E.s--; q[4] += d*0.5011; if (q[4] >= 1) q[4]--; const u = saw(E.s, e), z = saw(q[4], e); xl = Math.tanh((xl + u*1.1)*0.9); xr = Math.tanh((xr + z*1.1)*0.9); xl = E.F[1].lp(E.F[0].lp(xl)); xr = E.F[3].lp(E.F[2].lp(xr)); const g = E.a*0.30*G.lead*(1 - 0.45*du); l += xl*g; r += xr*g; sq += (xl + xr)*g*0.07; sl += (xl + xr)*g*0.42; }
        // Echo über Kreuz, mit jeder Runde dunkler und schlanker, dann Hall
        const el = this.dl[this.di], er = this.dr[this.di]; this.fl += 0.30*(el - this.fl); this.fr += 0.30*(er - this.fr); this.ul += 0.022*(this.fl - this.ul); this.ur += 0.022*(this.fr - this.ur); const e1 = this.fl - this.ul, e2 = this.fr - this.ur; this.dl[this.di] = sq + e2*0.50; this.dr[this.di] = e1*0.50 + sq*0.18; if (++this.di >= this.dn) this.di = 0; const eg = 0.62*(1 - 0.5*du); l += e1*eg; r += e2*eg; X.rechne((sl + (e1 + e2)*0.22)*0.55); const hg = 0.62*(1 - 0.45*du); l += X.l*hg; r += X.r*hg;
        // Ausgang: Tiefstes weg, sanfter Summenkompressor, Bandsättigung
        this.vol += (zv - this.vol)*kl*0.35; this.leis += (P.leise - this.leis)*kl; const q = this.lp, u = this.hu; u[0] += hoch*(l - u[0]); u[1] += hoch*(r - u[1]); l -= u[0]; r -= u[1]; const sp = Math.max(Math.abs(l), Math.abs(r)), zi = sp > 0.42 ? Math.pow(0.42/sp, 0.45) : 1; this.druck += (zi - this.druck)*(zi < this.druck ? 0.004 : 0.00012); q[0] += lz*(l - q[0]); q[1] += lz*(r - q[1]); const v = this.vol*(1 - 0.5*this.leis)*(1 - 0.35*br)*this.druck*1.45, x = q[0]*v, y = q[1]*v; L[i] = Math.tanh(x + 0.06*x*x)*0.96; R[i] = Math.tanh(y + 0.06*y*y)*0.96; } }
  }
  return { Spannung, Musik, BPM };
};
