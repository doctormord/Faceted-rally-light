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
     spannung 0..1 wählt fünf Stufen: einzelne Basstöne und Schläge mit Pausen, Schlagzeug im halben Tempo, Zweischritt, gebrochener Beat mit Reese-Bass, Knurrbass. Neue Schichten setzen immer auf der Eins ein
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

  // ---- Komposition: Drum and Bass mit Dubstep-Bässen, f-Moll, 174 Schläge je Minute ----
  const BPM = 174;
  // Nur Grundtöne: Es gibt bewusst keine Flächen, keine Akkorde und keinen Dauerton im Hintergrund
  const GRUND = { f: 29, D: 37, b: 34, C: 36, g: 31 };
  const FORM = [['f', 'f', 'f', 'f', 'D', 'D', 'C', 'C'], ['f', 'f', 'b', 'b', 'D', 'D', 'C', 'C'], ['b', 'b', 'f', 'f', 'b', 'b', 'g', 'C'], ['f', 'f', 'f', 'f', 'D', 'D', 'b', 'C']], MENUE = ['f', 'f', 'D', 'D', 'b', 'b', 'C', 'C'];
  // Schlagzeug je Takt: K große Trommel, S kleine, g leise Zwischenschläge. HALB halbes Tempo, SCHRITT der gerade Zweischritt, BREAK gebrochen
  const HALB = [{ K: [0, 6], S: [8], g: [15] }, { K: [0, 10], S: [8], g: [7, 13] }], SCHRITT = [{ K: [0, 10], S: [4, 12], g: [] }, { K: [0, 10], S: [4, 12], g: [7, 15] }],
    BREAK = [{ K: [0, 10], S: [4, 12], g: [7, 9, 15] }, { K: [0, 2, 10], S: [4, 12], g: [7, 9] }, { K: [0, 10, 11], S: [4, 12], g: [1, 7, 15] }, { K: [0, 2, 10], S: [4, 13], g: [7, 9, 11] }];
  // Tiefbass je Takt und Stufe: [Schritt, Halbtöne, Länge]
  const TIEF = [[[[0, 0, 3]], [[10, 0, 2.5]]], [[[0, 0, 4], [6, 0, 2], [10, 0, 3]], [[0, 0, 4], [10, 3, 2.5], [14, -2, 1.7]]], [[[0, 0, 2], [3, 0, 1.6], [6, 0, 1], [8, 12, 0.9], [10, 0, 2.4], [14, 3, 1.3]], [[0, 0, 2], [3, 0, 1.6], [6, 7, 1], [10, 0, 1.7], [13, -2, 1.8]]]];
  // Reese in kurzen Stößen, dazwischen Luft
  const STOSS = [[[0, 0, 2.2], [6, 0, 1.6], [10, 0, 1.4]], [[3, 0, 1.5], [10, 3, 1.6], [14, -2, 1.5]], [[0, 0, 2.2], [6, 0, 1.6], [11, 7, 1.2]], [[3, 0, 1.5], [6, 0, 0.9], [13, -2, 2.2]]];
  // Bassgitarrenhafter Zupfton: [Schritt, Halbtöne]. Einzelne Schläge: [Schritt, Art, Stärke], Art 0 Holz, 1 Blech, 2 Fell. Je vier Takte, mit Pausen
  const ZUPF = [[[0, 0], [3, 0], [10, 3]], [], [[0, 0], [6, -2], [7, 0]], [[10, 7], [14, -2]]], SCHLAG = [[[6, 0, 0.8], [11, 0, 0.45]], [[3, 2, 0.8], [14, 1, 0.5]], [[6, 0, 0.8]], [[8, 1, 0.4], [10, 2, 0.7], [13, 2, 0.9]]];
  // Knurrbass: [Schritt, Halbtöne, Länge, Schwingungen des Filters je Schritt, Vokal 0..1]
  const KNURR = { a: [[0, 0, 2.7, 0.34, 0.2], [3, 0, 1.8, 0.5, 0.85], [6, 0, 1.7, 1, 0.4], [8, 12, 1.4, 0.5, 0.95], [10, 0, 5, 0.25, 0.5]], b: [[0, 0, 5.6, 0.17, 0.7], [6, 3, 1.7, 0.5, 0.3], [8, 0, 2.7, 0.67, 0.9], [11, -2, 1.7, 0.5, 0.1], [13, 0, 2.8, 1, 0.6]],
    c: [[0, 0, 6.6, 0.25, 0.3], [7, 0, 0.8, 0.5, 1], [8, 0, 3.7, 0.75, 0.6], [12, 3, 1.8, 1, 0.9], [14, 1, 1.8, 1, 0.2]], d: [[0, 0, 2.7, 0.33, 0.9], [3, 0, 2.7, 0.33, 0.5], [6, 0, 1.7, 0.5, 0.2], [8, 0, 7.5, 0.34, 0.7]] };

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
    constructor(sr) { this.sr = sr; this.p = { modus: 'menue', spannung: 0, leise: 0 }; this.T = sr*60/BPM/4; this.bis = 0; this.st = 0; this.takt = 0; this.stufe = 0; this.S = 0; this.modus = 'menue'; this.rz = 22222; this.bruch = 0; this.leis = 0; this.vol = 0;
      const F = n => Array.from({ length: n }, () => new Filt()), zz = n => Array.from({ length: n }, () => Math.random());
      this.kick = { a: 0, t: 9, p: 0, v: 1 }; this.snare = { a: 0, p: 0, q: 0, v: 1, t: 9, f: F(3) }; this.geist = { a: 0, v: 0, p: 0, f: F(1) }; this.hat = { a: 0, d: 0.03, v: 1, l: 0.8, r: 1, p: zz(6), f: F(2) }; this.ride = { a: 0, p: zz(4), f: F(1) }; this.crash = { a: 0, f: F(2) }; this.fall = { a: 0, p: 0, f: 0 };
      this.tief = { p: 0, a: 0, z: 0, f: 43, w: 43, halt: 0, e: 0, L: new Filt(), H: new Filt() }; this.reese = { p: zz(4), a: 0, z: 0, f: 87, w: 87, halt: 0, F: F(4) }; this.knurr = { p: 0, q: 0, a: 0, z: 0, f: 87, halt: 0, w: 0, rate: 0.5, vok: 0.5, o: 0, F: F(6) };
      this.zupf = { p: 0, q: 0, a: 0, e: 0, f: 87, v: 0, F: F(2) }; this.einz = [0, 1, 2].map(() => ({ a: 0, t: 9, p: 0, q: 0, art: 0, v: 0, l: 1, r: 1, f: new Filt() })); this.ei = 0;
      this.riser = 0; this.rl = 0; this.rF = new Filt(); this.kn = F(2);
      this.dn = Math.round(this.T*3); this.dl = new Float32Array(this.dn); this.dr = new Float32Array(this.dn); this.di = 0; this.fl = this.fr = this.ul = this.ur = 0; this.hall = new Hall(sr, 1.1); this.lf = [0, 0.37]; this.ctl = 0; this.druck = 1; this.hu = [0, 0, 0, 0];
      this.g = { tief: 0, mitte: 0, reese: 0, knurr: 0, zupf: 0, einz: 0, dr: 0, hat: 0, ride: 0 }; this.zg = { ...this.g }; this.lp = [0, 0]; }
    setze(o) { const m = o.modus; if (m && m !== this.gew) this.gew = this.p.modus = m; if (o.spannung != null) this.p.spannung = k01(o.spannung); if (o.leise != null) this.p.leise = k01(o.leise); }   // Nach dem Zieleinlauf geht die Musik von selbst in die ruhige Fassung über
    treffer() { this.bruch = 1; }
    rausch() { this.rz ^= this.rz << 13; this.rz ^= this.rz >>> 17; this.rz ^= this.rz << 5; return this.rz/2147483648; }
    zufall() { return this.rausch()*0.5 + 0.5; }
    einschlag(v) { this.crash.a = v; this.fall.a = v; this.fall.f = 420; }   // Becken und fallender Tiefton
    // Einmal je Sechzehntel: hier steht, was wann spielt
    schlag() {
      const s = this.st, P = this.p, K = this.kick, N = this.snare;
      if (P.modus !== this.modus) { const alt = this.modus; this.modus = P.modus; if (P.modus === 'fahrt') { if (alt !== 'pause') this.takt = 0; this.stufe = 0; this.st = 0; } if (P.modus === 'ziel') { this.st = 0; this.takt = 0; K.a = K.v = 1; K.t = 0; this.einschlag(1); } if (P.modus !== 'fahrt') this.stufe = 0; return this.schlag(); }
      const m = this.modus, fa = m === 'fahrt', ta = this.takt, teil = (ta >> 3) & 3, bar = ta & 7, grund = GRUND[m === 'ziel' ? (ta < 2 ? 'D' : ta < 4 ? 'C' : 'f') : fa ? FORM[teil][bar] : MENUE[bar]], mensch = x => x*(0.88 + 0.12*this.zufall());
      if (s === 0) { // auf der Eins: Harmonie, dann Schichten; eine Stufe hinauf, hinunter erst mit Abstand
        const X = P.spannung, G = [0.16, 0.34, 0.52, 0.70]; let zi = 0; while (zi < 4 && X > G[zi] - (this.stufe > zi ? 0.09 : 0)) zi++;
        const alt = this.stufe; if (fa) { this.stufe = zi > alt ? alt + 1 : zi < alt && !(ta & 1) ? alt - 1 : alt; if (this.stufe > alt && this.stufe >= 1) this.einschlag(0.35 + 0.16*this.stufe); else if (bar === 0 && this.stufe > 1) this.einschlag(0.5); }
        this.riser = fa && (zi > this.stufe || bar === 7 && this.stufe >= 2) ? 1 : 0; this.rl = 0;
        const f = this.stufe, Z = this.zg;
        Z.tief = fa ? [0.75, 1, 1, 1, 1][f] : m === 'still' ? 0 : 0.7; Z.mitte = fa ? [0.8, 1, 0.9, 0.7, 0.35][f] : 0.7; Z.reese = fa ? [0, 0, 0.5, 1, 0.6][f] : 0; Z.knurr = fa ? [0, 0, 0, 0, 1][f] : 0; Z.zupf = fa ? [1, 0.9, 0.5, 0, 0][f] : m === 'menue' ? 0.9 : 0; Z.einz = m === 'still' || m === 'ziel' && ta < 5 ? 0 : fa ? [1, 0.8, 0.6, 0.5, 0.4][f] : 0.9;
        Z.dr = fa ? [0.6, 0.85, 0.95, 1, 1.05][f] : m === 'ziel' ? (ta < 5 ? 1 : 0.5) : m === 'menue' ? 0.55 : 0; Z.hat = fa ? [0.4, 0.55, 0.8, 0.95, 1][f] : m === 'menue' ? 0.35 : 0; Z.ride = fa ? [0, 0, 0, 0.5, 1][f] : 0; }
      const f = this.stufe, halb = f === 1 || f === 4 && bar >= 4 && (teil & 1), M = !fa || !f ? null : halb ? HALB[ta & 1] : f === 2 ? SCHRITT[ta & 1] : BREAK[ta & 3], wirbel = fa && f >= 2 && bar === 7 && s >= 12;
      // Schlagzeug
      if (M) { if (M.K.includes(s) && !wirbel) { K.a = 1; K.t = 0; K.p = 0; K.v = s ? mensch(0.95) : 1; }
        if (M.S.includes(s) || wirbel) { N.a = 1; N.t = 0; N.v = wirbel ? 0.45 + 0.15*(s - 12) : 1; } else if (M.g.includes(s)) { this.geist.a = 1; this.geist.v = mensch(f > 2 ? 0.34 : 0.22); } }
      if ((fa && !f || m === 'menue') && s === 0 && !(ta & 1)) { K.a = 1; K.t = 0; K.p = 0; K.v = 0.9; }
      if (fa || m === 'menue') { const H = this.hat, an = f === 0 ? s % 4 === 2 && (ta & 3) !== 3 || s === 15 && (ta & 1) : f === 1 ? s % 2 === 0 || s === 11 : f === 2 ? s % 2 === 0 : true; if (an) { const off = s % 4 === 2; H.a = 1; H.v = mensch(off ? 1 : s % 2 ? 0.30 : 0.55)*(0.85 + 0.3*this.zufall()); H.d = off && f > 1 ? 0.085 : 0.022 + 0.02*this.zufall(); const w = this.zufall()*0.35; H.l = s % 4 < 2 ? 1 : 1 - w; H.r = s % 4 < 2 ? 1 - w : 1; } if (f > 2 && s % 4 === (halb ? 0 : 2)) this.ride.a = 1; }
      // Bässe
      const B = this.tief, R = this.reese, Q = this.knurr; if (m !== 'still') { const L = fa ? TIEF[Math.min(f, 2)] : TIEF[0]; for (const [q, h, l] of L[ta % L.length]) if (q === s && !(halb && f === 4 && q % 8 > 5)) { B.w = hz(grund + h); B.z = 1; B.e = 1; B.halt = l; if (B.a < 0.05) { B.f = B.w; B.p = 0; } } }
      if (fa && f > 1) { for (const [q, h, l] of STOSS[ta & 3]) if (q === s) { R.w = hz(grund + 12 + h); R.z = 1; R.halt = l; } }
      if (fa && f === 4) { const ph = (halb ? 'cdcb' : 'abad')[ta & 3]; for (const [q, h, l, ra, vo] of KNURR[ph]) if (q === s) { Q.f = hz(grund + 12 + h); Q.z = 1; Q.halt = l; Q.w = 0; Q.rate = ra; Q.vok = vo; } }
      // Zupfbass und einzelne Schläge mit Echo
      if (fa ? f < 3 : m === 'menue') for (const [q, h] of ZUPF[ta & 3]) if (q === s) { const z = this.zupf; z.f = hz(grund + 12 + h); z.a = 0; z.e = 1; z.v = mensch(1); }
      if (m !== 'still') for (const [q, art, v] of SCHLAG[ta & 3]) if (q === s) { const e = this.einz[this.ei = (this.ei + 1) % 3], w = this.zufall()*0.5; e.a = 1; e.t = 0; e.p = e.q = 0; e.art = art; e.v = mensch(v); e.l = this.ei & 1 ? 1 : 1 - w; e.r = this.ei & 1 ? 1 - w : 1; }
      if (m === 'ziel') { if (ta < 5 && (ta % 2 === 0) && s === 0) { K.a = K.v = 1; K.t = 0; K.p = 0; if (ta) this.einschlag(ta === 4 ? 1 : 0.6); } if (ta < 4 && s === 8) { N.a = N.v = 1; N.t = 0; } if (ta === 3 && s >= 12) { N.a = 1; N.t = 0; N.v = 0.4 + 0.15*(s - 12); } if (ta >= 12 && s === 0) this.modus = this.p.modus = 'menue'; }
      if (++this.st > 15) { this.st = 0; this.takt++; } }
    // Klangerzeugung. Eckfrequenzen und langsame Hüllkurven alle 16 Werte, Schwingungen je Wert
    rechne(L, R, n) {
      const sr = this.sr, dt = 1/sr, P = this.p, G = this.g, Z = this.zg, pi2 = 2*Math.PI, C = 16*dt, zv = P.modus === 'still' ? 0 : 1, jeT = 1/this.T;
      this.bruch = Math.max(0, this.bruch - n*dt/1.6); const br = this.bruch > 0.45 ? 1 : this.bruch/0.45, dd = 1 - br;
      this.S += (P.spannung - this.S)*(1 - Math.exp(-n*dt/0.4)); const S = this.modus === 'fahrt' ? this.S : this.modus === 'ziel' ? 0.6 : 0.12;
      const kl = 1 - Math.exp(-dt/0.12), kSn = Math.exp(-dt/0.075), kGe = Math.exp(-dt/0.035), kC = Math.exp(-dt/0.9), kFa = Math.exp(-dt/0.55), kRi = Math.exp(-dt/0.11), glide = 1 - Math.exp(-dt/0.03), an = 1 - Math.exp(-dt/0.004), ab = 1 - Math.exp(-dt/0.016), kH = Math.exp(-dt/Math.max(this.hat.d, 0.015)), lz = 1 - Math.exp(-pi2*(br > 0 ? 18000*Math.pow(0.018, br) : 18000)/sr), hoch = 1 - Math.exp(-pi2*24/sr);
      const K = this.kick, N = this.snare, E = this.geist, H = this.hat, I = this.ride, Y = this.crash, V = this.fall, B = this.tief, U = this.reese, Q = this.knurr, z1 = this.zupf, X = this.hall, lf = this.lf, HF = [205.3, 304.4, 369.6, 522.7, 540, 800], IF = [1047, 1481, 2213, 3109];
      for (let i = 0; i < n; i++) {
        if (this.bis <= 0) { this.schlag(); this.bis += this.T; } this.bis--;
        if (this.ctl-- <= 0) { this.ctl = 15; const kg = 1 - Math.exp(-C/0.12); for (const k in G) G[k] += (Z[k] - G[k])*kg;
          lf[0] += 0.083*C; lf[1] += 0.31*C; if (lf[0] > 1) lf[0]--; if (lf[1] > 1) lf[1]--; const m2 = Math.sin(pi2*lf[1]);
          B.e *= Math.exp(-C/0.09); B.L.stelle(420 + (900 + 900*S)*B.e, 0.7, sr); B.H.stelle(170, 1.1, sr);
          const fr = 380 + (350 + 1100*S)*(0.55 + 0.45*m2); U.F[0].stelle(fr, 0.7, sr); U.F[1].stelle(fr*1.15, 0.75, sr); U.F[2].stelle(110, 1.2, sr); U.F[3].stelle(110, 1.2, sr);
          // Knurrbass: der Filter läuft im Takt auf und zu, zwei Formanten wandern dabei von „o“ nach „ä“
          Q.w += Q.rate*16*jeT; const o = Q.o = 0.5 - 0.5*Math.cos(pi2*Math.min(Q.rate < 0.3 ? 0.999 : 99, Q.w)), v = k01(Q.vok*0.6 + 0.5*o); Q.F[0].stelle(170 + 2600*o*o, 0.55, sr); Q.F[1].stelle(280 + 620*v, 0.22, sr); Q.F[2].stelle(750 + 1750*v*v, 0.18, sr); Q.F[3].stelle(300 + 640*v, 0.22, sr); Q.F[4].stelle(800 + 1850*v*v, 0.18, sr); Q.F[5].stelle(130, 1.2, sr);
          z1.e *= Math.exp(-C/0.10); const fz = 330 + (1900 + 1200*S)*z1.e*z1.e; z1.F[0].stelle(fz, 0.6, sr); z1.F[1].stelle(fz*1.2, 1.2, sr); for (const e of this.einz) e.f.stelle(e.art === 1 ? 4200 : 1500, e.art === 1 ? 0.5 : 0.35, sr);
          N.f[0].stelle(2100, 0.8, sr); N.f[1].stelle(5600, 1.1, sr); N.f[2].stelle(7200, 1.4, sr); E.f[0].stelle(2600, 1.1, sr); H.f[0].stelle(8200, 1.0, sr); H.f[1].stelle(10500, 0.8, sr); I.f[0].stelle(6200, 1.0, sr); Y.f[0].stelle(3600, 1.2, sr); Y.f[1].stelle(8800, 0.9, sr); this.kn[0].stelle(2300, 0.6, sr); this.rF.stelle(400 + 6500*this.rl*this.rl, 0.35, sr); }
        const w = this.rausch(); let l = 0, r = 0, sl = 0, sq = 0;   // sl, sq: Anteil für Hall und Echo
        // Große Trommel: kurzer, harter Schlag; darunter weicht der Bass aus
        let k = 0; K.t += dt; if (K.a > 0.0008) { const t = K.t; K.p += (50 + 130*Math.exp(-t*38) + 700*Math.exp(-t*260))*dt; const h = t < 0.045 ? 1 : Math.exp(-(t - 0.045)*21); K.a = h; k = Math.tanh(Math.sin(pi2*K.p)*h*2.6)*0.46 + (t < 0.09 ? Math.sin(pi2*(330*t + 9*(1 - Math.exp(-t*90))))*0.34*Math.exp(-t*48) : 0) + (t < 0.008 ? this.kn[0].bp(w)*1.3*(1 - t/0.008) : 0); k *= K.v; }
        const du = K.t < 0.3 ? Math.min(1, K.t*400)*Math.exp(-K.t/0.075)*Math.min(1, G.dr*1.1) : 0; N.t += dt; const dS = N.t < 0.2 ? Math.exp(-N.t/0.05)*Math.min(1, G.dr)*N.v : 0, D = (1 - 0.75*du)*(1 - 0.35*dS);
        // Kleine Trommel: Fell bei 200 Hz mit fallendem Ton, knackiger Anschlag, heller Teppich
        let sn = 0; if (N.a > 0.0008) { const t = N.t; N.p += (196 + 170*Math.exp(-t*110))*dt; N.q += 352*dt; N.a *= kSn; sn = Math.sin(pi2*N.p)*0.85*Math.exp(-t*19) + Math.sin(pi2*N.q)*0.22*Math.exp(-t*34) + N.f[0].bp(w)*1.5*Math.exp(-t*30) + N.f[1].hp(w)*0.55*N.a + (t < 0.004 ? w*0.8 : 0); sn = Math.tanh(sn*1.7*N.v)*0.64; }
        if (E.a > 0.0008) { E.p += 215*dt; E.a *= kGe; sn += (E.f[0].bp(w)*1.1 + Math.sin(pi2*E.p)*0.35)*E.a*E.v; }
        // Becken: sechs krumme Rechtecke statt Rauschen, klingt nach Blech
        let h = 0; if (H.a > 0.0008) { let m = 0; const q = H.p; for (let j = 0; j < 6; j++) { q[j] += HF[j]*1.62*dt; if (q[j] >= 1) q[j]--; m += q[j] < 0.5 ? 1 : -1; } h = H.f[1].hp(H.f[0].hp(m*0.14 + w*0.45))*H.a*H.v*0.85; H.a *= kH; }
        let ri = 0; if (I.a > 0.0008) { let m = 0; for (let j = 0; j < 4; j++) { I.p[j] += IF[j]*dt; if (I.p[j] >= 1) I.p[j]--; m += I.p[j] < 0.5 ? 1 : -1; } ri = I.f[0].hp(m*0.15 + w*0.25)*I.a*0.42*G.ride*dd; I.a *= kRi; }
        let cr = 0; if (Y.a > 0.0008) { cr = (Y.f[1].hp(w)*0.7 + Y.f[0].bp(w)*0.35)*Y.a*0.36; Y.a *= kC; }
        let fa = 0; if (V.a > 0.002) { V.f = 38 + (V.f - 38)*(1 - dt*4.2); V.p += V.f*dt; V.a *= kFa; fa = Math.sin(pi2*V.p)*V.a*0.30; }
        if (this.riser) { this.rl = Math.min(1, this.rl + jeT/16); const q = this.rF.bp(w)*this.rl*this.rl*0.26; cr += q; sl += q*0.5; } else if (this.rl) this.rl = 0;
        const dr = G.dr*dd, hh = h*G.hat*dd; l += (k + sn)*dr + hh*H.l + cr + ri*0.7 + fa; r += (k + sn)*dr + hh*H.r + cr*0.8 + ri + fa; sl += sn*0.20*dr + hh*0.05 + cr*0.35;
        // Bass: der Sinus ist nur Zugabe für Kopfhörer. Tragen muss die Mitte: derselbe Ton stark angezerrt und auf etwa 180 bis 900 Hz begrenzt, das Ohr ergänzt den Grundton
        B.halt -= jeT; if (B.halt < 0) B.z = 0; B.a += (B.z - B.a)*(B.z > B.a ? an : ab); if (B.a > 0.0005) { B.f += (B.w - B.f)*glide; B.p += B.f*dt; if (B.p >= 1) B.p--; const x = Math.sin(pi2*B.p), y = B.H.hp(B.L.lp(Math.tanh((x + 0.6*Math.sin(pi2*2*B.p) + 0.5*saw(B.p, B.f*dt))*3.2))), g = B.a*G.tief*(1 - 0.3*dS), o = (Math.tanh(x*1.6)*0.23*(1 - 0.85*du) + Math.tanh(y*1.6)*0.38*G.mitte*(1 - 0.5*du))*g; l += o; r += o; }
        // Reese: vier verstimmte Sägen, die gegeneinander schweben, dann Filter und Zerre
        U.halt -= jeT; if (U.halt < 0) U.z = 0; U.a += (U.z - U.a)*(U.z > U.a ? an*0.5 : ab*0.5); if (U.a > 0.0005 && G.reese > 0.002) { U.f += (U.w - U.f)*glide; const q = U.p, d = U.f*dt, d0 = d*1.011, d1 = d*0.9905, d2 = d*1.0035, d3 = d*0.4985; q[0] += d0; if (q[0] >= 1) q[0]--; q[1] += d1; if (q[1] >= 1) q[1]--; q[2] += d2; if (q[2] >= 1) q[2]--; q[3] += d3; if (q[3] >= 1) q[3]--; const a = saw(q[0], d0), b = saw(q[1], d1), c = saw(q[2], d2) + 0.5*saw(q[3], d3), g = U.a*0.27*G.reese*D*dd; let x = U.F[0].lp(Math.tanh((a + c*0.7)*0.9)), y = U.F[1].lp(Math.tanh((b + c*0.7)*0.9)); x = U.F[2].hp(Math.tanh(x*2.2))*g; y = U.F[3].hp(Math.tanh(y*2.2))*g; l += x; r += y; sl += (x + y)*0.06; }
        // Knurrbass: Frequenzmodulation, deren Stärke mit dem Filter atmet, durch Zerre, Tiefpass und zwei Formanten
        Q.halt -= jeT; if (Q.halt < 0) Q.z = 0; Q.a += (Q.z - Q.a)*(Q.z > Q.a ? an : ab); if (Q.a > 0.0005 && G.knurr > 0.002) { Q.p += Q.f*dt; if (Q.p >= 1) Q.p--; Q.q += Q.f*0.5*dt; if (Q.q >= 1) Q.q--; const o = Q.o, mo = Math.sin(pi2*2*Q.p), x = Math.tanh((Math.sin(pi2*Q.p + (0.6 + 3.4*o)*mo + 0.8*Math.sin(pi2*Q.q)) + 0.55*saw(Q.p, Q.f*dt))*(1.4 + 1.8*o)), t = Q.F[0].lp(x), g = Q.a*0.29*G.knurr*D*dd;
          const a = Q.F[5].hp(Math.tanh(t*0.75 + (Q.F[1].bp(x)*2.0 + Q.F[2].bp(x)*2.4)*(0.35 + 0.65*o)))*g, b = Math.tanh((Q.F[3].bp(x)*1.4 + Q.F[4].bp(x)*2.0)*(0.35 + 0.65*o))*g*0.45; l += a + b; r += a - b*0.6; sl += a*0.10; sq += b*0.12; }
        // Zupfbass: kurzer Anriss, sofort wieder weg
        if (z1.e > 0.004) { z1.a += (1 - z1.a)*an; const d = z1.f*dt; z1.p += d; if (z1.p >= 1) z1.p--; z1.q += d*2.003; if (z1.q >= 1) z1.q--; const o = Math.tanh(z1.F[1].lp(z1.F[0].lp(saw(z1.p, d) + 0.6*saw(z1.q, d*2)))*3.4)*z1.a*Math.min(1, z1.e*1.8)*z1.v*0.36*G.zupf*(1 - 0.6*du)*dd; l += o; r += o; sq += o*0.10; }
        // Einzelne Schläge: Holz, Blech, Fell. Sie dürfen ins Echo, sonst nichts
        for (const e of this.einz) if (e.a > 0.001) { const t = e.t += dt; let x; if (e.art === 0) { e.p += (840 + 500*Math.exp(-t*300))*dt; e.a = Math.exp(-t*55); x = (Math.sin(pi2*e.p) + e.f.bp(w)*0.9)*e.a; } else if (e.art === 1) { e.p += 1370*dt; e.q += 2217*dt; e.a = Math.exp(-t*20); x = (Math.sin(pi2*e.p)*Math.sin(pi2*e.q)*0.5 + e.f.bp(w)*0.8)*e.a; } else { e.p += (165 + 210*Math.exp(-t*32))*dt; e.a = Math.exp(-t*13); x = Math.tanh(Math.sin(pi2*e.p)*1.8)*e.a + (t < 0.005 ? w*0.4 : 0); }
          x *= e.v*0.26*G.einz*dd; l += x*e.l; r += x*e.r; sq += x*(e.art === 2 ? 0.25 : 0.55); sl += x*0.25; }
        // Echo über Kreuz, mit jeder Runde dunkler und schlanker, dann Hall
        const el = this.dl[this.di], er = this.dr[this.di]; this.fl += 0.26*(el - this.fl); this.fr += 0.26*(er - this.fr); this.ul += 0.03*(this.fl - this.ul); this.ur += 0.03*(this.fr - this.ur); const e1 = this.fl - this.ul, e2 = this.fr - this.ur; this.dl[this.di] = sq + e2*0.45; this.dr[this.di] = e1*0.45 + sq*0.15; if (++this.di >= this.dn) this.di = 0; const eg = 0.62*(1 - 0.5*du); l += e1*eg; r += e2*eg; X.rechne((sl + (e1 + e2)*0.22)*0.5); const hg = 0.58*(1 - 0.5*du); l += X.l*hg; r += X.r*hg;
        // Ausgang: Tiefstes weg, sanfter Summenkompressor, Bandsättigung
        this.vol += (zv - this.vol)*kl*0.35; this.leis += (P.leise - this.leis)*kl; const q = this.lp, u = this.hu; u[0] += hoch*(l - u[0]); u[1] += hoch*(r - u[1]); l -= u[0]; r -= u[1]; const sp = Math.max(Math.abs(l), Math.abs(r)), zi = sp > 0.45 ? Math.pow(0.45/sp, 0.45) : 1; this.druck += (zi - this.druck)*(zi < this.druck ? 0.003 : 0.00018); q[0] += lz*(l - q[0]); q[1] += lz*(r - q[1]); const v = this.vol*(1 - 0.5*this.leis)*(1 - 0.35*br)*this.druck*1.35, x = q[0]*v, y = q[1]*v; L[i] = Math.tanh(x + 0.06*x*x)*0.96; R[i] = Math.tanh(y + 0.06*y*y)*0.96; } }
  }
  return { Spannung, Musik, BPM };
};
