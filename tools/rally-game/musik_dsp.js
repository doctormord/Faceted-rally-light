/* Nachtrally: Spannungswert für die mitgehende Musik. Reines Rechnen ohne Browser, Vorlage auch für andere Spielfassungen.

   const { Spannung } = NR_MUSIK();

   Spannung.schritt(dt, e) -> 0..1, einmal je Bild aufrufen. Eingangswerte (alle wahlfrei):
     tempo    m/s                          quer     Querbeschleunigung in g, aus Tempo² mal Krümmung
     drift    Schwimmwinkel in Grad        rand     Abstand zum Straßenrand in m (0 = Kante)
     gefahr   0..1, was neben der Straße liegt: 0 Wiese, 0.5 Wald, 1 Mauer oder Abgrund
     bremse   0..1                         luft     true, solange alle Räder in der Luft sind
     gegner   Abstand zum Gegner in m      treffer  true in dem Bild, in dem es kracht

   Was der Wert mit der Musik macht (Tiefpass, Lautstärke, Wegtauchen beim Aufprall), steht in index.html bei MUS */
globalThis.NR_MUSIK = function () {
  const k01 = x => x < 0 ? 0 : x > 1 ? 1 : x;

  class Spannung {
    constructor() { this.wert = 0; this.ziel = 0; }
    schritt(dt, e) {
      const t = k01((e.tempo || 0)/42), nah = k01(1 - Math.max(0, e.rand ?? 9)/1.6)*(e.gefahr ?? 0.4);
      let z = 0.60*Math.pow(t, 0.85) + 0.20*k01(((e.quer || 0) - 0.25)/0.75) + 0.22*k01(((e.drift || 0) - 6)/24)*k01(t*3) + 0.22*nah*k01(t*2)
        + 0.12*k01(e.bremse || 0)*k01((t - 0.35)*2.5) + (e.luft ? 0.25 : 0) + (e.gegner != null ? 0.14*k01(1 - Math.abs(e.gegner)/30)*k01(t*3) : 0);
      this.ziel = k01(z); if (e.treffer) this.wert *= 0.35;
      this.wert += (this.ziel - this.wert)*(1 - Math.exp(-dt/(this.ziel > this.wert ? 1.3 : 4.5))); return this.wert; }
  }

  return { Spannung };
};
