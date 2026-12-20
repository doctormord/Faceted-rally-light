// Motor-Simulation für das Sound-Menü (Fahrlogik aus dem 9-Layer-Soundgenerator, ohne DOM)
function makeEngineSim() {
  const GEAR_RATIOS = [0.0, 3.05, 2.22, 1.68, 1.32, 1.06, 0.86], FINAL_DRIVE = 4.25, WHEEL_C = 1.98;
  const S = { mode: null, t: 0, msg: '', rpm: 1050, idleRpm: 1050, maxRpm: 8200, throttle: 0, brake: 0, clutch: 0, torqueLoad: 0, gear: 1,
    wheelRpm: 0, speedKmh: 0, ignitionCut: false, shiftCutTimer: 0, layout: 'INLINE4', hp: 300, gravel: 0.65, manualThr: false };
  function shift(dir) { const next = Math.max(0, Math.min(6, S.gear + dir)); if (next === S.gear) return; const up = next > S.gear && S.gear > 0; S.gear = next; if (up && S.throttle > 0.35) S.shiftCutTimer = 0.085; }
  function demo(dt) {
    S.t = (S.t + dt) % 24; const t = S.t, is2T = S.layout === 'TRABI2T', upR = is2T ? 6650 : S.maxRpm - 550, dnR = is2T ? 3600 : 4100;
    if (t < 1.8) { S.gear = 1; S.throttle = 0; S.brake = 0.6; S.msg = 'Startlinie: Leerlauf'; }
    else if (t < 9.5) { S.throttle = 1; S.brake = 0; if (S.gear === 0) S.gear = 1; if (S.rpm >= upR && S.gear < 5) shift(1); S.msg = 'Vollgas-Beschleunigung'; }
    else if (t < 13) { S.throttle = 0; S.brake = 0.85; if (S.rpm < dnR && S.gear > 2) shift(-1); S.msg = is2T ? 'Anbremsen: Schubdengeln' : 'Anbremsen: Turbo-Flutter, ALS, Runterschalten'; }
    else if (t < 15.2) { S.throttle = 0.42; S.brake = 0; S.msg = 'Kehre: Halbgas'; }
    else if (t < 21) { S.throttle = 1; S.brake = 0; if (S.rpm >= upR && S.gear < 6) shift(1); S.msg = 'Zielgerade Vollgas'; }
    else { S.throttle = 0; S.brake = 0.9; if (S.rpm < dnR && S.gear > 1) shift(-1); S.msg = 'Ausrollen bis Standgas'; }
    S.clutch = 0;
  }
  function special(dt) {
    S.t += dt; const t = S.t; S.clutch = 0;
    if (S.mode === 'trabi') { S.gear = 0; S.brake = 0.4;
      const seq = [[1.5, 0, 'Standgas'], [2.2, 0.88, 'Gasstoß 1'], [3.9, 0, 'Nachdengeln'], [4.7, 0.96, 'Gasstoß 2'], [6.4, 0, 'Nachdengeln'], [7.5, 1, 'Vollgas-Gasstoß 3'], [10, 0, 'Auslaufen']];
      const s = seq.find(x => t < x[0]); if (s) { S.throttle = s[1]; S.msg = s[2]; } else stop(); }
    else { S.brake = 0;
      if (t < 0.2) { S.gear = 1; S.wheelRpm = Math.max(S.wheelRpm, 180); S.throttle = 1; }
      else if (t < 7.5) { S.throttle = 1; if (S.rpm >= S.maxRpm - 450 && S.gear < 4) shift(1); S.msg = 'Flat-Shift unter Volllast'; }
      else if (t < 9.5) { S.throttle = 0; S.brake = 0.55; S.msg = 'Gas zu: Turbo-Flutter & ALS'; }
      else stop(); }
  }
  function stop() { S.mode = null; S.throttle = 0; S.brake = 0; S.msg = ''; }
  function start(mode, layout, maxRpm, idleRpm, hp) { S.layout = layout; S.maxRpm = maxRpm; S.idleRpm = idleRpm; S.hp = hp; S.t = 0;
    S.mode = mode === 'flat' ? (layout === 'TRABI2T' ? 'trabi' : 'flat') : mode; if (S.mode === 'demo' || S.mode === 'flat') S.gear = 1; if (S.mode === 'gas') S.gear = 0; S.rpm = Math.max(S.rpm, idleRpm); }
  function step(dt) {
    if (S.mode === 'demo') demo(dt); else if (S.mode === 'flat' || S.mode === 'trabi') special(dt);
    else if (S.mode === 'gas') { S.gear = 0; S.brake = 0.4; S.clutch = 0; S.throttle += ((S.manualThr ? 1 : 0) - S.throttle)*Math.min(1, dt*14); S.msg = S.manualThr ? 'Gasstoß im Leerlauf' : 'Leerlauf · Taste halten = Gas'; }
    if (S.shiftCutTimer > 0) S.shiftCutTimer = Math.max(0, S.shiftCutTimer - dt);
    S.ignitionCut = S.shiftCutTimer > 0 || S.rpm >= S.maxRpm - 40;
    const is2T = S.layout === 'TRABI2T', m = is2T ? 620 : 1320, ratio = GEAR_RATIOS[S.gear] || 0, tot = ratio*FINAL_DRIVE, rw = WHEEL_C/(2*Math.PI), v = S.wheelRpm/60*WHEEL_C;
    const Pw = S.hp*735.5, pk = is2T ? 6000 : 6600, rf = Math.max(0.12, Math.min(1.15, S.rpm/pk));
    const tc = is2T ? 0.48 + 0.52*Math.exp(-Math.pow((rf - 0.88)/0.42, 2)) : 0.62 + 0.38*Math.exp(-Math.pow((rf - 0.78)/0.5, 2));
    const Tq = Pw/(pk*2*Math.PI/60)*tc, eth = S.ignitionCut ? 0 : S.throttle;
    if (S.gear === 0 || S.clutch > 0.65) {
      S.rpm = Math.max(S.idleRpm, Math.min(S.maxRpm + 80, S.rpm + (eth*(is2T ? 8800 : 7200) - (1 - eth)*(is2T ? 3600 : 4200))*dt));
      S.torqueLoad = eth > 0.05 ? eth*0.45 : -0.18;
      const dec = (0.46*v*v + 140 + S.brake*(is2T ? 5800 : 11500))/m; S.wheelRpm = Math.max(0, v - dec*dt)/WHEEL_C*60;
    } else {
      const eb = is2T ? 8 + 0.0022*S.rpm : 32 + 0.0095*S.rpm, net = eth*Tq - (1 - eth)*eb, me = m*(1 + 0.0035*tot*tot), Fw = net*tot*0.88/rw;
      const grip = m*9.81*(is2T ? 0.68 : 1.12 - 0.18*S.gravel), Fd = Math.max(-grip, Math.min(grip, Fw));
      const Fn = Fd - (is2T ? 0.42 : 0.48)*v*v - (v > 0.05 ? (is2T ? 110 : 210) : 0) - S.brake*(is2T ? 6200 : 12800);
      S.wheelRpm = Math.max(0, v + Fn/me*dt)/WHEEL_C*60;
      const cr = S.wheelRpm*tot; let slip = 0; if (S.gear === 1 && cr < 3200) { const u = 1 - cr/3200; slip = u*u*(is2T ? 1150 : 1350)*eth; }
      const gs = Math.max(0, (Fw - grip*0.82)/grip)*320*S.gravel, tr = Math.max(S.idleRpm, Math.min(S.maxRpm + 70, cr + slip + gs));
      S.rpm += (tr - S.rpm)*Math.min(1, dt*16);
      S.torqueLoad = eth > 0.05 ? Math.min(1, 0.15 + eth*0.85) : S.wheelRpm > 40 ? -Math.min(1, 0.25 + 0.7*S.rpm/S.maxRpm) : -0.1;
    }
    S.speedKmh = S.wheelRpm/60*WHEEL_C*3.6;
  }
  return { S, start, stop, step };
}
