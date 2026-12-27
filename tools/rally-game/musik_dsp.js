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
     spannung 0..1 wählt die Schichten: Flächen und Glocken, Tiefbass, Schlagzeug, Arpeggio, Melodie. Neue Schichten setzen immer auf der Eins ein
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
  // Melodie: [Schritt, Ton, Länge] je Takt, Teil 0 und 1 der Form
  const MEL = [
    [[[0, 76, 5], [6, 74, 2], [8, 72, 4], [12, 74, 4]], [[0, 72, 5], [6, 69, 8]], [[0, 67, 4], [4, 72, 4], [8, 76, 4], [12, 79, 4]], [[0, 74, 8], [8, 71, 4], [12, 74, 4]], [[0, 76, 5], [6, 74, 2], [8, 72, 4], [12, 74, 4]], [[0, 77, 5], [6, 76, 2], [8, 72, 8]], [[0, 79, 6], [6, 76, 4], [10, 74, 2], [12, 72, 4]], [[0, 74, 14]]],
    [[[0, 81, 5], [6, 79, 2], [8, 76, 4], [12, 74, 2], [14, 76, 2]], [[0, 77, 5], [6, 76, 2], [8, 72, 6]], [[0, 79, 5], [6, 76, 2], [8, 74, 4], [12, 72, 4]], [[0, 74, 4], [4, 76, 4], [8, 79, 8]], [[0, 81, 5], [6, 79, 2], [8, 76, 4], [12, 79, 4]], [[0, 81, 5], [6, 84, 8]], [[0, 83, 4], [4, 79, 4], [8, 76, 8]], [[0, 78, 4], [4, 76, 4], [8, 71, 8]]],
    [[[0, 81, 6], [6, 79, 2], [8, 77, 8]], [[0, 83, 6], [6, 81, 2], [8, 79, 8]], [[0, 84, 10], [12, 83, 2], [14, 81, 2]], [[0, 76, 14]], [[0, 81, 6], [6, 79, 2], [8, 77, 8]], [[0, 83, 6], [6, 84, 2], [8, 86, 8]], [[0, 88, 14]], [[0, 83, 6], [8, 79, 8]]],
    [[[0, 74, 4], [4, 77, 4], [8, 81, 8]], [[0, 79, 4], [4, 77, 4], [8, 72, 8]], [[0, 76, 14]], [[4, 72, 4], [8, 76, 4], [12, 81, 4]], [[0, 86, 8], [8, 81, 8]], [[0, 84, 8], [8, 81, 8]], [[0, 80, 14]], [[0, 83, 8], [8, 88, 8]]]];
  const ARP = [[0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 3, 1, 2], [3, 1, 0, 1, 3, 1, 2, 1, 3, 1, 0, 1, 2, 3, 2, 1], [0, 2, 1, 3, 0, 2, 1, 3, 1, 2, 3, 2, 1, 3, 2, 1], [0, 0, 2, 1, 3, 3, 2, 1, 0, 0, 2, 1, 3, 2, 3, 2]];

  class Musik {
    constructor(sr) { this.sr = sr; this.p = { modus: 'menue', spannung: 0, leise: 0 }; this.T = sr*60/BPM/4; this.bis = 0; this.st = 0; this.takt = 0; this.stufe = 0; this.S = 0; this.modus = 'menue'; this.rz = 22222; this.bruch = 0; this.duck = 0; this.leis = 0; this.vol = 0; this.zielT = 0;
      const pol = n => Array.from({ length: n }, () => ({ an: 0, p: 0, q: 0 }));
      this.kick = { a: 0, t: 9, p: 0 }; this.snare = { a: 0, p: 0, l: 0, b: 0 }; this.hat = { a: 0, d: 0 }; this.crash = { a: 0 }; this.roll = 0;
      this.bass = { p: 0, a: 0, e: 0, f: 55, l: 0, b: 0, halt: 0 }; this.pad = [57, 60, 64, 67].map(n => ({ f: hz(n), z: hz(n), p: [Math.random(), Math.random(), Math.random()] })); this.pf = [0, 0, 0, 0]; this.padG = 0;
      this.arp = { p: 0, q: 0, e: 0, f: 440, l: 0, l2: 0, g: 0, pan: 0 }; this.gl = pol(5); this.gi = 0; this.lead = { p: [0, 0.3, 0.7], a: 0, f: 440, z: 440, halt: 0, l: 0, l2: 0, v: 0, g: 0 }; this.riser = 0; this.rl = 0;
      // Echo 3/16 über Kreuz und kleiner Hall (vier Kämme je Seite)
      this.dn = Math.round(this.T*3); this.dl = new Float32Array(this.dn); this.dr = new Float32Array(this.dn); this.di = 0; this.fl = this.fr = 0;
      const K = [1557, 1617, 1491, 1422]; this.kl = K.map(x => ({ b: new Float32Array(Math.round(x*sr/44100)*2), i: 0, l: 0 })); this.kr = K.map(x => ({ b: new Float32Array(Math.round((x + 23)*sr/44100)*2), i: 0, l: 0 })); this.al = { b: new Float32Array(Math.round(556*sr/44100)), i: 0 }; this.ar = { b: new Float32Array(Math.round(579*sr/44100)), i: 0 };
      this.g = { pad: 0, bass: 0, arp: 0, lead: 0, dr: 0, hat: 0 }; this.zg = { ...this.g }; this.lp = [0, 0]; this.dc = [0, 0, 0, 0]; }
    setze(o) { const m = o.modus; if (m && m !== this.gew) this.gew = this.p.modus = m; if (o.spannung != null) this.p.spannung = k01(o.spannung); if (o.leise != null) this.p.leise = k01(o.leise); }   // Nach dem Zieleinlauf geht die Musik von selbst in die ruhige Fassung über
    treffer() { this.bruch = 1; }
    rausch() { this.rz ^= this.rz << 13; this.rz ^= this.rz >>> 17; this.rz ^= this.rz << 5; return this.rz/2147483648; }
    zufall() { return this.rausch()*0.5 + 0.5; }
    glocke(n, a) { const v = this.gl[this.gi = (this.gi + 1) % this.gl.length]; v.an = a; v.f = hz(n); v.m = 1; v.pan = 0.2 + 0.6*this.zufall(); }
    // Einmal je Sechzehntel: hier steht, was wann spielt
    schlag() {
      const s = this.st, P = this.p;
      if (P.modus !== this.modus) { const alt = this.modus; this.modus = P.modus; if (P.modus === 'fahrt') { if (alt !== 'pause') this.takt = 0; this.stufe = 0; this.st = 0; this.neu = true; } if (P.modus === 'ziel') { this.st = 0; this.takt = 0; this.kick.a = 1; this.kick.t = 0; this.crash.a = 1; } if (P.modus !== 'fahrt') this.stufe = 0; return this.schlag(); }
      const m = this.modus, ta = this.takt, teil = (ta >> 3) & 3, bar = ta & 7, name = m === 'ziel' ? (ta < 1 ? 'F' : ta < 2 ? 'G' : 'A') : m === 'fahrt' ? FORM[teil][bar] : MENUE[bar], A = AKK[name];
      if (s === 0) { // auf der Eins: Harmonie, dann Schichten; eine Stufe hinauf, hinunter erst mit Abstand
        const X = P.spannung, G = [0.16, 0.34, 0.52, 0.70]; let zi = 0; while (zi < 4 && X > G[zi] - (this.stufe > zi ? 0.09 : 0)) zi++;
        const alt = this.stufe; if (m === 'fahrt') { this.stufe = zi > alt ? alt + 1 : zi < alt && !(ta & 1) ? alt - 1 : alt; if (this.stufe > alt && this.stufe >= 2) this.crash.a = 0.5 + 0.12*this.stufe; } else this.stufe = 0;
        this.riser = m === 'fahrt' && (zi > this.stufe || bar === 7 && this.stufe >= 2) ? 1 : 0; this.rl = 0;
        this.pad.forEach((v, i) => { v.z = hz(A[i + 1]); }); const f = this.stufe, Z = this.zg;
        Z.pad = m === 'still' ? 0 : m === 'ziel' ? (ta < 4 ? 0.9 : 0.55) : m === 'menue' ? 1.3 : [1.35, 1.0, 0.7, 0.58, 0.55][f]; Z.bass = m === 'fahrt' ? [0.55, 0.8, 0.9, 1, 1][f] : m === 'ziel' && ta < 4 ? 0.8 : m === 'menue' ? 0.5 : 0; Z.dr = m === 'fahrt' ? [0, 0.55, 0.9, 1, 1.08][f] : 0; Z.hat = m === 'fahrt' ? [0, 0.35, 0.6, 0.85, 1][f] : 0; Z.arp = m === 'fahrt' ? [0, 0.45, 0.7, 0.9, 0.85][f] : m === 'menue' ? 0.3 : 0; Z.lead = m === 'fahrt' && f === 4 ? 1 : 0; }
      const f = this.stufe, B = this.bass, bs = (o, a, h) => { B.f = hz(A[0] + (A[0] < 31 ? 12 : 0) + o); B.a = a; B.e = 1; B.halt = h; };
      // Schlagzeug: halbes Tempo, dann durchgehend, zuletzt mit Zwischenschlägen
      if (m === 'fahrt') { const K = f === 1 ? s === 0 || s === 10 : f >= 2 && s % 4 === 0 || f === 4 && s === 14 && (ta & 1), fuell = bar === 7 && s >= 12 && f >= 2; if (K) { this.kick.a = 1; this.kick.t = 0; this.kick.p = 0; } if (f === 1 && s === 8 || f >= 2 && s % 8 === 4 || fuell && f >= 3) { this.snare.a = fuell ? 0.55 + 0.12*(s - 12) : 1; } else if (f >= 3 && (s === 7 || s === 15) && (ta & 1)) this.snare.a = 0.28;
        if (f === 1 ? s % 4 === 2 : f === 2 ? s % 2 === 0 : f > 2) { const off = s % 4 === 2; this.hat.a = off ? 1 : s % 2 ? 0.34 : 0.5; this.hat.d = off && f >= 2 ? 0.11 : 0.032; } }
      // Bass: Liegeton, Achtel, Galopp
      if (m === 'ziel') { if (ta < 3 && s === 0) bs(0, 1, ta === 2 ? 40 : 14); } else if (m !== 'still') { if (f === 0) { if (s === 0) bs(0, 0.8, 14); } else if (f === 1) { if (s === 0 || s === 6 || s === 10) bs(0, 0.9, 3); } else if (f === 2) { if (s % 2 === 0) bs(s % 4 === 2 ? 12 : 0, s % 4 ? 0.8 : 0.95, 1.4); } else if (s % 4 !== 1) bs(s % 4 === 3 ? 12 : bar === 7 && s >= 8 ? 7 : 0, s % 4 === 0 ? 0.8 : 1, 0.8); }
      // Arpeggio
      if (m === 'fahrt' && f > 0 && (f > 1 || s % 2 === 0) || m === 'menue' && s % 4 === 0) { const i = ARP[(teil + (ta >> 2)) & 3][s], a = this.arp; a.f = hz(A[1 + i] + 12 + (f >= 3 && s % 8 > 5 ? 12 : 0)); a.e = s % 4 === 0 ? 1 : 0.75; a.pan = s % 2 ? 0.7 : 0.3; }
      // Glocken: verstreut, in der Ruhe öfter
      if (m === 'ziel' ? ta >= 2 && ta < 7 && s % 4 === 0 : s % 2 === 0 && this.zufall() < (m === 'menue' ? 0.17 : [0.2, 0.11, 0.06, 0.03, 0.02][f])) { const i = 1 + Math.floor(this.zufall()*4); this.glocke(A[i] + 24 - (this.zufall() < 0.4 ? 12 : 0), 0.35 + 0.4*this.zufall()); }
      // Melodie
      if (m === 'fahrt' && f === 4) for (const [q, n, l] of MEL[teil][bar]) if (q === s) { const v = this.lead; v.z = hz(n); if (v.a < 0.05) v.f = v.z; v.halt = l*0.92; v.a = Math.max(v.a, 0.05); }
      if (m === 'ziel') { const Z = [[[0, 81]], [[0, 83], [8, 86]], [[0, 88]]][ta]; if (Z) for (const [q, n] of Z) if (q === s) { const v = this.lead; v.z = hz(n); v.halt = ta === 2 ? 22 : 7.5; v.a = Math.max(v.a, 0.05); this.zg.lead = 0.9; } if (ta === 2 && s === 0) { this.crash.a = 1; this.kick.a = 1; this.kick.t = 0; } if (ta >= 5) this.zg.lead = 0; if (ta >= 14 && s === 0) this.modus = this.p.modus = 'menue'; }
      if (++this.st > 15) { this.st = 0; this.takt++; } }
    rechne(L, R, n) {
      const sr = this.sr, dt = 1/sr, P = this.p, kg = 1 - Math.exp(-dt/0.25), G = this.g, Z = this.zg, pi2 = 2*Math.PI, saw = (p, d) => { let v = 2*p - 1; if (p < d) { const t = p/d; v -= t + t - t*t - 1; } else if (p > 1 - d) { const t = (p - 1)/d; v -= t*t + t + t + 1; } return v; };
      const zv = P.modus === 'still' ? 0 : 1; this.bruch = Math.max(0, this.bruch - n*dt/1.6); const br = this.bruch > 0.45 ? 1 : this.bruch/0.45;
      this.S += (P.spannung - this.S)*(1 - Math.exp(-n*dt/0.4)); const S = this.modus === 'fahrt' ? this.S : this.modus === 'ziel' ? 0.75 : 0.12;
      const fp = Math.min(0.45, 2*Math.sin(Math.PI*Math.min(0.12, (620 + 4200*S)/sr))), fb0 = 140 + 200*S, fbE = 700 + 2600*S, fa = 1300 + 6500*S, kl = 1 - Math.exp(-dt/0.12), kD = Math.exp(-dt*7), kS = Math.exp(-dt/0.085), kC = Math.exp(-dt/0.75), kB = Math.exp(-dt/0.12), kA = Math.exp(-dt/0.13), kG = Math.exp(-dt/0.9), glide = 1 - Math.exp(-dt/0.03), la = 1 - Math.exp(-dt/0.012), lr = 1 - Math.exp(-dt/0.09), fs = 2*Math.sin(Math.PI*1750/sr), lz = 1 - Math.exp(-pi2*(br > 0 ? 18000*Math.pow(0.018, br) : 18000)/sr), ll = 1 - Math.exp(-pi2*(2600 + 5200*S)/sr), kH = Math.exp(-dt/Math.max(this.hat.d, 0.02));
      for (let i = 0; i < n; i++) {
        if (this.bis <= 0) { this.schlag(); this.bis += this.T; } this.bis--;
        for (const k in G) G[k] += (Z[k] - G[k])*kg;
        const w = this.rausch(); let l = 0, r = 0, sl = 0, sq = 0;   // sl, sq: Anteil für Hall und Echo
        // Schlagzeug
        const K = this.kick; let k = 0; if (K.a > 0.001) { K.t += dt; K.p += (46 + 190*Math.exp(-K.t*42))*dt; k = Math.sin(pi2*K.p)*K.a + (K.t < 0.004 ? w*0.35 : 0); K.a *= kD; k = Math.tanh(k*1.7)*0.50; } this.duck = K.a*0.72*Math.min(1, G.dr*1.2);
        const N = this.snare; let sn = 0; if (N.a > 0.001) { const h = w - N.l - 0.9*N.b; N.b += fs*h; N.l += fs*N.b; N.p += 188*dt; sn = (N.b*0.95 + (w - N.l)*0.16 + Math.sin(pi2*N.p)*0.30*N.a)*N.a; N.a *= kS; }
        const H = this.hat; let h = 0; const hp = w - (this.hv || 0); this.hv = w; if (H.a > 0.001) { h = hp*H.a*0.17; H.a *= kH; } const C = this.crash; let cr = 0; if (C.a > 0.001) { cr = hp*C.a*0.15; C.a *= kC; }
        if (this.riser) { this.rl = Math.min(1, this.rl + 1/(this.T*16)); const q = this.rl*this.rl; cr += hp*q*0.055; sq += hp*q*0.02; }
        const dd = (1 - br); l += (k + sn*0.95)*G.dr*dd + h*G.hat*dd*0.9 + cr; r += (k + sn*0.95)*G.dr*dd + h*G.hat*dd + cr*0.85; sl += (sn*0.22*G.dr*dd + cr*0.3);
        const D = 1 - this.duck;
        // Bass
        const B = this.bass; if (B.a > 0.0005) { B.p += B.f*dt; if (B.p >= 1) B.p -= 1; B.q = (B.q || 0) + B.f*0.5*dt; if (B.q >= 1) B.q -= 1; const x = saw(B.p, B.f*dt)*0.55 + Math.sin(pi2*B.p)*0.75, f = Math.min(0.5, 2*Math.sin(Math.PI*Math.min(0.13, (fb0 + fbE*B.e*B.e)/sr))), hh = x - B.l - 0.55*B.b; B.b += f*hh; B.l += f*B.b; B.e *= kB; B.halt -= 1/this.T; if (B.halt < 0) B.a *= 0.9992; const o = Math.tanh(B.l*1.9*B.a)*0.31*G.bass*(1 - this.duck*0.9); l += o; r += o; }
        // Flächen
        let pl = 0, pr = 0; for (let j = 0; j < 4; j++) { const v = this.pad[j]; v.f += (v.z - v.f)*glide*0.5; const q = v.p; for (let c = 0; c < 3; c++) { const ff = v.f*(c === 0 ? 1.0035 : c === 1 ? 0.9962 : 0.5); q[c] += ff*dt; if (q[c] >= 1) q[c] -= 1; const y = saw(q[c], ff*dt); if (c === 0) pl += y; else if (c === 1) pr += y; else { pl += y*0.35; pr += y*0.35; } } }
        const F = this.pf; this.lfo = (this.lfo || 0) + dt*0.11; if (this.lfo > 1) this.lfo--; const fpl = fp*(1 + 0.28*Math.sin(pi2*this.lfo)), fpr = fp*(1 - 0.28*Math.sin(pi2*this.lfo)); F[1] += fpl*(pl - F[0] - 0.8*F[1]); F[0] += fpl*F[1]; F[3] += fpr*(pr - F[2] - 0.8*F[3]); F[2] += fpr*F[3]; const pg = 0.10*G.pad*D; l += F[0]*pg; r += F[2]*pg; sl += (F[0] + F[2])*pg*0.5;
        // Arpeggio
        const a = this.arp; if (a.e > 0.001) { a.p += a.f*dt; if (a.p >= 1) a.p -= 1; a.q += a.f*1.006*dt; if (a.q >= 1) a.q -= 1; const x = saw(a.p, a.f*dt) + saw(a.q, a.f*dt), c = 1 - Math.exp(-pi2*(250 + fa*a.e*a.e)/sr); a.l += c*(x - a.l); a.l2 += c*(a.l - a.l2); a.e *= kA; const o = a.l2*a.e*0.25*G.arp*(1 - this.duck*0.6); l += o*(1 - a.pan)*1.5; r += o*a.pan*1.5; sq += o*0.75; sl += o*0.3; }
        // Glocken
        for (const v of this.gl) if (v.an > 0.002) { v.p += v.f*dt; if (v.p >= 1) v.p -= 1; v.q += v.f*3.5*dt; if (v.q >= 1) v.q -= 1; const o = Math.sin(pi2*v.p + 1.6*v.m*Math.sin(pi2*v.q))*v.an*0.14; v.an *= kG; v.m *= 0.99994; l += o*(1 - v.pan); r += o*v.pan; sl += o*0.9; sq += o*0.6; }
        // Melodie
        const E = this.lead; if (E.a > 0.001) { E.halt -= 1/this.T; E.v += 5.4*dt; if (E.v > 1) E.v--; E.f += (E.z - E.f)*glide*0.8; E.a += ((E.halt > 0 ? 1 : 0) - E.a)*(E.halt > 0 ? la : lr); let x = 0; for (let c = 0; c < 3; c++) { const ff = E.f*(1 + (c - 1)*0.0062 + 0.0035*Math.sin(pi2*E.v)*(E.halt < 3 ? 1 : 0.4)); E.p[c] += ff*dt; if (E.p[c] >= 1) E.p[c] -= 1; x += saw(E.p[c], ff*dt); } E.l += ll*(x - E.l); E.l2 += ll*(E.l - E.l2); const o = E.l2*E.a*0.17*G.lead*(1 - this.duck*0.35); l += o; r += o; sq += o*0.55; sl += o*0.5; }
        // Echo und Hall
        const el = this.dl[this.di], er = this.dr[this.di]; this.fl += 0.32*(el - this.fl); this.fr += 0.32*(er - this.fr); this.dl[this.di] = sq + this.fr*0.46; this.dr[this.di] = this.fl*0.46 + sq*0.25; if (++this.di >= this.dn) this.di = 0; l += el*0.62; r += er*0.62;
        const hi = sl*0.18 + 1e-20; let hl = 0, hr = 0; for (let j = 0; j < 4; j++) { const c = this.kl[j], d = this.kr[j], x = c.b[c.i], y = d.b[d.i]; hl += x; hr += y; c.l = x*0.72 + c.l*0.28; d.l = y*0.72 + d.l*0.28; c.b[c.i] = hi + c.l*0.84; d.b[d.i] = hi + d.l*0.84; if (++c.i >= c.b.length) c.i = 0; if (++d.i >= d.b.length) d.i = 0; }
        { const c = this.al, d = this.ar, x = c.b[c.i], y = d.b[d.i], u = hl + x*0.5, v = hr + y*0.5; c.b[c.i] = u; d.b[d.i] = v; hl = x - u*0.5; hr = y - v*0.5; if (++c.i >= c.b.length) c.i = 0; if (++d.i >= d.b.length) d.i = 0; } l += hl; r += hr;
        // Ausgang: nach einem Aufprall kurz dumpf, unter der Ansage leiser, weiche Spitze
        this.vol += (zv - this.vol)*kl*0.35; this.leis += (P.leise - this.leis)*kl; const q = this.lp; q[0] += lz*(l - q[0]); q[1] += lz*(r - q[1]); const v = this.vol*(1 - 0.5*this.leis)*(1 - 0.35*br); L[i] = Math.tanh(q[0]*v*1.15); R[i] = Math.tanh(q[1]*v*1.15); } }
  }
  return { Spannung, Musik, BPM };
};
