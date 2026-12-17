/* Level Up sound: a small Web Audio synth (no audio files).
   Ported from the approved canvas engine (design-tools/gen_p3b_fx.py, AUDIO_JS).
   Browsers only allow sound after a user gesture, so call unlock() from a click/keydown. */

export type SoundName =
  | "tone" | "glitch" | "tick" | "lock" | "whoosh" | "rise" | "impact" | "shimmer"
  | "chime" | "bell" | "drop" | "crack" | "rumble" | "coin" | "stamp" | "grant";

type Wave = OscillatorType;

let ctx: AudioContext | null = null;
let master: GainNode | null = null;
let noiseBuf: AudioBuffer | null = null;
let muted = false;
const listeners = new Set<() => void>();

/** "running" once sound can play; "blocked" while the browser is waiting for a click or key press. */
export type AudioState = "running" | "blocked";
export const getAudioState = (): AudioState => (ctx && ctx.state === "running" ? "running" : "blocked");
export const subscribeAudio = (cb: () => void): (() => void) => {
  listeners.add(cb);
  return () => { listeners.delete(cb); };
};

const MASTER_GAIN = 0.55;

export function unlockAudio(): void {
  if (typeof window === "undefined") return;
  if (ctx) {
    if (ctx.state === "suspended") void ctx.resume().catch(() => {});
    return;
  }
  const AC = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AC) return;
  ctx = new AC();
  ctx.onstatechange = () => listeners.forEach((l) => l());
  master = ctx.createGain();
  master.gain.value = muted ? 0 : MASTER_GAIN;
  const comp = ctx.createDynamicsCompressor();
  master.connect(comp);
  comp.connect(ctx.destination);
  noiseBuf = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
  const d = noiseBuf.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  void ctx.resume().catch(() => {});
}

export function setMuted(m: boolean): void {
  muted = m;
  if (master) master.gain.value = m ? 0 : MASTER_GAIN;
}

export function isAudioReady(): boolean {
  return ctx !== null;
}

function osc(type: Wave, f0: number, f1: number, t0: number, dur: number, peak: number, att = 0.01) {
  if (!ctx || !master) return;
  const o = ctx.createOscillator();
  const gn = ctx.createGain();
  o.type = type;
  o.frequency.setValueAtTime(f0, t0);
  if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t0 + dur);
  gn.gain.setValueAtTime(0.0001, t0);
  gn.gain.exponentialRampToValueAtTime(peak, t0 + att);
  gn.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(gn);
  gn.connect(master);
  o.start(t0);
  o.stop(t0 + dur + 0.05);
}

function noise(t0: number, dur: number, peak: number, ft: BiquadFilterType, f0: number, f1: number | null, q = 1, att = 0.01) {
  if (!ctx || !master || !noiseBuf) return;
  const s = ctx.createBufferSource();
  s.buffer = noiseBuf;
  const f = ctx.createBiquadFilter();
  f.type = ft;
  f.frequency.setValueAtTime(f0, t0);
  if (f1) f.frequency.exponentialRampToValueAtTime(f1, t0 + dur);
  f.Q.value = q;
  const gn = ctx.createGain();
  gn.gain.setValueAtTime(0.0001, t0);
  gn.gain.exponentialRampToValueAtTime(peak, t0 + att);
  gn.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  s.connect(f);
  f.connect(gn);
  gn.connect(master);
  s.start(t0);
  s.stop(t0 + dur + 0.05);
}

function bell(t: number, f: number, v = 0.2) {
  [1, 2.01, 2.76, 4.07, 5.4].forEach((m, i) =>
    osc("sine", f * m, f * m, t, 1.6 / (i * 0.9 + 1) + 0.25, v / (i + 1), 0.004),
  );
}

const VOICES: Record<SoundName, (t: number) => void> = {
  tone: (t) => { osc("sine", 440, 440, t, 1.4, 0.1, 0.05); osc("sine", 660, 660, t + 0.05, 1.2, 0.06, 0.05); },
  glitch: (t) => { noise(t, 0.09, 0.28, "bandpass", 900 + Math.random() * 2600, 400, 6, 0.004); osc("square", 220 + Math.random() * 500, 90, t, 0.07, 0.07, 0.003); },
  tick: (t) => osc("sine", 2100, 2100, t, 0.045, 0.1, 0.002),
  lock: (t) => { osc("square", 160, 90, t, 0.1, 0.12, 0.003); noise(t, 0.08, 0.2, "highpass", 3000, 1500, 1, 0.002); },
  whoosh: (t) => noise(t, 0.9, 0.5, "bandpass", 250, 3200, 2.2, 0.7),
  rise: (t) => { noise(t, 1.8, 0.55, "bandpass", 180, 4200, 2.4, 1.6); osc("sawtooth", 70, 420, t, 1.8, 0.07, 1.6); },
  impact: (t) => { osc("sine", 140, 34, t, 0.9, 0.95, 0.004); noise(t, 0.45, 0.7, "lowpass", 3200, 160, 0.8, 0.003); osc("triangle", 520, 130, t, 0.25, 0.2, 0.003); },
  shimmer: (t) => { [1318, 1568, 1976, 2637, 3136].forEach((f, i) => osc("sine", f * (1 + i * 0.002), f * (1 + i * 0.002) * 1.01, t + i * 0.035, 1.3, 0.045, 0.06)); },
  chime: (t) => { bell(t, 784, 0.22); bell(t + 0.12, 1175, 0.17); bell(t + 0.26, 1568, 0.13); },
  bell: (t) => bell(t, 988, 0.24),
  drop: (t) => { osc("triangle", 520, 48, t, 1.1, 0.28, 0.02); noise(t, 0.6, 0.25, "lowpass", 1200, 90, 1, 0.01); },
  crack: (t) => { noise(t, 0.16, 0.7, "highpass", 1800, 400, 1, 0.002); osc("square", 210, 55, t, 0.14, 0.18, 0.002); },
  rumble: (t) => noise(t, 1.5, 0.5, "lowpass", 220, 55, 1, 0.1),
  coin: (t) => { osc("square", 1568, 1568, t, 0.05, 0.06, 0.002); osc("square", 2093, 2093, t + 0.05, 0.22, 0.06, 0.002); },
  stamp: (t) => { osc("sine", 190, 52, t, 0.35, 0.8, 0.003); noise(t, 0.12, 0.5, "lowpass", 2000, 300, 1, 0.002); },
  grant: (t) => { bell(t, 659, 0.2); bell(t + 0.1, 880, 0.18); bell(t + 0.2, 1319, 0.14); },
};

/** Play a named sound after an optional delay (seconds). Silent until unlocked, or while muted. */
export function playSound(name: SoundName, delay = 0): void {
  // while the browser still blocks sound, a scheduled note would only play late, so skip it
  if (!ctx || muted || ctx.state !== "running") return;
  try {
    VOICES[name](ctx.currentTime + 0.02 + delay);
  } catch {
    /* audio must never break the UI */
  }
}
