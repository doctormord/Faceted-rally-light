    function createRallyDSPEngineClass() {
      return class RallyDSPEngine {
        constructor(sampleRate) {
          this.sr = sampleRate || 48000;
          this.dt = 1.0 / this.sr;

          // Fixed default mixer gains (matching user's calibrated preset)
          this.layerGains = [1.00, 1.23, 0.95, 0.90, 0.27, 0.90, 1.13, 0.80, 0.90];
          this.layerMute = [false, false, false, false, false, false, false, false, false];
          this.layerSolo = [false, false, false, false, false, false, false, false, false];
          this.layerLevels = new Float32Array(9);

          // Target telemetry parameters
          this.target = {
            rpm: 1050.0,
            maxRpm: 8200.0,
            throttle: 0.0,
            torqueLoad: 0.0,
            gear: 1,
            wheelRpm: 0.0,
            clutch: 0.0,
            ignitionCut: false,
            gravel: 0.65,
            alsAmount: 0.75,
            cameraMode: 'COCKPIT',
            engineLayout: 'INLINE4',
            turboMode: 'SURGE',
            masterGain: 0.85
          };

          // Smoothed telemetry states
          this.smRpm = 1050.0;
          this.smThrottle = 0.0;
          this.smLoad = 0.0;
          this.smWheelRpm = 0.0;
          this.smClutch = 0.0;
          this.smGravel = 0.65;
          this.smAls = 0.75;
          this.smMaster = 0.85;

          // Drivetrain lash damped spring-mass oscillator
          this.prevLoadForLash = 0.0;
          this.lashPos = 0.0;
          this.lashVel = 0.0;

          // Turbo shaft inertia & boost state
          this.turboRpmNorm = 0.04;
          this.boostPsi = 0.0;
          this.prevThrottleForSurge = 0.0;
          this.surgeEnv = 0.0;
          this.surgeLfoPhase = 0.0;
          this.surgeRate = 18.0;
          this.surgeBpS1 = 0.0;
          this.surgeBpS2 = 0.0;
          this.turboPhase = 0.0;
          this.turboHpPrev = 0.0;
          this.turboHpOut = 0.0;

          // Fast Xorshift32 PRNG
          this.rng = 0x12345678;

          // Master 0.5-order phase accumulator & smoothly interpolated jitter
          this.phaseHalf = 0.0;
          this.prevFirePhase = 0.0;
          this.cycleAmpJitter = 1.0;
          this.cycleAmpTarget = 1.0;
          this.cyclePitchJitter = 1.0;
          this.cyclePitchTarget = 1.0;

          // Rev-limiter / Flat-shift Ignition Cut gate (ramped -> zero clicks)
          this.cutPhase = 0.0;
          this.cutGate = 1.0;
          this.prevCut = false; this.shiftDuck = 0.0; this.shiftHold = 0.0; this.bangQ = [];   // Schaltknall: geplante Schüsse [Zeit, Stärke]
          this.bangBuf = new Float32Array(Math.round(this.sr * 0.6)); this.bangIdx = 0; this.bangOut = 0.0; this.bangGain = 1.0; this.soloEnv = 0.05; this.soloG = 1.0;              // Ringpuffer für die Schüsse (Knall + Bodenreflexion + Nachhall)
          this.cutGateTarget = 1.0;

          // --- TRABANT 601 / 800 RS 2-STROKE HYBRID MODEL ---
          // 1) Independent per-cylinder crankcase scavenging & misfire state (idle & overrun)
          this.trabiCylToggle = 0;
          this.trCylCharge = [0.75, 0.28];
          this.trCylCool = [0, 1];
          this.trabiChuffEnv = 0.0;
          this.trabiChuffLp = 0.0;

          // 2) 4-voice exhaust-port blowdown pulse + hot-gas blast pool
          this.trPulses = [];
          for (let i = 0; i < 4; i++) {
            this.trPulses.push({
              active: false,
              age: 0.0,
              dur: 0.0055,
              amp: 0.0,
              cyl: 0,
              gasEnv: 0.0,
              gasDecay: 0.0045,
              gasLp: 0.0,
              gasHpPrev: 0.0,
              gasHpOut: 0.0
            });
          }
          this.trPulseCursor = 0;

          // 3) 26-ms Diffuse Sheet-Metal Muffler (Multi-Tap FIR, ZERO feedback -> hollow "Coladosen-Pöng", zero jaw harp!)
          this.trFirLen = Math.max(256, Math.ceil(this.sr * 0.032));
          this.trFirBuf = new Float32Array(this.trFirLen);
          this.trFirLpBuf = new Float32Array(this.trFirLen);
          this.trFirIdx = 0;
          this.trFirLpState = 0.0;
          // Y-manifold cylinder-specific early reflection (~1.72 ms vs ~2.04 ms -> subtle two-tone "pöng / teng")
          this.trYTapA = Math.max(6, Math.floor(this.sr * 0.00172));
          this.trYTapB = Math.max(6, Math.floor(this.sr * 0.00204));
          // 22 non-periodic diffuse reflections across 1.45 ms .. 26.95 ms (early bright tin + late hollow cavity)
          const firSpec = [
            // [delayMs, gain, useDampedLp]
            [1.45, -0.34, false], [2.21,  0.29, false], [2.97, -0.26, false], [3.81,  0.24, false],
            [4.73, -0.22, false], [5.68,  0.20, false], [6.71, -0.18, false], [7.84,  0.16, false],
            [9.06, -0.15, false], [10.37, 0.13, false],
            [11.78, -0.14, true], [13.24,  0.13, true], [14.79, -0.11, true], [16.41,  0.10, true],
            [18.12, -0.09, true], [19.89,  0.08, true], [21.74, -0.07, true], [23.58,  0.06, true],
            [25.27, -0.05, true], [26.95,  0.04, true]
          ];
          this.trFirTaps = firSpec.map(([ms, g, lp]) => ({
            d: Math.min(this.trFirLen - 2, Math.max(4, Math.floor(this.sr * ms * 0.001))),
            g,
            lp
          }));

          // 4) Broad, heavily damped (low-Q, non-ringing) tin-exhaust tonal shaping
          this.trHp1Prev = 0.0; this.trHp1Out = 0.0;
          this.trBodyS1 = 0.0;  this.trBodyS2 = 0.0;
          this.trMidS1 = 0.0;   this.trMidS2 = 0.0;
          this.trBiteS1 = 0.0;  this.trBiteS2 = 0.0;
          this.trAirLp = 0.0;
          this.trPostHpPrev = 0.0; this.trPostHpOut = 0.0;
          this.trExhHpPrev = 0.0;  this.trExhHpOut = 0.0;
          this.trFanBpS1 = 0.0; this.trFanBpS2 = 0.0;
          this.trClatterS1 = 0.0; this.trClatterS2 = 0.0;

          // Layer 2: Overrun flutter LFO
          this.overrunLfoPhase = 0.0;

          // Layer 3: Damped exhaust pipe delay (max fb 0.22, 900 Hz LPF -> NO cowbell)
          this.pipeLen = Math.max(32, Math.floor(this.sr / 112.0));
          this.pipeBuf = new Float32Array(this.pipeLen);
          this.pipeIdx = 0;
          this.pipeLp = 0.0;
          this.exhF1s1 = 0.0; this.exhF1s2 = 0.0;
          this.exhF2s1 = 0.0; this.exhF2s2 = 0.0;
          this.exhF3s1 = 0.0; this.exhF3s2 = 0.0;
          this.exhGasBpS1 = 0.0; this.exhGasBpS2 = 0.0;

          // Layer 4: 4-Voice ALS / Backfire Pool (toneless sub-punch + crack + rumble -> ZERO "pio-pio")
          this.alsVoices = [];
          for (let i = 0; i < 4; i++) {
            this.alsVoices.push({
              active: false,
              subEnv: 0.0,
              crackEnv: 0.0,
              rumbleEnv: 0.0,
              subLp1: 0.0,
              subLp2: 0.0,
              crackHpPrev: 0.0,
              crackHpOut: 0.0,
              crackLp: 0.0,
              rumbleLp: 0.0,
              subDecay: 0.032,
              crackDecay: 0.012,
              rumbleDecay: 0.075,
              gain: 1.0
            });
          }
          this.highLoadTimer = 0.0;
          this.alsCooldown = 0.0;

          // Layer 5: Cylinder-Pulsed Carbon Airbox (NO constant carpet-hiss)
          this.airPulseEnv = 0.0;
          this.airGulpEnv = 0.0;
          this.prevThrottleForGulp = 0.0;
          this.airTurbLp = 0.0;
          this.airR1s1 = 0.0; this.airR1s2 = 0.0;
          this.airR2s1 = 0.0; this.airR2s2 = 0.0;
          this.airR3s1 = 0.0; this.airR3s2 = 0.0;

          // Layer 7: Straight-Cut Dogbox Steel Grind & Body Rumble (NO alternator whine)
          this.gearMeshPhase = 0.0;
          this.gearDiffPhase = 0.0;
          this.gearPrevPhase = 0.0;
          this.gearToothRand = 1.0;
          this.gearPhaseDisp = 0.0;
          this.gearDispLp = 0.0;
          this.gearGrindLp = 0.0;
          this.gearGrindHpPrev = 0.0;
          this.gearGrindHpOut = 0.0;
          this.gearBodyS1 = 0.0; this.gearBodyS2 = 0.0;
          this.gearRattleLp = 0.0;
          this.gearCase1s1 = 0.0; this.gearCase1s2 = 0.0;
          this.gearCase2s1 = 0.0; this.gearCase2s2 = 0.0;
          this.gearOutHpPrev = 0.0; this.gearOutHpOut = 0.0;
          this.gearOutLp1 = 0.0; this.gearOutLp2 = 0.0;
          this.lastGear = 1;
          this.shiftClunkEnv = 0.0;
          this.shiftClickEnv = 0.0;
          this.shiftThudLp = 0.0;
          this.shiftClickBpS1 = 0.0; this.shiftClickBpS2 = 0.0;

          // Layer 8: Mechanical / Valvetrain (summed AFTER saturation -> zero IMD crackle)
          this.valvePhase = 0.0;
          this.valveHpPrev = 0.0;
          this.valveHpOut = 0.0;
          this.valveLp = 0.0;

          // Layer 9: Dry Broadband Gravel Ticks & Dull Underbody Thumps (NO cowbells)
          this.gravelVoices = [];
          for (let i = 0; i < 6; i++) {
            this.gravelVoices.push({
              active: false,
              env: 0.0,
              decay: 0.0025,
              isThump: false,
              panL: 0.7,
              panR: 0.7,
              lp: 0.0,
              hpPrev: 0.0,
              hpOut: 0.0,
              cutoffAlpha: 0.35
            });
          }
          this.gravelVoiceCursor = 0;

          // Sub-bus filters & formants
          this.coreLp1 = 0.0;
          this.coreLp2 = 0.0;
          this.corePostLp = 0.0;
          this.formant1s1 = 0.0; this.formant1s2 = 0.0;
          this.formant2s1 = 0.0; this.formant2s2 = 0.0;
          this.exhHpPrev = 0.0; this.exhHpOut = 0.0;
          this.exhPostLp = 0.0;

          // Camera EQ & Cabin Early Reflections
          this.camCoreLp = 0.0;
          this.camExhLp = 0.0;
          this.cabDelayLenL = Math.max(64, Math.floor(this.sr * 0.011));
          this.cabDelayLenR = Math.max(64, Math.floor(this.sr * 0.019));
          this.cabBufL = new Float32Array(this.cabDelayLenL);
          this.cabBufR = new Float32Array(this.cabDelayLenR);
          this.cabIdxL = 0;
          this.cabIdxR = 0;
          this.cabLpL = 0.0;
          this.cabLpR = 0.0;

          // Master 2-band low-end tightener (180 Hz)
          this.lowSplitL = 0.0;
          this.lowSplitR = 0.0;
          this.lowEnv = 0.0;
        }

        rand() {
          let x = this.rng;
          x ^= x << 13;
          x ^= x >>> 17;
          x ^= x << 5;
          this.rng = x >>> 0;
          return this.rng * 2.3283064365386963e-10;
        }

        randBipolar() {
          return this.rand() * 2.0 - 1.0;
        }

        bandGain(freq, cutoff) {
          if (freq >= cutoff) return 0.0;
          const fadeStart = cutoff * 0.68;
          if (freq <= fadeStart) return 1.0;
          const t = (cutoff - freq) / (cutoff - fadeStart);
          return t * t;
        }

        updateParams(p) {
          if (!p) return;
          if (p.rpm !== undefined) this.target.rpm = p.rpm;
          if (p.maxRpm !== undefined) this.target.maxRpm = p.maxRpm;
          if (p.throttle !== undefined) this.target.throttle = p.throttle;
          if (p.torqueLoad !== undefined) this.target.torqueLoad = p.torqueLoad;
          if (p.gear !== undefined) this.target.gear = p.gear;
          if (p.wheelRpm !== undefined) this.target.wheelRpm = p.wheelRpm;
          if (p.clutch !== undefined) this.target.clutch = p.clutch;
          if (p.ignitionCut !== undefined) this.target.ignitionCut = !!p.ignitionCut;
          if (p.shiftCut !== undefined) this.target.shiftCut = !!p.shiftCut;   // Schaltvorgang (unabhängig vom Begrenzer)
          if (p.gravel !== undefined) this.target.gravel = p.gravel;
          if (p.alsAmount !== undefined) this.target.alsAmount = p.alsAmount;
          if (p.cameraMode !== undefined) this.target.cameraMode = p.cameraMode;
          if (p.engineLayout !== undefined) this.target.engineLayout = p.engineLayout;
          if (p.turboMode !== undefined) this.target.turboMode = p.turboMode;
          if (p.masterGain !== undefined) this.target.masterGain = p.masterGain;
          if (p.layerGains) {
            for (let i = 0; i < 9; i++) this.layerGains[i] = p.layerGains[i];
          }
          if (p.layerMute) {
            for (let i = 0; i < 9; i++) this.layerMute[i] = !!p.layerMute[i];
          }
          if (p.layerSolo) {
            for (let i = 0; i < 9; i++) this.layerSolo[i] = !!p.layerSolo[i];
          }
        }

        renderBang(amp) {
          // Ein Schuss: Druckstoß (N-Welle) + breitbandiger Knall + kurzer tiefer Schlag ohne Tonhöhenverlauf,
          // Bodenreflexion nach 5–9 ms, kurzer heller Nachhall draußen. In den Ringpuffer addiert.
          const sr = this.sr, buf = this.bangBuf, n = buf.length;
          const tCrack = 0.0025 + 0.002 * this.rand(), tN = 0.0012 + 0.0006 * this.rand();
          const fTh = 58.0 + 30.0 * this.rand(), tTh = 0.014 + 0.008 * this.rand();
          const refl = Math.round(sr * (0.005 + 0.004 * this.rand())), rG = 0.4 + 0.15 * this.rand();
          const len = Math.round(sr * 0.22); let lp = 0.0, tail = 0.0;
          const lpA = 1.0 - Math.exp(-6.2832 * (6500.0 + 2500.0 * this.rand()) / sr), tailA = 1.0 - Math.exp(-6.2832 * 2200.0 / sr);
          const tmp = new Float32Array(len);
          for (let i = 0; i < len; i++) {
            const t = i / sr;
            const nWave = (t < 3 * tN ? Math.exp(-t / tN) - 0.85 * Math.exp(-t / (2.2 * tN)) * (t > tN ? 1 : t / tN) : 0.0) * 2.2;
            lp += (this.randBipolar() - lp) * lpA;
            const crack = lp * Math.exp(-t / tCrack) * 2.6;
            const thump = Math.sin(6.2832 * fTh * t) * Math.exp(-t / tTh) * Math.min(1.0, t / 0.0008) * 1.1;
            tail += (this.randBipolar() - tail) * tailA;
            const amb = tail * 0.13 * Math.exp(-t / 0.07) * Math.min(1.0, t / 0.004);
            tmp[i] = (nWave + crack + thump + amb) * amp;
          }
          for (let i = 0; i < len; i++) {
            const v = tmp[i] + (i >= refl ? tmp[i - refl] * rG : 0.0);
            buf[(this.bangIdx + i) % n] += v;
          }
        }

        triggerAlsVoice(intensity, isHardCrack) {
          let v = this.alsVoices[0];
          for (let i = 0; i < this.alsVoices.length; i++) {
            if (!this.alsVoices[i].active) {
              v = this.alsVoices[i];
              break;
            }
          }
          v.active = true;
          v.subEnv = (0.75 + 0.45 * this.rand()) * intensity;
          v.crackEnv = (isHardCrack ? 1.15 : 0.72) * (0.75 + 0.45 * this.rand()) * intensity;
          v.rumbleEnv = (0.55 + 0.35 * this.rand()) * intensity;
          v.subDecay = 0.022 + 0.018 * this.rand();
          v.crackDecay = isHardCrack ? (0.008 + 0.009 * this.rand()) : (0.012 + 0.012 * this.rand());
          v.rumbleDecay = 0.055 + 0.045 * this.rand();
          v.gain = 0.85 + 0.30 * this.rand();

          // ALS Anti-Lag feedback keeps turbo spooled on overrun/shift
          this.turboRpmNorm = Math.min(1.0, this.turboRpmNorm + 0.065 * intensity);
        }

        triggerGravelTick(intensity) {
          const v = this.gravelVoices[this.gravelVoiceCursor];
          this.gravelVoiceCursor = (this.gravelVoiceCursor + 1) % this.gravelVoices.length;
          v.active = true;
          const isThump = this.rand() < 0.24;
          v.isThump = isThump;
          v.env = (isThump ? 0.55 : 0.70) * (0.45 + 0.75 * this.rand()) * intensity;
          v.decay = isThump ? (0.008 + 0.009 * this.rand()) : (0.0014 + 0.0024 * this.rand());
          const pan = this.rand();
          v.panL = Math.cos(pan * Math.PI * 0.5);
          v.panR = Math.sin(pan * Math.PI * 0.5);
          const cf = isThump ? (180.0 + 180.0 * this.rand()) : (2400.0 + 3800.0 * this.rand());
          v.cutoffAlpha = 1.0 - Math.exp(-6.28318530718 * cf * this.dt);
        }

        triggerTrabiPulse(strength, dur, cyl, isIdleOrCoast) {
          const p = this.trPulses[this.trPulseCursor];
          this.trPulseCursor = (this.trPulseCursor + 1) % this.trPulses.length;
          p.active = true;
          p.age = 0.0;
          p.dur = dur * (0.94 + 0.12 * this.rand());
          p.amp = strength;
          p.cyl = cyl;
          p.gasEnv = strength * (isIdleOrCoast ? 0.82 : 0.52);
          p.gasDecay = isIdleOrCoast ? (0.0042 + 0.0026 * this.rand()) : Math.max(0.0018, dur * 0.95);
        }

        processBlock(outL, outR, outBang) {   // outBang (optional): eigener Ausgang für Schaltknall/ALS-Schüsse, am Master-Kompressor vorbei
          const len = outL.length;
          const dt = this.dt;
          const twoPi = 6.28318530718;

          const layout = this.target.engineLayout;
          const is2T = layout === 'TRABI2T';
          const cam = this.target.cameraMode;
          const maxRpm = this.target.maxRpm || 8200.0;
          const gear = this.target.gear | 0;

          // Detect gear change -> trigger dry mechanical dogbox shift clunk
          if (gear !== this.lastGear) {
            this.lastGear = gear;
            this.shiftClunkEnv = 1.0;
            this.shiftClickEnv = 0.85;
          }

          // Compute effective solo/mute layer gains once per block
          let anySolo = false;
          for (let i = 0; i < 9; i++) {
            if (this.layerSolo[i]) { anySolo = true; break; }
          }
          const effGain = new Float32Array(9);
          for (let i = 0; i < 9; i++) {
            if (this.layerMute[i]) {
              effGain[i] = 0.0;
            } else if (anySolo && !this.layerSolo[i]) {
              effGain[i] = 0.0;
            } else {
              effGain[i] = this.layerGains[i];
            }
          }

          // Gear ratios & straight-cut tooth counts (realistic Sadev WRC ratios)
          const gearRatios = [0.0, 3.05, 2.22, 1.68, 1.32, 1.06, 0.86];
          const gearTeeth  = [0,   12,   13,   14,   15,   16,   17];
          const gearWhineWt = [0.0, 1.00, 0.92, 0.82, 0.72, 0.62, 0.54];
          const activeRatio = (gear >= 1 && gear <= 6) ? gearRatios[gear] : 0.0;
          const activeTeeth = (gear >= 1 && gear <= 6) ? gearTeeth[gear] : 0;
          const activeWt    = (gear >= 1 && gear <= 6) ? gearWhineWt[gear] : 0.0;

          // Firing multiplier on 0.5-order phase (4T: cylinders; 2T twin: 2 fires/rev = 4 per 2 revs)
          const fireMult = is2T ? 4.0 : (layout === 'INLINE5' ? 5.0 : 4.0);
          const harmCutoff = Math.min(this.sr * 0.38, is2T ? 11200.0 : 7800.0);

          // Smoothing & DSP filter coefficients (precomputed per block)
          const smFast = 1.0 - Math.exp(-dt / 0.012);
          const smMed  = 1.0 - Math.exp(-dt / 0.024);
          const jitterSmooth = 1.0 - Math.exp(-dt / 0.014);
          const cutSmooth    = 1.0 - Math.exp(-dt / 0.0025);

          const postSatAlpha = 1.0 - Math.exp(-twoPi * (is2T ? 10500.0 : 7600.0) * dt);
          const exhPostAlpha = 1.0 - Math.exp(-twoPi * 6800.0 * dt);
          const pipeLpAlpha  = 1.0 - Math.exp(-twoPi * 900.0 * dt);
          const subNoiseAlpha = 1.0 - Math.exp(-twoPi * 145.0 * dt);
          const crackHpAlpha  = 1.0 / (1.0 + twoPi * 900.0 * dt);
          const crackLpAlpha  = 1.0 - Math.exp(-twoPi * 5200.0 * dt);
          const rumbleLpAlpha = 1.0 - Math.exp(-twoPi * 380.0 * dt);

          // Warm low-Q 4T exhaust formants (145 Hz, 540 Hz, 2100 Hz)
          const exhF1 = Math.min(0.65, 2.0 * Math.sin(Math.PI * 145.0 * dt));
          const exhF2 = Math.min(0.65, 2.0 * Math.sin(Math.PI * 540.0 * dt));
          const exhF3 = Math.min(0.65, 2.0 * Math.sin(Math.PI * 2100.0 * dt));

          // Engine body static formants (240 Hz & 880 Hz)
          const fm1f = Math.min(0.65, 2.0 * Math.sin(Math.PI * 240.0 * dt));
          const fm2f = Math.min(0.65, 2.0 * Math.sin(Math.PI * 880.0 * dt));

          // Carbon Airbox Helmholtz formants (195 Hz, 430 Hz, 920 Hz)
          const airR1f = Math.min(0.65, 2.0 * Math.sin(Math.PI * 195.0 * dt));
          const airR2f = Math.min(0.65, 2.0 * Math.sin(Math.PI * 430.0 * dt));
          const airR3f = Math.min(0.65, 2.0 * Math.sin(Math.PI * 920.0 * dt));
          const airTurbAlpha = 1.0 - Math.exp(-twoPi * 1250.0 * dt);

          // Straight-cut dogbox filters
          const gearDispAlpha = 1.0 - Math.exp(-twoPi * 260.0 * dt);
          const gearGrindLpAlpha = 1.0 - Math.exp(-twoPi * 2450.0 * dt);
          const gearGrindHpAlpha = 1.0 / (1.0 + twoPi * 260.0 * dt);
          const gearBodyF = Math.min(0.65, 2.0 * Math.sin(Math.PI * 290.0 * dt));
          const gearCase1F = Math.min(0.65, 2.0 * Math.sin(Math.PI * 760.0 * dt));
          const gearCase2F = Math.min(0.65, 2.0 * Math.sin(Math.PI * 1480.0 * dt));
          const gearOutHpAlpha = 1.0 / (1.0 + twoPi * 145.0 * dt);
          const gearOutLpAlpha = 1.0 - Math.exp(-twoPi * 2150.0 * dt);
          const gearRattleAlpha = 1.0 - Math.exp(-twoPi * 950.0 * dt);
          const shiftThudAlpha = 1.0 - Math.exp(-twoPi * 165.0 * dt);
          const shiftClickF = Math.min(0.65, 2.0 * Math.sin(Math.PI * 1550.0 * dt));

          // Turbo & Valve HPF/LPF
          const turboHpAlpha = 1.0 / (1.0 + twoPi * 1800.0 * dt);
          const valveHpAlpha = 1.0 / (1.0 + twoPi * 3100.0 * dt);
          const valveLpAlpha = 1.0 - Math.exp(-twoPi * 7400.0 * dt);
          const exhHpAlpha   = 1.0 / (1.0 + twoPi * 55.0 * dt);
          const lowSplitAlpha = 1.0 - Math.exp(-twoPi * 180.0 * dt);
          const lowAtkAlpha   = 1.0 - Math.exp(-dt / 0.008);
          const lowRelAlpha   = 1.0 - Math.exp(-dt / 0.060);
          const cabLpAlpha    = 1.0 - Math.exp(-twoPi * 2600.0 * dt);
          const gravelHpAlpha = 1.0 / (1.0 + twoPi * 1200.0 * dt);

          // Camera cockpit LPF (2T Duroplast body lets bright 2-stroke resonance through up to 5.8 kHz)
          const camCoreAlpha = 1.0 - Math.exp(-twoPi * (is2T ? 5800.0 : 3100.0) * dt);
          const camExhAlpha  = 1.0 - Math.exp(-twoPi * (is2T ? 5600.0 : 2700.0) * dt);

          // Broad, low-Q (non-ringing) Trabant thin-metal exhaust & 26ms FIR coefficients
          const trGasLpAlpha  = 1.0 - Math.exp(-twoPi * 4200.0 * dt);
          const trGasHpAlpha  = 1.0 / (1.0 + twoPi * 340.0 * dt);
          const trFirLpAlpha  = 1.0 - Math.exp(-twoPi * 1350.0 * dt);
          const trHpAlpha     = 1.0 / (1.0 + twoPi * 140.0 * dt);
          const trPostHpAlpha = 1.0 / (1.0 + twoPi * 135.0 * dt);
          const trExhHpAlpha  = 1.0 / (1.0 + twoPi * 320.0 * dt);
          const trBodyF       = Math.min(0.65, 2.0 * Math.sin(Math.PI * 235.0 * dt));
          const trMidF        = Math.min(0.65, 2.0 * Math.sin(Math.PI * 690.0 * dt));
          const trBiteF       = Math.min(0.65, 2.0 * Math.sin(Math.PI * 1950.0 * dt));
          const trAirLpAlpha  = 1.0 - Math.exp(-twoPi * 6400.0 * dt);
          const trChuffAlpha  = 1.0 - Math.exp(-twoPi * 520.0 * dt);
          const trClatterF    = Math.min(0.65, 2.0 * Math.sin(Math.PI * 2900.0 * dt));
          const trFirLen      = this.trFirLen;
          const trFirTaps     = this.trFirTaps;
          const trTapCount    = trFirTaps.length;

          // Peak meters for UI
          const peaks = new Float32Array(9);

          for (let n = 0; n < len; n++) {
            // 1. Parameter smoothing
            this.smRpm      += (this.target.rpm - this.smRpm) * smFast;
            this.smThrottle += (this.target.throttle - this.smThrottle) * smFast;
            this.smLoad     += (this.target.torqueLoad - this.smLoad) * smMed;
            this.smWheelRpm += (this.target.wheelRpm - this.smWheelRpm) * smFast;
            this.smClutch   += (this.target.clutch - this.smClutch) * smFast;
            this.smGravel   += (this.target.gravel - this.smGravel) * smMed;
            this.smAls      += (this.target.alsAmount - this.smAls) * smMed;
            this.smMaster   += (this.target.masterGain - this.smMaster) * smMed;

            // 2. Drivetrain Lash (11 Hz damped spring-mass excited by load step)
            const dLoad = (this.smLoad - this.prevLoadForLash) / dt;
            this.prevLoadForLash = this.smLoad;
            const omegaLash = twoPi * 11.0;
            const lashForce = (this.smClutch < 0.5 && gear > 0) ? Math.max(-14.0, Math.min(14.0, dLoad)) * 18.0 : 0.0;
            const lashAcc = lashForce - (omegaLash * omegaLash) * this.lashPos - (2.0 * 0.28 * omegaLash) * this.lashVel;
            this.lashVel += lashAcc * dt;
            this.lashPos += this.lashVel * dt;
            const lashRpm = Math.max(-165.0, Math.min(165.0, this.lashPos));

            const effectiveRpm = Math.max(600.0, this.smRpm + lashRpm);
            const rpmNorm = Math.max(0.0, Math.min(1.15, effectiveRpm / maxRpm));

            // 3. Turbo Shaft Inertia & Compressor Surge (4T only; 2T is naturally aspirated)
            if (is2T) {
              this.turboRpmNorm *= Math.exp(-dt / 0.15);
              this.boostPsi = 0.0;
              this.surgeEnv = 0.0;
            } else {
              const exhaustEnergy = Math.min(1.0, rpmNorm * (0.24 + 0.76 * this.smThrottle));
              const tauTurbo = exhaustEnergy > this.turboRpmNorm ? 0.34 : 0.62;
              this.turboRpmNorm += (exhaustEnergy - this.turboRpmNorm) * (dt / tauTurbo);
              this.boostPsi = Math.pow(Math.max(0.0, this.turboRpmNorm), 1.8) * 2.2;

              // Detect sharp throttle lift -> trigger Rally Flutter / BOV
              const dThr = (this.smThrottle - this.prevThrottleForSurge) / dt;
              this.prevThrottleForSurge = this.smThrottle;
              if (dThr < -3.2 && this.boostPsi > 0.45 && this.surgeEnv < 0.25) {
                this.surgeEnv = Math.min(1.0, this.boostPsi / 1.7);
                this.surgeRate = 19.5 + 3.0 * this.rand();
                this.surgeLfoPhase = 0.0;
              }
              if (this.surgeEnv > 0.002) {
                this.turboRpmNorm = Math.max(0.05, this.turboRpmNorm - 0.65 * dt);
              }
            }

            // Detect rapid throttle stab -> Carbon Airbox gulp ("BWOAP!")
            const dThrGulp = (this.smThrottle - this.prevThrottleForGulp) / dt;
            this.prevThrottleForGulp = this.smThrottle;
            if (dThrGulp > 2.2) {
              this.airGulpEnv = Math.min(1.0, this.airGulpEnv + dThrGulp * 0.025);
            }
            this.airGulpEnv *= Math.exp(-dt / 0.075);

            // Track recent high load for overrun ALS pops
            if (this.smThrottle > 0.48 && effectiveRpm > 3400.0) {
              this.highLoadTimer = 1.65;
            } else if (this.highLoadTimer > 0.0) {
              this.highLoadTimer = Math.max(0.0, this.highLoadTimer - dt);
            }
            if (this.alsCooldown > 0.0) {
              this.alsCooldown = Math.max(0.0, this.alsCooldown - dt);
            }

            // 4. Master 0.5-order phase accumulator (preserves exact order phase coherence)
            const fHalf = (effectiveRpm / 120.0) * this.cyclePitchJitter;
            const fCrank = fHalf * 2.0;
            this.phaseHalf += fHalf * dt;
            if (this.phaseHalf >= 1.0) this.phaseHalf -= 1.0;

            const firePhase = (this.phaseHalf * fireMult) % 1.0;
            const wrapped = firePhase < this.prevFirePhase;
            this.prevFirePhase = firePhase;

            // Authentic 2-stroke per-cylinder crankcase scavenging accumulator (idle & overrun):
            // Each cylinder builds fresh mixture independently and only fires at its real TDC
            // once exhaust-gas dilution clears -> genuine irregular "pöng… deng-deng… teng"
            if (is2T && this.smThrottle < 0.16) {
              const isIdleBand = effectiveRpm < 1350.0;
              const perCylRate = isIdleBand
                ? (4.4 + 0.9 * Math.max(0.0, (effectiveRpm - 650.0) / 700.0))
                : (3.2 + 2.4 * rpmNorm); // Lean coast-down pops on deceleration
              const crack = Math.max(0.0, (this.smThrottle - 0.03) / 0.13);
              const chargeInc = (perCylRate + crack * crack * 38.0) * dt;
              this.trCylCharge[0] = Math.min(1.65, this.trCylCharge[0] + chargeInc * 1.03);
              this.trCylCharge[1] = Math.min(1.65, this.trCylCharge[1] + chargeInc * 0.97);
            }

            if (wrapped) {
              this.cycleAmpTarget = 0.955 + this.rand() * 0.09;
              this.cyclePitchTarget = 0.9975 + this.rand() * 0.005;
              this.airPulseEnv = 0.85 + 0.30 * this.rand();

              if (is2T) {
                this.trabiCylToggle ^= 1;
                const cyl = this.trabiCylToggle;
                const fFire2T = fCrank * 2.0; // 2-stroke twin = 2 firings per crank rev
                const portDur = Math.max(0.0017, Math.min(0.0058, 0.42 / Math.max(20.0, fFire2T)));
                const cylBal = cyl ? 1.0 : 0.89;

                if (this.smThrottle >= 0.16) {
                  // Under load: 100% TDC ignition -> crisp attack fused with singing 2T harmonic pipe
                  this.trCylCharge[cyl] = 1.0;
                  this.trCylCool[cyl] = 0;
                  const str = cylBal * (0.65 + 0.45 * this.smThrottle) * (0.94 + 0.12 * this.rand());
                  this.triggerTrabiPulse(str, portDur, cyl, false);
                } else {
                  // Idle & Overrun: genuine per-cylinder scavenging misfire (4-/6-/8-stroking)
                  if (this.trCylCool[cyl] > 0) {
                    this.trCylCool[cyl]--;
                    this.trabiChuffEnv = 0.08 + 0.06 * this.rand();
                  } else if (this.trCylCharge[cyl] >= (0.86 + 0.28 * this.rand())) {
                    const chargeLevel = this.trCylCharge[cyl];
                    const str = cylBal * (0.76 + 0.34 * Math.min(1.35, chargeLevel)) * (0.90 + 0.20 * this.rand());
                    // Consume charge; occasionally leave partial charge for quick double-pop
                    const burnCost = this.rand() < 0.24 ? (0.58 + 0.16 * this.rand()) : (0.94 + 0.28 * this.rand());
                    this.trCylCharge[cyl] = Math.max(0.0, chargeLevel - burnCost);
                    // Exhaust residual dilution forces 1-2 skipped cycles on this cylinder while other cyl can still fire
                    this.trCylCool[cyl] = this.rand() < 0.26 ? 0 : (effectiveRpm < 1350.0 ? 1 : 2);
                    const idleDur = effectiveRpm < 1350.0 ? 0.0054 : Math.max(0.0030, portDur * 1.15);
                    this.triggerTrabiPulse(str, idleDur, cyl, true);
                  } else {
                    // Skipped stroke: faint crankcase air puff
                    this.trabiChuffEnv = 0.08 + 0.06 * this.rand();
                  }
                }
              }
            }

            this.cycleAmpJitter += (this.cycleAmpTarget - this.cycleAmpJitter) * jitterSmooth;
            this.cyclePitchJitter += (this.cyclePitchTarget - this.cyclePitchJitter) * jitterSmooth;

            // Ignition Cut / Rev-Limiter stuttering (18-22 Hz, smoothly ramped)
            const inCut = (this.target.ignitionCut && !this.target.shiftCut) || effectiveRpm >= (maxRpm - 35.0);   // beim Schalten kein 19-Hz-Stottern (klang als „brrt“)
            // Schaltknall: Beginn einer Zündunterbrechung unterhalb des Begrenzers = Hochschalten unter Last.
            // Sofort ein harter Knall, danach 1–3 Nachknaller in 25–70 ms Abstand (nicht beim Zweitakter).
            const hasShift = this.target.shiftCut !== undefined;
            const cutNow = hasShift ? this.target.shiftCut : this.target.ignitionCut;
            const shiftCutEdge = cutNow && !this.prevCut && (hasShift || effectiveRpm < maxRpm - 150.0);
            this.prevCut = cutNow;
            if (!is2T) {
              if (shiftCutEdge) {
                // „Peng … peng“: 1 harter Schuss nach 5–10 ms, meist ein zweiter nach 90–220 ms, selten ein dritter
                this.shiftDuck = 1.0; this.shiftHold = 0.045 + 0.02 * this.rand();
                const big = 0.9 + 0.25 * this.smAls;
                this.bangQ.push([0.005 + 0.005 * this.rand(), big * (0.9 + 0.2 * this.rand())]);
                if (this.rand() < 0.75) {
                  const t2 = 0.09 + 0.13 * this.rand(); this.bangQ.push([t2, big * (0.55 + 0.35 * this.rand())]);
                  if (this.rand() < 0.2) this.bangQ.push([t2 + 0.08 + 0.12 * this.rand(), big * (0.35 + 0.3 * this.rand())]);
                }
              }
              for (let q = this.bangQ.length - 1; q >= 0; q--) {
                const b = this.bangQ[q]; b[0] -= dt;
                if (b[0] <= 0.0) { this.renderBang(b[1]); this.bangQ.splice(q, 1); this.shiftDuck = Math.max(this.shiftDuck, 0.85); this.shiftHold = Math.max(this.shiftHold, 0.025); }
              }
            }
            if (inCut) {
              this.cutPhase += (19.0 + this.rand() * 3.0) * dt;
              if (this.cutPhase >= 1.0) {
                this.cutPhase -= 1.0;
                this.cutGateTarget = this.rand() < 0.55 ? 0.08 : 1.0;
                if (!is2T && this.cutGateTarget < 0.2 && this.smAls > 0.08 && this.rand() < (0.45 + 0.45 * this.smAls)) {
                  this.triggerAlsVoice(0.85 * this.smAls, true);
                }
              }
            } else {
              this.cutGateTarget = 1.0;
            }
            this.cutGate += (this.cutGateTarget - this.cutGate) * cutSmooth;
            if (this.shiftHold > 0.0) this.shiftHold -= dt; else this.shiftDuck *= Math.exp(-dt / 0.045);
            const duckK = 1.0 - 0.82 * this.shiftDuck;

            const p = this.phaseHalf * twoPi;
            const white = this.randBipolar();

            // Band-limited engine order harmonics with natural phase dispersion
            const s05 = Math.sin(p);
            const s10 = Math.sin(p * 2.0);
            const s15 = Math.sin(p * 3.0 + 0.42);
            const s20 = Math.sin(p * 4.0 + 0.18);
            const s25 = Math.sin(p * 5.0 + 0.95);
            const s30 = Math.sin(p * 6.0 + 1.35) * this.bandGain(fCrank * 3.0, harmCutoff);
            const s40 = Math.sin(p * 8.0 + 0.72) * this.bandGain(fCrank * 4.0, harmCutoff);
            const s50 = Math.sin(p * 10.0 + 1.15) * this.bandGain(fCrank * 5.0, harmCutoff);
            const s60 = Math.sin(p * 12.0 + 2.05) * this.bandGain(fCrank * 6.0, harmCutoff);
            const s70 = Math.sin(p * 14.0 + 1.48) * this.bandGain(fCrank * 7.0, harmCutoff);
            const s75 = Math.sin(p * 15.0 + 1.65) * this.bandGain(fCrank * 7.5, harmCutoff);
            const s80 = Math.sin(p * 16.0 + 2.55) * this.bandGain(fCrank * 8.0, harmCutoff);
            const s100 = Math.sin(p * 20.0 + 1.88) * this.bandGain(fCrank * 10.0, harmCutoff);
            const s120 = Math.sin(p * 24.0 + 2.32) * this.bandGain(fCrank * 12.0, harmCutoff);
            const s140 = Math.sin(p * 28.0 + 0.64) * this.bandGain(fCrank * 14.0, harmCutoff);

            // Load Crossfade (-1..+1 -> smoothstep 0..1, equal-power)
            const load01 = Math.max(0.0, Math.min(1.0, (this.smLoad + 1.0) * 0.5));
            const smoothLoad = load01 * load01 * (3.0 - 2.0 * load01);
            const onLoadGain = Math.sqrt(smoothLoad);
            const offLoadGain = Math.sqrt(1.0 - smoothLoad);

            // ===================================================================
            // LAYER 1: COMBUSTION CORE (ON-LOAD)
            // ===================================================================
            const hiHarm = 0.32 + 0.68 * Math.min(1.0, rpmNorm * 1.18) * (0.40 + 0.60 * this.smThrottle);
            let combRaw = 0.0;
            let trabiChamberOut = 0.0;

            if (is2T) {
              const fFire2T = fCrank * 2.0;
              const loadDrive = Math.min(1.0, Math.max(0.0, (this.smThrottle - 0.06) / 0.34)) * (0.42 + 0.58 * Math.min(1.0, rpmNorm * 1.18));
              const pipeReso = Math.max(0.0, Math.min(1.0, (effectiveRpm - 2700.0) / 3400.0)) * Math.pow(this.smThrottle, 0.55);
              const offMask = Math.max(0.0, 1.0 - this.smThrottle * 6.5);

              // 1) Discrete exhaust-port blowdown pulses (dominant at idle & overrun, crisp attack under load)
              let pulseSum = 0.0;
              let lastCyl = this.trabiCylToggle;
              for (let i = 0; i < this.trPulses.length; i++) {
                const pv = this.trPulses[i];
                if (!pv.active) continue;
                lastCyl = pv.cyl;

                let wave = 0.0;
                if (pv.age < pv.dur) {
                  const u = pv.age / pv.dur;
                  // Steep blowdown dome + slight rarefaction dip (zero sine-chirp!)
                  const dome = Math.pow(Math.sin(Math.pow(u, 0.48) * Math.PI), 1.28);
                  const dip = u > 0.54 ? -0.24 * Math.sin(((u - 0.54) / 0.46) * Math.PI) : 0.0;
                  wave = (dome + dip) * pv.amp * 1.18;
                  pv.age += dt;
                }

                // Short hot-gas blast (340 - 4200 Hz) gated strictly to exhaust port opening
                let gas = 0.0;
                if (pv.gasEnv > 0.002) {
                  const wn = this.randBipolar();
                  pv.gasLp += (wn - pv.gasLp) * trGasLpAlpha;
                  pv.gasHpOut = trGasHpAlpha * (pv.gasHpOut + pv.gasLp - pv.gasHpPrev);
                  pv.gasHpPrev = pv.gasLp;
                  gas = pv.gasHpOut * pv.gasEnv * 0.88;
                  pv.gasEnv *= Math.exp(-dt / pv.gasDecay);
                }

                pulseSum += wave + gas;
                if (pv.age >= pv.dur && pv.gasEnv <= 0.002) {
                  pv.active = false;
                }
              }

              // Subtle dry crankcase breath on skipped idle strokes
              let chuffSig = 0.0;
              if (this.trabiChuffEnv > 0.002) {
                this.trabiChuffLp += (white - this.trabiChuffLp) * trChuffAlpha;
                chuffSig = this.trabiChuffLp * this.trabiChuffEnv * 0.05 * offMask;
                this.trabiChuffEnv *= Math.exp(-dt / 0.010);
              }

              // 2) Restored Trabant 800 RS Rally "On-the-Pipe" singing 2T harmonic wave under load
              let scream2T = 0.0;
              if (loadDrive > 0.001) {
                const p2T = p * 4.0; // Exact 2-stroke twin firing phase (2 fires/crank rev)
                const saw2T =
                  0.92 * Math.sin(p2T) +
                  0.68 * Math.sin(p2T * 2.0) * this.bandGain(fFire2T * 2.0, harmCutoff) +
                  0.50 * Math.sin(p2T * 3.0) * this.bandGain(fFire2T * 3.0, harmCutoff) +
                  0.36 * Math.sin(p2T * 4.0) * this.bandGain(fFire2T * 4.0, harmCutoff) +
                  0.26 * Math.sin(p2T * 5.0) * this.bandGain(fFire2T * 5.0, harmCutoff) +
                  0.17 * Math.sin(p2T * 6.0) * this.bandGain(fFire2T * 6.0, harmCutoff) +
                  0.11 * Math.sin(p2T * 7.0) * this.bandGain(fFire2T * 7.0, harmCutoff);
                // 2-cylinder Y-manifold odd-order growl (distinguishes Trabant twin from 1-cyl moped)
                const yTwin = 0.22 * s10 + 0.16 * s30 + 0.10 * s50;
                const rawPipe = (saw2T * (0.58 + 0.34 * pipeReso) + yTwin * 0.45) * (0.85 + 0.50 * this.smThrottle);
                scream2T = Math.tanh(rawPipe * (1.25 + 0.65 * pipeReso) + 0.22 * rawPipe * rawPipe);
              }

              // Seamless pre-muffler excitation (idle/overrun pulses -> full-load singing 800 RS pipe)
              const preMuffler = pulseSum * (1.0 - 0.58 * loadDrive) + scream2T * loadDrive * 1.12;

              // 3) 26-ms Diffuse Sheet-Metal Muffler (Multi-Tap FIR, ZERO feedback -> hollow "Coladosen-Pöng"!)
              this.trFirBuf[this.trFirIdx] = preMuffler;
              this.trFirLpState += (preMuffler - this.trFirLpState) * trFirLpAlpha;
              this.trFirLpBuf[this.trFirIdx] = this.trFirLpState;

              // Cylinder-specific Y-manifold early reflection
              let yIdx = this.trFirIdx - (lastCyl ? this.trYTapA : this.trYTapB);
              if (yIdx < 0) yIdx += trFirLen;
              let firSum = -0.32 * this.trFirBuf[yIdx];

              // 20 non-periodic diffuse reflections (1.45 ms .. 26.95 ms)
              for (let k = 0; k < trTapCount; k++) {
                const tap = trFirTaps[k];
                let ri = this.trFirIdx - tap.d;
                if (ri < 0) ri += trFirLen;
                firSum += (tap.lp ? this.trFirLpBuf[ri] : this.trFirBuf[ri]) * tap.g;
              }

              this.trFirIdx++;
              if (this.trFirIdx >= trFirLen) this.trFirIdx = 0;

              // Full hollow 26-ms sheet-metal box at idle/overrun; tighter under high-RPM WOT scream
              const firWet = 0.86 - 0.34 * loadDrive;
              const mufflerOut = preMuffler * 0.72 + firSum * firWet;

              // 4) Asymmetric brassy tin-exhaust steepening
              const hornIn = mufflerOut * (1.12 + 0.58 * this.smThrottle + 0.38 * pipeReso);
              const brassy = Math.tanh(hornIn + 0.22 * hornIn * hornIn);

              // 5) Broad, heavily damped (low-Q, non-ringing) tin-can & pre-muffler tone shaping
              this.trHp1Out = trHpAlpha * (this.trHp1Out + brassy - this.trHp1Prev);
              this.trHp1Prev = brassy;
              const hpSig = this.trHp1Out;

              // Hollow pre-muffler chamber body @ 235 Hz (damping = 0.95 -> Q ~ 1.05, warm hollow Pöng, zero boom)
              const tbdHp = hpSig - this.trBodyS2 - 0.95 * this.trBodyS1;
              this.trBodyS1 += trBodyF * tbdHp; this.trBodyS2 += trBodyF * this.trBodyS1;

              // Nasal 2T horn body @ 690 Hz (damping = 0.88 -> Q ~ 1.14)
              const tmHp = hpSig - this.trMidS2 - 0.88 * this.trMidS1;
              this.trMidS1 += trMidF * tmHp; this.trMidS2 += trMidF * this.trMidS1;

              // Thin-metal Coladose bite @ 1950 Hz (damping = 0.85 -> Q ~ 1.18)
              const tbHp = hpSig - this.trBiteS2 - 0.85 * this.trBiteS1;
              this.trBiteS1 += trBiteF * tbHp; this.trBiteS2 += trBiteF * this.trBiteS1;

              const shaped2T = hpSig * 0.56 +
                               this.trBodyS1 * (0.42 - 0.14 * loadDrive) +
                               this.trMidS1 * (0.46 + 0.28 * pipeReso) +
                               this.trBiteS1 * (0.34 + 0.36 * pipeReso) +
                               chuffSig;

              this.trAirLp += (shaped2T - this.trAirLp) * trAirLpAlpha;
              trabiChamberOut = Math.tanh(this.trAirLp * 1.16) * 1.08;
              combRaw = trabiChamberOut;
            } else if (layout === 'INLINE5') {
              combRaw = 0.24 * s05 + 0.20 * s10 + 0.42 * s15 + 0.30 * s20 + 0.92 * s25 +
                        (0.48 * s50 + 0.20 * s75) * hiHarm;
            } else if (layout === 'BOXER4') {
              const b15 = Math.sin(p * 3.0 + 0.85);
              const b20 = Math.sin(p * 4.0 + 0.35);
              combRaw = 0.24 * s05 + 0.80 * s10 + 0.58 * b15 + 0.82 * b20 +
                        (0.24 * s30 + 0.42 * s40 + 0.16 * s60) * hiHarm;
            } else {
              combRaw = 0.18 * s05 + 0.38 * s10 + 0.24 * s15 + 0.96 * s20 + 0.22 * s25 +
                        (0.28 * s30 + 0.48 * s40 + 0.24 * s60 + 0.10 * s80) * hiHarm;
            }

            const l1Out = combRaw * 0.42 * this.cycleAmpJitter * this.cutGate * onLoadGain * effGain[0];

            // ===================================================================
            // LAYER 2: OVERRUN / ENGINE BRAKING (OFF-LOAD)
            // ===================================================================
            this.overrunLfoPhase += (13.0 + 5.0 * rpmNorm) * dt;
            if (this.overrunLfoPhase >= 1.0) this.overrunLfoPhase -= 1.0;
            const overrunFlutter = 0.84 + 0.16 * Math.sin(this.overrunLfoPhase * twoPi);

            let overrunRaw = 0.0;
            if (is2T) {
              // Seamless 2T idle & coast-down "deng-deng" via the same hollow chamber
              overrunRaw = trabiChamberOut * 0.95;
            } else if (layout === 'INLINE5') {
              overrunRaw = (0.34 * s05 + 0.38 * s10 + 0.35 * s15 + 0.62 * s25 + 0.18 * s50) * overrunFlutter;
            } else if (layout === 'BOXER4') {
              overrunRaw = (0.38 * s05 + 0.72 * s10 + 0.44 * s15 + 0.48 * s20) * overrunFlutter;
            } else {
              overrunRaw = (0.32 * s05 + 0.55 * s10 + 0.25 * s15 + 0.62 * s20 + 0.16 * s30) * overrunFlutter;
            }

            const l2Out = overrunRaw * 0.36 * offLoadGain * effGain[1];

            // ===================================================================
            // LAYER 3: EXHAUST RESONANCE & GAS FLOW
            // ===================================================================
            let l3Out = 0.0;
            if (is2T) {
              this.trExhHpOut = trExhHpAlpha * (this.trExhHpOut + trabiChamberOut - this.trExhHpPrev);
              this.trExhHpPrev = trabiChamberOut;
              const gasCenter2T = Math.min(4800.0, 1200.0 + 2800.0 * rpmNorm);
              const gasF2T = Math.min(0.65, 2.0 * Math.sin(Math.PI * gasCenter2T * dt));
              const gasHp2T = white - this.exhGasBpS2 - 0.65 * this.exhGasBpS1;
              this.exhGasBpS1 += gasF2T * gasHp2T; this.exhGasBpS2 += gasF2T * this.exhGasBpS1;
              const thrOpen2T = Math.max(0.0, (this.smThrottle - 0.04) / 0.96);
              const gasGain2T = Math.pow(thrOpen2T, 1.2) * (0.04 + 0.15 * rpmNorm);
              l3Out = (this.trExhHpOut * 0.44 + this.exhGasBpS1 * gasGain2T) * effGain[2];
            } else {
              const exhFeed = (l1Out + l2Out) * 1.15;
              const pipeDelayed = this.pipeBuf[this.pipeIdx];
              this.pipeLp += (pipeDelayed - this.pipeLp) * pipeLpAlpha;
              const pipeFb = 0.10 + 0.12 * this.smThrottle; // Max 0.22 -> warm body, zero cowbell
              this.pipeBuf[this.pipeIdx] = exhFeed + this.pipeLp * pipeFb;
              this.pipeIdx++;
              if (this.pipeIdx >= this.pipeLen) this.pipeIdx = 0;

              const pipeSig = exhFeed * 0.65 + this.pipeLp * 0.55;
              const ef1hp = pipeSig - this.exhF1s2 - 0.95 * this.exhF1s1;
              this.exhF1s1 += exhF1 * ef1hp; this.exhF1s2 += exhF1 * this.exhF1s1;
              const ef2hp = pipeSig - this.exhF2s2 - 1.05 * this.exhF2s1;
              this.exhF2s1 += exhF2 * ef2hp; this.exhF2s2 += exhF2 * this.exhF2s1;
              const ef3hp = pipeSig - this.exhF3s2 - 1.10 * this.exhF3s1;
              this.exhF3s1 += exhF3 * ef3hp; this.exhF3s2 += exhF3 * this.exhF3s1;

              const gasCenter = Math.min(3400.0, 520.0 + 2100.0 * rpmNorm);
              const gasF = Math.min(0.65, 2.0 * Math.sin(Math.PI * gasCenter * dt));
              const gasHp = white - this.exhGasBpS2 - 0.75 * this.exhGasBpS1;
              this.exhGasBpS1 += gasF * gasHp; this.exhGasBpS2 += gasF * this.exhGasBpS1;
              const gasGain = Math.pow(rpmNorm, 1.55) * (0.04 + 0.14 * this.smThrottle);

              l3Out = (this.exhF1s1 * 0.42 + this.exhF2s1 * 0.36 + this.exhF3s1 * 0.20 +
                       pipeSig * 0.22 + this.exhGasBpS1 * gasGain) * effGain[2];
            }

            // ===================================================================
            // LAYER 4: ALS & BACKFIRE (TONELESS SUB-PUNCH + CRACK + RUMBLE)
            // ===================================================================
            let l4Out = 0.0;
            if (!is2T) {
              if (this.smThrottle < 0.06 && effectiveRpm > 3200.0 && this.highLoadTimer > 0.0 && this.smAls > 0.05 && this.alsCooldown <= 0.0) {
                const prob = (5.0 + 9.0 * this.smAls) * dt;
                if (this.rand() < prob) {
                  this.triggerAlsVoice(0.65 + 0.45 * this.smAls, this.rand() < 0.55);
                  this.renderBang((0.18 + 0.32 * this.rand()) * this.smAls);   // hörbarer Knall hinter dem Limiter (sonst in Sättigung/Kompressor verloren)
                  this.alsCooldown = 0.09 + 0.12 * this.rand();
                }
              }

              let alsSum = 0.0;
              for (let i = 0; i < this.alsVoices.length; i++) {
                const v = this.alsVoices[i];
                if (!v.active) continue;
                const wn = this.randBipolar();

                // Toneless low-end pressure punch (<145 Hz filtered noise, zero sine sweep)
                v.subLp1 += (wn - v.subLp1) * subNoiseAlpha;
                v.subLp2 += (v.subLp1 - v.subLp2) * subNoiseAlpha;
                const subPart = v.subLp2 * 4.5 * v.subEnv;

                // Sharp exhaust crack (900 - 5200 Hz noise burst)
                v.crackHpOut = crackHpAlpha * (v.crackHpOut + wn - v.crackHpPrev);
                v.crackHpPrev = wn;
                v.crackLp += (v.crackHpOut - v.crackLp) * crackLpAlpha;
                const crackPart = Math.tanh(v.crackLp * 2.8) * v.crackEnv * 0.85;

                // Low tailpipe after-rumble
                v.rumbleLp += (wn - v.rumbleLp) * rumbleLpAlpha;
                const rumblePart = v.rumbleLp * 1.9 * v.rumbleEnv;

                alsSum += (subPart + crackPart + rumblePart) * v.gain;

                v.subEnv *= Math.exp(-dt / v.subDecay);
                v.crackEnv *= Math.exp(-dt / v.crackDecay);
                v.rumbleEnv *= Math.exp(-dt / v.rumbleDecay);
                if (v.subEnv < 0.002 && v.crackEnv < 0.002 && v.rumbleEnv < 0.002) {
                  v.active = false;
                }
              }
              l4Out = alsSum * 0.55 * effGain[3];
            }

            // ===================================================================
            // LAYER 5: CYLINDER-PULSED CARBON AIRBOX (NO CARPET HISS)
            // ===================================================================
            this.airPulseEnv *= Math.exp(-dt / 0.018);
            this.airTurbLp += (white - this.airTurbLp) * airTurbAlpha;
            const intakeExcite =
              (0.68 * s20 + 0.34 * s10 + 0.26 * s30) * (0.35 + 0.65 * this.airPulseEnv) +
              this.airTurbLp * (0.08 + 0.92 * this.airPulseEnv) * 0.55;

            const ar1hp = intakeExcite - this.airR1s2 - 0.42 * this.airR1s1;
            this.airR1s1 += airR1f * ar1hp; this.airR1s2 += airR1f * this.airR1s1;
            const ar2hp = intakeExcite - this.airR2s2 - 0.48 * this.airR2s1;
            this.airR2s1 += airR2f * ar2hp; this.airR2s2 += airR2f * this.airR2s1;
            const ar3hp = intakeExcite - this.airR3s2 - 0.62 * this.airR3s1;
            this.airR3s1 += airR3f * ar3hp; this.airR3s2 += airR3f * this.airR3s1;

            const airboxBody = this.airR1s1 * (0.48 + 0.45 * this.airGulpEnv) +
                               this.airR2s1 * (0.42 + 0.25 * this.airGulpEnv) +
                               this.airR3s1 * 0.20;
            const boostDuck = 1.0 - 0.36 * Math.min(1.0, Math.max(0.0, (this.boostPsi - 0.8) / 1.4));
            const airScale = Math.pow(this.smThrottle, 1.25) * (0.25 + 0.75 * rpmNorm) * boostDuck;
            const l5Out = airboxBody * (0.32 * airScale + 0.26 * this.airGulpEnv) * (is2T ? 0.26 : 1.0) * effGain[4];

            // ===================================================================
            // LAYER 6: FORCED INDUCTION (CLEAN TURBO SINE + RALLY FLUTTER / BOV)
            // ===================================================================
            let l6Out = 0.0;
            if (!is2T) {
              const turboFreq = Math.min(this.sr * 0.36, 2600.0 + this.turboRpmNorm * 7800.0);
              this.turboPhase += turboFreq * dt;
              if (this.turboPhase >= 1.0) this.turboPhase -= 1.0;
              const turboSine = Math.sin(this.turboPhase * twoPi) * Math.pow(this.turboRpmNorm, 2.1) * 0.14;

              let releaseSig = 0.0;
              if (this.surgeEnv > 0.002) {
                const surgeCenter = this.target.turboMode === 'SURGE' ? 2450.0 : 3800.0;
                const surgeF = Math.min(0.65, 2.0 * Math.sin(Math.PI * surgeCenter * dt));
                const surgeQ = this.target.turboMode === 'SURGE' ? 0.42 : 0.78;
                const sgHp = white - this.surgeBpS2 - surgeQ * this.surgeBpS1;
                this.surgeBpS1 += surgeF * sgHp; this.surgeBpS2 += surgeF * this.surgeBpS1;

                if (this.target.turboMode === 'SURGE') {
                  this.surgeRate = Math.max(9.5, this.surgeRate - 22.0 * dt);
                  this.surgeLfoPhase += this.surgeRate * dt;
                  if (this.surgeLfoPhase >= 1.0) this.surgeLfoPhase -= 1.0;
                  const flutterGate = 0.15 + 0.85 * Math.pow(0.5 + 0.5 * Math.sin(this.surgeLfoPhase * twoPi), 2.2);
                  releaseSig = this.surgeBpS1 * this.surgeEnv * flutterGate * 0.58;
                  this.surgeEnv *= Math.exp(-dt / 0.17);
                } else {
                  releaseSig = this.surgeBpS1 * this.surgeEnv * 0.52;
                  this.surgeEnv *= Math.exp(-dt / 0.12);
                }
              }

              const turboSum = turboSine + releaseSig;
              this.turboHpOut = turboHpAlpha * (this.turboHpOut + turboSum - this.turboHpPrev);
              this.turboHpPrev = turboSum;
              l6Out = this.turboHpOut * effGain[5];
            }

            // ===================================================================
            // LAYER 7: STRAIGHT-CUT DOGBOX STEEL GRIND & BODY RUMBLE
            // ===================================================================
            let gearSig = 0.0;
            if (gear > 0 && this.smWheelRpm > 8.0) {
              const speedNorm = Math.min(1.0, this.smWheelRpm / 1600.0);
              const meshFreq = Math.min(2050.0, (this.smWheelRpm / 60.0) * activeRatio * activeTeeth * 0.72);
              const diffFreq = Math.min(1050.0, (this.smWheelRpm / 60.0) * 4.2 * 9.0);

              // Random phase dispersion widens narrow whine into textured steel-on-steel grind
              this.gearDispLp += (white - this.gearDispLp) * gearDispAlpha;
              this.gearPhaseDisp = this.gearDispLp * 0.18;

              this.gearMeshPhase += meshFreq * dt;
              if (this.gearMeshPhase >= 1.0) {
                this.gearMeshPhase -= 1.0;
                this.gearToothRand = 0.76 + 0.48 * this.rand();
              }
              this.gearDiffPhase += diffFreq * dt;
              if (this.gearDiffPhase >= 1.0) this.gearDiffPhase -= 1.0;

              const mp = (this.gearMeshPhase + this.gearPhaseDisp) * twoPi;
              const dp = (this.gearDiffPhase + this.gearPhaseDisp * 0.6) * twoPi;

              // Band-limited textured tooth contact + final drive
              const meshWave = (
                0.52 * Math.sin(mp) +
                0.34 * Math.sin(mp * 2.0 + 0.6) * this.bandGain(meshFreq * 2.0, 2600.0) +
                0.18 * Math.sin(mp * 3.0 + 1.3) * this.bandGain(meshFreq * 3.0, 2600.0)
              ) * this.gearToothRand * activeWt;

              const diffWave = (0.45 * Math.sin(dp) + 0.25 * Math.sin(dp * 2.0 + 0.9)) * 0.55;

              // Tooth-modulated steel bearing/oil grind (eliminates pure-tone alternator whine)
              this.gearGrindLp += (white - this.gearGrindLp) * gearGrindLpAlpha;
              this.gearGrindHpOut = gearGrindHpAlpha * (this.gearGrindHpOut + this.gearGrindLp - this.gearGrindHpPrev);
              this.gearGrindHpPrev = this.gearGrindLp;
              const toothPulse = 0.42 + 0.58 * Math.abs(Math.sin(mp * 0.5));
              const steelGrind = this.gearGrindHpOut * toothPulse * 0.95;

              // Heavy 290 Hz structural gearbox casing rumble
              const bodyExcite = (meshWave + diffWave + steelGrind * 0.75);
              const gbHp = bodyExcite - this.gearBodyS2 - 0.95 * this.gearBodyS1;
              this.gearBodyS1 += gearBodyF * gbHp; this.gearBodyS2 += gearBodyF * this.gearBodyS1;

              // Engine firing torsion modulation & overrun dog-ring rattle
              const engCoupled = 1.0 - this.smClutch;
              const torsionMod = 1.0 + 0.22 * engCoupled * (layout === 'INLINE5' ? s25 : s20);
              this.gearRattleLp += (white - this.gearRattleLp) * gearRattleAlpha;
              const dogRattle = this.smLoad < -0.08
                ? this.gearRattleLp * Math.abs(this.smLoad) * (0.4 + 0.6 * Math.abs(s20)) * 0.34
                : 0.0;

              const rawGear = (meshWave * 0.26 + diffWave * 0.20 + steelGrind * 0.56 + this.gearBodyS1 * 0.52 + dogRattle) * torsionMod;

              // Damped aluminum housing formants (760 Hz & 1480 Hz, Q < 1 -> never whistles)
              const gc1hp = rawGear - this.gearCase1s2 - 1.15 * this.gearCase1s1;
              this.gearCase1s1 += gearCase1F * gc1hp; this.gearCase1s2 += gearCase1F * this.gearCase1s1;
              const gc2hp = rawGear - this.gearCase2s2 - 1.25 * this.gearCase2s1;
              this.gearCase2s1 += gearCase2F * gc2hp; this.gearCase2s2 += gearCase2F * this.gearCase2s1;

              let shapedGear = rawGear * 0.50 + this.gearCase1s1 * 0.34 + this.gearCase2s1 * 0.22;
              this.gearOutHpOut = gearOutHpAlpha * (this.gearOutHpOut + shapedGear - this.gearOutHpPrev);
              this.gearOutHpPrev = shapedGear;
              this.gearOutLp1 += (this.gearOutHpOut - this.gearOutLp1) * gearOutLpAlpha;
              this.gearOutLp2 += (this.gearOutLp1 - this.gearOutLp2) * gearOutLpAlpha;

              const torqueWeight = 0.24 + 0.76 * Math.abs(this.smLoad);
              const speedFade = Math.min(1.0, this.smWheelRpm / 140.0);
              gearSig = this.gearOutLp2 * (0.28 + 0.32 * speedNorm) * torqueWeight * speedFade;
            }

            // Dry sequential dogbox shift clunk (zero tonal sine)
            let clunkSig = 0.0;
            if (this.shiftClunkEnv > 0.002 || this.shiftClickEnv > 0.002) {
              this.shiftThudLp += (white - this.shiftThudLp) * shiftThudAlpha;
              const scHp = white - this.shiftClickBpS2 - 0.65 * this.shiftClickBpS1;
              this.shiftClickBpS1 += shiftClickF * scHp; this.shiftClickBpS2 += shiftClickF * this.shiftClickBpS1;
              clunkSig = this.shiftThudLp * 2.4 * this.shiftClunkEnv + this.shiftClickBpS1 * 0.55 * this.shiftClickEnv;
              this.shiftClunkEnv *= Math.exp(-dt / 0.022);
              this.shiftClickEnv *= Math.exp(-dt / 0.006);
            }

            const l7Out = (gearSig + clunkSig * 0.55) * effGain[6];

            // ===================================================================
            // LAYER 8: VALVETRAIN (4T) / AXIAL COOLING FAN (2T)
            // ===================================================================
            let l8Out = 0.0;
            if (is2T) {
              // Airy axial cooling-fan whoosh (broadband, zero synthetic sine drone) + dry mechanical rattle
              const fanCenter = Math.min(2600.0, 620.0 + 1850.0 * rpmNorm);
              const fanF = Math.min(0.65, 2.0 * Math.sin(Math.PI * fanCenter * dt));
              const fanHp = white - this.trFanBpS2 - 0.65 * this.trFanBpS1;
              this.trFanBpS1 += fanF * fanHp; this.trFanBpS2 += fanF * this.trFanBpS1;
              const fanAir = this.trFanBpS1 * (0.012 + 0.14 * Math.pow(rpmNorm, 1.6));

              const clHp = (white * (0.12 + 0.88 * Math.abs(s20))) - this.trClatterS2 - 0.60 * this.trClatterS1;
              this.trClatterS1 += trClatterF * clHp; this.trClatterS2 += trClatterF * this.trClatterS1;
              l8Out = (fanAir + this.trClatterS1 * (0.014 + 0.032 * rpmNorm)) * effGain[7];
            } else {
              const fValve = fCrank * 4.0;
              this.valvePhase += fValve * dt;
              let valveImp = 0.0;
              if (this.valvePhase >= 1.0) {
                this.valvePhase -= 1.0;
                valveImp = 0.75 + 0.5 * this.rand();
              }
              const vRaw = valveImp * 0.48 + white * 0.06;
              this.valveHpOut = valveHpAlpha * (this.valveHpOut + vRaw - this.valveHpPrev);
              this.valveHpPrev = vRaw;
              this.valveLp += (this.valveHpOut - this.valveLp) * valveLpAlpha;
              l8Out = this.valveLp * (0.095 + 0.055 * rpmNorm) * effGain[7];
            }

            // ===================================================================
            // LAYER 9: CHASSIS, GRAVEL & UNDERBODY (DRY TICKS, ZERO COWBELL)
            // ===================================================================
            if (this.smWheelRpm > 30.0 && this.smGravel > 0.02) {
              const speedRatio = Math.min(1.0, this.smWheelRpm / 1300.0);
              const gravelRate = (4.0 + 48.0 * speedRatio) * this.smGravel;
              if (this.rand() < gravelRate * dt) {
                this.triggerGravelTick(0.35 + 0.65 * speedRatio);
              }
            }

            let gravL = 0.0;
            let gravR = 0.0;
            for (let i = 0; i < this.gravelVoices.length; i++) {
              const gv = this.gravelVoices[i];
              if (!gv.active) continue;
              const wn = this.randBipolar();
              gv.lp += (wn - gv.lp) * gv.cutoffAlpha;
              let gSig = gv.lp;
              if (!gv.isThump) {
                gv.hpOut = gravelHpAlpha * (gv.hpOut + gSig - gv.hpPrev);
                gv.hpPrev = gSig;
                gSig = gv.hpOut * 1.35;
              } else {
                gSig *= 2.4;
              }
              const s = gSig * gv.env;
              gravL += s * gv.panL;
              gravR += s * gv.panR;
              gv.env *= Math.exp(-dt / gv.decay);
              if (gv.env < 0.002) gv.active = false;
            }
            const l9L = gravL * 0.42 * effGain[8];
            const l9R = gravR * 0.42 * effGain[8];

            // ===================================================================
            // SUB-BUS DSP PROCESSING
            // ===================================================================
            // 1) Engine Core Bus (L1 + L2 + L5; L8 stays OUT of clipper -> zero IMD crackle!)
            let busCore = (l1Out + l2Out + l5Out) * duckK;
            const dynCutoff = is2T
              ? Math.min(9200.0, 3800.0 + 5400.0 * this.smThrottle)
              : Math.min(6800.0, 680.0 + 5800.0 * this.smThrottle * (0.35 + 0.65 * rpmNorm));
            const coreLpAlpha = 1.0 - Math.exp(-twoPi * dynCutoff * dt);
            this.coreLp1 += (busCore - this.coreLp1) * coreLpAlpha;
            this.coreLp2 += (this.coreLp1 - this.coreLp2) * coreLpAlpha;
            busCore = this.coreLp2;

            const loadPos = Math.max(0.0, this.smLoad);
            const drive = is2T
              ? (1.06 + 0.72 * this.smThrottle)
              : (1.05 + loadPos * (0.42 + 0.68 * Math.min(1.0, rpmNorm)) + 0.22 * (this.boostPsi / 2.2));
            busCore = Math.tanh(busCore * drive + 0.025 * busCore * busCore);
            if (is2T) {
              this.trPostHpOut = trPostHpAlpha * (this.trPostHpOut + busCore - this.trPostHpPrev);
              this.trPostHpPrev = busCore;
              busCore = this.trPostHpOut;
            }
            this.corePostLp += (busCore - this.corePostLp) * postSatAlpha;
            busCore = this.corePostLp;

            // Static Engine Body Formant Boost (240 Hz & 880 Hz)
            const fm1hp = busCore - this.formant1s2 - 0.85 * this.formant1s1;
            this.formant1s1 += fm1f * fm1hp; this.formant1s2 += fm1f * this.formant1s1;
            const fm2hp = busCore - this.formant2s2 - 0.90 * this.formant2s1;
            this.formant2s1 += fm2f * fm2hp; this.formant2s2 += fm2f * this.formant2s1;

            // Sum clean Valvetrain / 2T Axial Fan AFTER saturation
            busCore += (is2T ? 0.0 : this.formant1s1 * 0.24) + this.formant2s1 * (is2T ? 0.22 : 0.18) + l8Out;

            // 2) Exhaust Bus (L3 + L4) -> HPF 55 Hz + Soft-Hard Saturation + Post-LPF
            let busExh = l3Out * duckK + l4Out;
            this.exhHpOut = exhHpAlpha * (this.exhHpOut + busExh - this.exhHpPrev);
            this.exhHpPrev = busExh;
            busExh = Math.tanh(this.exhHpOut * (1.28 + 0.55 * loadPos));
            this.exhPostLp += (busExh - this.exhPostLp) * exhPostAlpha;
            busExh = this.exhPostLp;

            // ===================================================================
            // CAMERA MATRIX & STEREO CABIN EARLY REFLECTIONS
            // ===================================================================
            let mixL = 0.0;
            let mixR = 0.0;

            if (cam === 'COCKPIT') {
              this.camCoreLp += (busCore - this.camCoreLp) * camCoreAlpha;
              this.camExhLp  += (busExh  - this.camExhLp)  * camExhAlpha;

              const dryL = this.camCoreLp * 1.00 + this.camExhLp * (is2T ? 0.72 : 0.54) +
                           l6Out * 0.85 + l7Out * 1.05 + l9L * 1.45;
              const dryR = this.camCoreLp * 1.00 + this.camExhLp * (is2T ? 0.72 : 0.54) +
                           l6Out * 0.75 + l7Out * 1.05 + l9R * 1.45;

              const dL = this.cabBufL[this.cabIdxL];
              const dR = this.cabBufR[this.cabIdxR];
              this.cabLpL += (dL - this.cabLpL) * cabLpAlpha;
              this.cabLpR += (dR - this.cabLpR) * cabLpAlpha;
              this.cabBufL[this.cabIdxL] = dryL + this.cabLpR * 0.16;
              this.cabBufR[this.cabIdxR] = dryR + this.cabLpL * 0.16;
              this.cabIdxL = (this.cabIdxL + 1) % this.cabDelayLenL;
              this.cabIdxR = (this.cabIdxR + 1) % this.cabDelayLenR;

              mixL = dryL * 0.88 + this.cabLpL * 0.16;
              mixR = dryR * 0.88 + this.cabLpR * 0.16;
            } else if (cam === 'HOOD') {
              mixL = busCore * 1.15 + busExh * 0.72 + l6Out * 1.45 + l7Out * 0.68 + l9L * 0.62;
              mixR = busCore * 1.15 + busExh * 0.72 + l6Out * 1.28 + l7Out * 0.68 + l9R * 0.62;
            } else {
              // CHASE (Exterior)
              mixL = busCore * 0.96 + busExh * 1.38 + l6Out * 0.72 + l7Out * 0.24 + l9L * 0.34;
              mixR = busCore * 0.96 + busExh * 1.38 + l6Out * 0.72 + l7Out * 0.24 + l9R * 0.34;
            }

            // ===================================================================
            // MASTER ENGINE BUS: 180 Hz LOW-END TIGHTENER + ONBOARD MIC CLIPPER
            // ===================================================================
            this.lowSplitL += (mixL - this.lowSplitL) * lowSplitAlpha;
            this.lowSplitR += (mixR - this.lowSplitR) * lowSplitAlpha;
            const hiL = mixL - this.lowSplitL;
            const hiR = mixR - this.lowSplitR;

            const lowAbs = Math.max(Math.abs(this.lowSplitL), Math.abs(this.lowSplitR));
            this.lowEnv += (lowAbs - this.lowEnv) * (lowAbs > this.lowEnv ? lowAtkAlpha : lowRelAlpha);
            const lowThresh = 0.36;
            let lowComp = 1.0;
            if (this.lowEnv > lowThresh) {
              const over = this.lowEnv - lowThresh;
              lowComp = (lowThresh + over / 3.0) / this.lowEnv;
            }

            let outSampleL = (this.lowSplitL * lowComp + hiL) * this.smMaster;
            let outSampleR = (this.lowSplitR * lowComp + hiR) * this.smMaster;
            // Schaltknall direkt vor dem Mikrofon-Limiter (nicht vom Tiefton-Kompressor plattgedrückt)
            {
              const camG = cam === 'COCKPIT' ? 0.55 : cam === 'HOOD' ? 0.75 : 1.0;   // hinterm Auto am lautesten
              const bv = this.bangBuf[this.bangIdx]; this.bangBuf[this.bangIdx] = 0.0; this.bangIdx = (this.bangIdx + 1) % this.bangBuf.length;
              this.bangOut = bv * camG * effGain[3] * this.smMaster * this.bangGain;   // wird HINTER dem Mikrofon-Limiter addiert (darf über 1 gehen)
            }

            // Soft-to-Hard Onboard Mic Limiter (-0.45 dBFS)
            const clipSample = (x) => {
              const ax = Math.abs(x);
              if (ax <= 0.74) return x;
              const sgn = x < 0.0 ? -1.0 : 1.0;
              const soft = 0.74 + 0.21 * Math.tanh((ax - 0.74) / 0.21);
              return sgn * Math.min(0.95, soft);
            };

            let oL = clipSample(outSampleL), oR = clipSample(outSampleR);
            if (outBang) outBang[n] = 2.1 * Math.tanh(this.bangOut / 2.1); else { oL += this.bangOut; oR += this.bangOut; }
            if (anySolo && this.smMaster > 0.05) {   // Solo: langsame Pegelregelung auf Abhörlautstärke (leise Ebenen wie Ventiltrieb/Kies sonst unhörbar)
              this.soloEnv += (Math.abs(oL) - this.soloEnv) * 0.0004;
              const g = Math.min(30.0, 0.22 / Math.max(0.0073, this.soloEnv)); this.soloG += (g - this.soloG) * 0.0005;
              oL = Math.max(-1.2, Math.min(1.2, oL * this.soloG)); oR = Math.max(-1.2, Math.min(1.2, oR * this.soloG));
            } else this.soloG = 1.0;
            outL[n] = oL; outR[n] = oR;

            // Track per-layer peak meters
            const a0 = Math.abs(l1Out); if (a0 > peaks[0]) peaks[0] = a0;
            const a1 = Math.abs(l2Out); if (a1 > peaks[1]) peaks[1] = a1;
            const a2 = Math.abs(l3Out); if (a2 > peaks[2]) peaks[2] = a2;
            const a3 = Math.abs(l4Out) + Math.abs(this.bangOut) * 0.3; if (a3 > peaks[3]) peaks[3] = a3;
            const a4 = Math.abs(l5Out); if (a4 > peaks[4]) peaks[4] = a4;
            const a5 = Math.abs(l6Out); if (a5 > peaks[5]) peaks[5] = a5;
            const a6 = Math.abs(l7Out); if (a6 > peaks[6]) peaks[6] = a6;
            const a7 = Math.abs(l8Out); if (a7 > peaks[7]) peaks[7] = a7;
            const a8 = Math.max(Math.abs(l9L), Math.abs(l9R)); if (a8 > peaks[8]) peaks[8] = a8;
          }

          for (let i = 0; i < 9; i++) {
            this.layerLevels[i] = Math.min(1.0, Math.max(peaks[i] * 2.1 * Math.min(1.0, this.smMaster / 0.6), this.layerLevels[i] * 0.82));   // nach dem Master: steht das Auto (Master 0), stehen die Balken
          }
        }
      };
    }
