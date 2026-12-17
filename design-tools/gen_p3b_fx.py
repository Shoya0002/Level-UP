"""Phase 3b · overlays v2 — shared FX engine (60fps canvas particles/rings/rays/flash/camera), Web Audio synth (no files), stage CSS,
dc.html page builder and a standalone screenshot harness (same markup, same engine) for visual checks."""
import os, json
from gen_p3b_app import *
from gen_p3b_home import LUC
from gen_p3b_events import ECSS

# ------------------------------------------------------------------ audio
AUDIO_JS = r"""
const LUA = (function () {
  let ctx = null, master = null, nb = null, muted = false;
  function unlock() {
    if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return; }
    const AC = (typeof window !== 'undefined') && (window.AudioContext || window.webkitAudioContext);
    if (!AC) return;
    ctx = new AC(); master = ctx.createGain(); master.gain.value = muted ? 0 : 0.55;
    const comp = ctx.createDynamicsCompressor(); master.connect(comp); comp.connect(ctx.destination);
    nb = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate); const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  }
  function mute(m) { muted = !!m; if (master) master.gain.value = muted ? 0 : 0.55; }
  const osc = (type, f0, f1, t0, dur, peak, att) => {
    const o = ctx.createOscillator(), gn = ctx.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t0);
    if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t0 + dur);
    gn.gain.setValueAtTime(0.0001, t0); gn.gain.exponentialRampToValueAtTime(peak, t0 + (att || 0.01)); gn.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(gn); gn.connect(master); o.start(t0); o.stop(t0 + dur + 0.05);
  };
  const noise = (t0, dur, peak, ft, f0, f1, q, att) => {
    const s = ctx.createBufferSource(); s.buffer = nb; const f = ctx.createBiquadFilter(); f.type = ft; f.frequency.setValueAtTime(f0, t0);
    if (f1) f.frequency.exponentialRampToValueAtTime(f1, t0 + dur); f.Q.value = q || 1;
    const gn = ctx.createGain(); gn.gain.setValueAtTime(0.0001, t0); gn.gain.exponentialRampToValueAtTime(peak, t0 + (att || 0.01)); gn.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    s.connect(f); f.connect(gn); gn.connect(master); s.start(t0); s.stop(t0 + dur + 0.05);
  };
  const bell = (t, f, v) => { [1, 2.01, 2.76, 4.07, 5.4].forEach((m, i) => osc('sine', f * m, f * m, t, 1.6 / (i * 0.9 + 1) + 0.25, (v || 0.2) / (i + 1), 0.004)); };
  const V = {
    tone: (t) => { osc('sine', 440, 440, t, 1.4, 0.1, 0.05); osc('sine', 660, 660, t + 0.05, 1.2, 0.06, 0.05); },
    glitch: (t) => { noise(t, 0.09, 0.28, 'bandpass', 900 + Math.random() * 2600, 400, 6, 0.004); osc('square', 220 + Math.random() * 500, 90, t, 0.07, 0.07, 0.003); },
    tick: (t) => osc('sine', 2100, 2100, t, 0.045, 0.1, 0.002),
    lock: (t) => { osc('square', 160, 90, t, 0.1, 0.12, 0.003); noise(t, 0.08, 0.2, 'highpass', 3000, 1500, 1, 0.002); },
    whoosh: (t) => noise(t, 0.9, 0.5, 'bandpass', 250, 3200, 2.2, 0.7),
    rise: (t) => { noise(t, 1.8, 0.55, 'bandpass', 180, 4200, 2.4, 1.6); osc('sawtooth', 70, 420, t, 1.8, 0.07, 1.6); },
    impact: (t) => { osc('sine', 140, 34, t, 0.9, 0.95, 0.004); noise(t, 0.45, 0.7, 'lowpass', 3200, 160, 0.8, 0.003); osc('triangle', 520, 130, t, 0.25, 0.2, 0.003); },
    shimmer: (t) => { [1318, 1568, 1976, 2637, 3136].forEach((f, i) => osc('sine', f * (1 + i * 0.002), f * (1 + i * 0.002) * 1.01, t + i * 0.035, 1.3, 0.045, 0.06)); },
    chime: (t) => { bell(t, 784, 0.22); bell(t + 0.12, 1175, 0.17); bell(t + 0.26, 1568, 0.13); },
    bell: (t) => bell(t, 988, 0.24),
    drop: (t) => { osc('triangle', 520, 48, t, 1.1, 0.28, 0.02); noise(t, 0.6, 0.25, 'lowpass', 1200, 90, 1, 0.01); },
    crack: (t) => { noise(t, 0.16, 0.7, 'highpass', 1800, 400, 1, 0.002); osc('square', 210, 55, t, 0.14, 0.18, 0.002); },
    rumble: (t) => noise(t, 1.5, 0.5, 'lowpass', 220, 55, 1, 0.1),
    coin: (t) => { osc('square', 1568, 1568, t, 0.05, 0.06, 0.002); osc('square', 2093, 2093, t + 0.05, 0.22, 0.06, 0.002); },
    stamp: (t) => { osc('sine', 190, 52, t, 0.35, 0.8, 0.003); noise(t, 0.12, 0.5, 'lowpass', 2000, 300, 1, 0.002); },
    grant: (t) => { bell(t, 659, 0.2); bell(t + 0.1, 880, 0.18); bell(t + 0.2, 1319, 0.14); }
  };
  function play(n, d) { if (!ctx || muted || !V[n]) return; try { V[n](ctx.currentTime + 0.02 + (d || 0)); } catch (e) {} }
  return { unlock, mute, play };
})();
"""

# ------------------------------------------------------------------ engine
ENGINE_JS = r"""
function LUrng(seed) { let a = seed >>> 0; return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function LUFX(cv, W, H, sc, opt) {
  opt = opt || {};
  const dpr = Math.min((typeof devicePixelRatio !== 'undefined' && devicePixelRatio) || 1, 2);
  cv.width = W * dpr; cv.height = H * dpr; const g = cv.getContext('2d');
  sc.events.sort((a, b) => a.t - b.t); const CN = sc.counts || [];
  const applyCounts = (tt) => { for (let i = 0; i < CN.length; i++) { const c = CN[i]; const el = document.getElementById(c.id); if (!el) continue; const p = Math.min(1, Math.max(0, (tt - c.t0) / c.dur)); const v = Math.round(c.from + (c.to - c.from) * (1 - Math.pow(1 - p, 3))); el.textContent = (c.pre || '') + (c.comma ? v.toLocaleString('en-US') : String(v)) + (c.suf || ''); } };
  const rnd = LUrng(opt.seed || 11); const P = [], RG = [], FL = []; let rays = null, t = 0, ei = 0, last = 0, raf = 0, dead = false;
  const SP = {};
  const spr = (rgb) => { if (SP[rgb]) return SP[rgb]; const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.18, 'rgba(' + rgb + ',0.95)'); gr.addColorStop(0.5, 'rgba(' + rgb + ',0.25)'); gr.addColorStop(1, 'rgba(' + rgb + ',0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); SP[rgb] = c; return c; };
  const rr = (a, b) => a + (b - a) * rnd();
  const api = {
    rand: rnd, W, H,
    spark(x, y, n, o) { for (let i = 0; i < n && P.length < 900; i++) { const a0 = o.ang ? o.ang[0] : 0, a1 = o.ang ? o.ang[1] : Math.PI * 2; const an = rr(a0, a1), sp = rr(o.speed[0], o.speed[1]);
      P.push({ k: 's', x, y, px: x, py: y, vx: Math.cos(an) * sp, vy: Math.sin(an) * sp, g: o.g || 0, dr: o.drag || 0, life: 0, max: rr(o.life[0], o.life[1]), sz: rr(o.size[0], o.size[1]), rgb: o.rgb || '0,217,255', tr: o.trail ? 1 : 0 }); } },
    mote(x, y, o) { if (P.length > 900) return; P.push({ k: 'm', x, y, px: x, py: y, vx: rr(-14, 14), vy: -rr(o.v[0], o.v[1]), g: 0, dr: 0, life: 0, max: rr(o.life[0], o.life[1]), sz: rr(o.size[0], o.size[1]), rgb: o.rgb || '0,217,255', tw: rnd() * 6, tr: 0 }); },
    seek(cx, cy, n, o) { for (let i = 0; i < n && P.length < 900; i++) P.push({ k: 'k', cx, cy, a: rnd() * 6.283, r0: rr(o.r[0], o.r[1]), w: rr(o.w[0], o.w[1]), life: 0, max: rr(o.life[0], o.life[1]), sz: rr(o.size[0], o.size[1]), rgb: o.rgb || '0,217,255', x: cx, y: cy, px: cx, py: cy, tr: 1 }); },
    coin(x, y, n, o) { for (let i = 0; i < n && P.length < 900; i++) { const an = rr(o.ang[0], o.ang[1]), sp = rr(o.speed[0], o.speed[1]); P.push({ k: 'c', x, y, px: x, py: y, vx: Math.cos(an) * sp, vy: Math.sin(an) * sp, g: o.g || 900, dr: 0.2, life: 0, max: rr(o.life[0], o.life[1]), sz: rr(o.size[0], o.size[1]), rgb: o.rgb || '255,214,102', ph: rnd() * 6.28, sp: rr(8, 16), tr: 0 }); } },
    ring(x, y, o) { RG.push({ x, y, r0: o.r0, r1: o.r1, dur: o.dur, w: o.w || 3, rgb: o.rgb || '0,217,255', t0: t, hex: o.hex }); },
    flash(a, dur, rgb, x, y) { FL.push({ a, dur, rgb: rgb || '255,255,255', t0: t, x: x === undefined ? W / 2 : x, y: y === undefined ? H / 2 : y }); },
    rays(o) { rays = o; },
    orb(x, y, r, rgb, al) { g.globalAlpha = Math.max(0, Math.min(1, al)); g.drawImage(spr(rgb), x - r, y - r, r * 2, r * 2); g.globalAlpha = 1; },
    snd(n, d) { if (!opt.silent) LUA.play(n, d || 0); }
  };
  function step(dt) {
    t += dt;
    while (ei < sc.events.length && sc.events[ei].t <= t) { const e = sc.events[ei++]; if (e.s) api.snd(e.s); if (e.fn) e.fn(api); }
    if (sc.frame) sc.frame(t, dt, api);
    for (let i = P.length - 1; i >= 0; i--) {
      const p = P[i]; p.life += dt; if (p.life >= p.max) { P.splice(i, 1); continue; }
      if (p.k === 'k') { const q = p.life / p.max; const r = p.r0 * Math.pow(1 - q, 1.7); p.a += p.w * dt * (1 + q * 3); p.px += (p.x - p.px) * 0.4; p.py += (p.y - p.py) * 0.4; p.x = p.cx + Math.cos(p.a) * r; p.y = p.cy + Math.sin(p.a) * r * 0.85; }
      else { p.vx *= 1 - p.dr * dt; p.vy += p.g * dt; p.px += (p.x - p.px) * 0.35; p.py += (p.y - p.py) * 0.35; p.x += p.vx * dt; p.y += p.vy * dt; }
    }
  }
  const hexPath = (x, y, r) => { g.beginPath(); for (let k = 0; k < 6; k++) { const a = -Math.PI / 2 + k * Math.PI / 3; const px = x + Math.cos(a) * r, py = y + Math.sin(a) * r; if (k) g.lineTo(px, py); else g.moveTo(px, py); } g.closePath(); };
  function render() {
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H); g.globalCompositeOperation = 'lighter';
    if (sc.draw) sc.draw(t, g, api);
    if (rays) { const al = rays.a(t); if (al > 0.002) { for (let i = 0; i < rays.n; i++) { const ang = rays.rot * t + i * 6.2832 / rays.n; g.save(); g.translate(rays.x, rays.y); g.rotate(ang);
      const gr = g.createLinearGradient(0, 0, rays.len, 0); gr.addColorStop(0, 'rgba(' + rays.rgb + ',' + al + ')'); gr.addColorStop(1, 'rgba(' + rays.rgb + ',0)'); g.fillStyle = gr;
      g.beginPath(); g.moveTo(0, 0); g.lineTo(rays.len, -rays.len * rays.w); g.lineTo(rays.len, rays.len * rays.w); g.closePath(); g.fill(); g.restore(); } } }
    for (let i = RG.length - 1; i >= 0; i--) { const r = RG[i]; const p = (t - r.t0) / r.dur; if (p >= 1) { RG.splice(i, 1); continue; } if (p < 0) continue;
      const e = 1 - Math.pow(2, -10 * p), rad = r.r0 + (r.r1 - r.r0) * e, al = Math.pow(1 - p, 1.5);
      [[r.w * 5, al * 0.18], [r.w * (1 - p) + 0.6, al]].forEach((s) => { g.lineWidth = s[0]; g.strokeStyle = 'rgba(' + r.rgb + ',' + s[1] + ')'; if (r.hex) hexPath(r.x, r.y, rad); else { g.beginPath(); g.arc(r.x, r.y, rad, 0, 6.2832); } g.stroke(); }); }
    for (let i = 0; i < P.length; i++) {
      const p = P[i], q = p.life / p.max; let al, s = p.sz;
      if (p.k === 's') { al = Math.pow(1 - q, 1.2); s = p.sz * (1 - q * 0.5); }
      else if (p.k === 'm') { al = Math.min(q * 5, 1) * Math.min((1 - q) * 3, 1) * (0.5 + 0.5 * Math.sin(p.life * 3 + p.tw)); }
      else if (p.k === 'c') { al = Math.min((1 - q) * 4, 1); }
      else { al = Math.min(q * 4, 1) * (0.35 + 0.65 * q); s = p.sz * (0.6 + 0.8 * q); }
      if (al <= 0.01) continue;
      if (p.k === 'c') { const sq = Math.abs(Math.cos(p.ph + p.life * p.sp)); const w = Math.max(0.15, sq) * s * 2.2, h = s * 2.2;
        g.globalAlpha = al; g.fillStyle = 'rgba(' + p.rgb + ',1)'; g.beginPath(); g.ellipse(p.x, p.y, w, h, 0, 0, 6.2832); g.fill(); g.strokeStyle = 'rgba(255,245,200,1)'; g.lineWidth = 1.2; g.stroke(); g.globalAlpha = 1; g.drawImage(spr(p.rgb), p.x - s * 3, p.y - s * 3, s * 6, s * 6); continue; }
      if (p.tr) { g.strokeStyle = 'rgba(' + p.rgb + ',' + (al * 0.7) + ')'; g.lineWidth = Math.max(0.8, s * 0.4); g.lineCap = 'round'; g.beginPath(); g.moveTo(p.px, p.py); g.lineTo(p.x, p.y); g.stroke(); }
      g.globalAlpha = al; g.drawImage(spr(p.rgb), p.x - s * 2.2, p.y - s * 2.2, s * 4.4, s * 4.4);
    }
    g.globalAlpha = 1;
    for (let i = FL.length - 1; i >= 0; i--) { const f = FL[i]; const p = (t - f.t0) / f.dur; if (p >= 1) { FL.splice(i, 1); continue; } const al = f.a * Math.pow(1 - p, 2);
      const gr = g.createRadialGradient(f.x, f.y, 0, f.x, f.y, Math.max(W, H) * 0.75); gr.addColorStop(0, 'rgba(' + f.rgb + ',' + al + ')'); gr.addColorStop(0.5, 'rgba(' + f.rgb + ',' + al * 0.45 + ')'); gr.addColorStop(1, 'rgba(' + f.rgb + ',0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
    g.globalCompositeOperation = 'source-over'; applyCounts(t);
    if (sc.cam && opt.stage) { const c = sc.cam(t); opt.stage.style.transform = 'translate(' + c.x.toFixed(2) + 'px,' + c.y.toFixed(2) + 'px) scale(' + c.s.toFixed(4) + ')'; }
  }
  if (opt.reduced) { applyCounts(1e9); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H); g.globalCompositeOperation = 'lighter'; if (sc.still) api.orb(sc.still.x, sc.still.y, sc.still.r, sc.still.rgb, 0.4); return { stop() {} }; }
  if (opt.seekTo !== undefined) { while (t < opt.seekTo) step(1 / 60); render(); return { stop() {} }; }
  function tick(now) { if (dead) return; const dt = Math.min(Math.max((now - last) / 1000, 0), 0.05); last = now; step(dt); render(); raf = requestAnimationFrame(tick); }
  last = performance.now(); raf = requestAnimationFrame(tick);
  return { stop() { dead = true; cancelAnimationFrame(raf); if (opt.stage) opt.stage.style.transform = ''; } };
}
"""

# ------------------------------------------------------------------ stage css
STAGE_CSS = r"""
.stage{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;will-change:transform}
.rm *{animation:none!important}
.big{font-family:Orbitron,sans-serif;font-weight:900;line-height:1}
.chrome{background:linear-gradient(180deg,#ffffff 0%,#c9f3ff 42%,#47b8ff 100%);-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent}
.sheen{background:linear-gradient(105deg,rgba(255,255,255,0) 38%,rgba(255,255,255,.95) 50%,rgba(255,255,255,0) 62%),linear-gradient(180deg,#ffffff 0%,#c9f3ff 42%,#47b8ff 100%);background-size:260% 100%,100% 100%;background-repeat:no-repeat;background-position:160% 0,0 0;-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;animation:sheen 3.6s ease-in-out 2.6s infinite}
@keyframes sheen{0%{background-position:160% 0,0 0}55%,100%{background-position:-160% 0,0 0}}
@keyframes fadeUp{from{opacity:0;transform:translateY(22px)}}
@keyframes fadeIn{from{opacity:0}}
@keyframes glitchIn{0%{opacity:0}6%{opacity:1;clip-path:inset(42% 0 44% 0);transform:translateX(-18px)}14%{clip-path:inset(8% 0 70% 0);transform:translateX(16px)}22%{clip-path:inset(60% 0 4% 0);transform:translateX(-9px);filter:hue-rotate(40deg)}30%{clip-path:inset(20% 0 30% 0);transform:translateX(7px)}38%{clip-path:inset(0 0 0 0);transform:translateX(-4px);filter:none}46%{transform:translateX(2px)}56%{transform:none}}
@keyframes scan{0%{opacity:1;transform:translateY(-140px)}85%{opacity:1}100%{opacity:0;transform:translateY(460px)}}
@keyframes typing{from{width:0}}
@keyframes blink{50%{opacity:.25}}
@keyframes brkA{from{opacity:0;transform:translate(34px,34px) scale(1.8)}60%{opacity:1}}
@keyframes brkB{from{opacity:0;transform:translate(-34px,34px) scale(1.8)}60%{opacity:1}}
@keyframes brkC{from{opacity:0;transform:translate(34px,-34px) scale(1.8)}60%{opacity:1}}
@keyframes brkD{from{opacity:0;transform:translate(-34px,-34px) scale(1.8)}60%{opacity:1}}
@keyframes roll{from{transform:translateY(0)}}
@keyframes rollblur{0%{filter:blur(0)}40%{filter:blur(7px)}100%{filter:blur(0)}}
@keyframes pop{0%{transform:scale(1)}35%{transform:scale(1.14)}100%{transform:scale(1)}}
@keyframes slamIn{from{opacity:0;transform:scale(2.2);filter:blur(12px)}55%{opacity:1;filter:blur(0)}75%{transform:scale(.96)}}
@keyframes breathe{0%,100%{filter:drop-shadow(0 0 22px rgba(0,217,255,.45))}50%{filter:drop-shadow(0 0 46px rgba(0,217,255,.85))}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes spinr{to{transform:rotate(-360deg)}}
@keyframes drawIn{from{stroke-dashoffset:1}}
@keyframes lockIn{from{transform:scale(1.14)}}
@keyframes pillar{0%{opacity:0;transform:scaleX(.05)}10%{opacity:1;transform:scaleX(1)}45%{opacity:.8;transform:scaleX(.5)}100%{opacity:.5;transform:scaleX(.07)}}
@keyframes materialize{from{opacity:0;filter:blur(26px);transform:scale(1.35)}}
@keyframes slideUp{from{opacity:0;transform:translateY(46px)}}
@keyframes spacing{from{letter-spacing:.95em;opacity:0}}
@keyframes orbpulse{0%,100%{opacity:.75}50%{opacity:1}}
.type{display:inline-block;overflow:hidden;white-space:nowrap;vertical-align:bottom;width:20ch;animation:typing .8s steps(16) .9s both}
.scan{position:absolute;left:0;right:0;top:0;height:130px;opacity:0;pointer-events:none;mix-blend-mode:screen;background:linear-gradient(180deg,rgba(0,217,255,0),rgba(0,217,255,.3),rgba(0,217,255,0))}
.brk{position:absolute;width:30px;height:30px;border:0 solid #00D9FF;filter:drop-shadow(0 0 6px rgba(0,217,255,.9))}
.chipx{display:inline-flex;align-items:center;height:36px;padding:0 16px;border:1px solid #2F8CFF47;background:rgba(11,35,64,.7);font:600 13px/1 'Space Grotesk',sans-serif;letter-spacing:.14em;color:#C5DAF0;text-transform:uppercase}
.evbtn2{height:52px;padding:0 44px;font:700 14px/1 'Space Grotesk',sans-serif;letter-spacing:.18em;text-transform:uppercase;background:rgba(0,217,255,.12);color:#EAF4FF;border:1px solid #00D9FF;cursor:pointer;box-shadow:0 0 22px rgba(0,217,255,.28),inset 0 0 14px rgba(0,217,255,.16);transition:background .15s,box-shadow .15s}
.evbtn2:hover{background:rgba(0,217,255,.26);box-shadow:0 0 34px rgba(0,217,255,.5),inset 0 0 18px rgba(0,217,255,.25)}.evbtn2:focus-visible{outline:2px solid #EAF4FF;outline-offset:3px}
"""

def stage_html(inner, rm=True, click=True, extra=""):
    return '<div id="stage" class="stage %s" style="%s">%s</div>' % ("@@RM@@" if rm else "", extra, inner)

def soft_css(): return STAGE_CSS

DC_SCRIPT = r"""@@AUDIO@@
@@ENGINE@@
const W = @@W@@, H = @@H@@;
const SCENE = @@SCENE@@;
class Component extends DCLogic {
  componentDidMount() { this._unl = () => LUA.unlock(); document.addEventListener('pointerdown', this._unl); this._boot(); }
  componentWillUnmount() { if (this._fx) this._fx.stop(); document.removeEventListener('pointerdown', this._unl); }
  _boot() {
    clearTimeout(this._bt);
    this._bt = setTimeout(() => {
      const cv = document.getElementById('fxcv'); if (!cv) return; if (this._fx) this._fx.stop();
      const st = this.state || {}; const red = (st.motion !== undefined ? st.motion : 'normal') === 'reduced';
      this._fx = LUFX(cv, W, H, SCENE(W, H), { reduced: red, stage: document.getElementById('stage') });
    }, 90);
  }
  _again(extra) { LUA.unlock(); this.setState(Object.assign({ run: false }, extra || {})); setTimeout(() => { this.setState({ run: true }); this._boot(); }, 80); }
  renderVals() {
    @@MJ@@
    LUA.mute(muted);
    const s = this.state || {}; const reduced = (s.motion !== undefined ? s.motion : 'normal') === 'reduced';
    return {
      @@MV@@,
      run: s.run !== false, rm: reduced ? 'rm' : '', cont: () => this._again(),
      views: [
        { label: 'REPLAY', cls: '', pick: () => this._again() },
        { label: 'MOTION: NORMAL', cls: reduced ? '' : 'on', pick: () => this._again({ motion: 'normal' }) },
        { label: 'MOTION: REDUCED', cls: reduced ? 'on' : '', pick: () => this._again({ motion: 'reduced' }) }
      ]
    };
  }
}"""

def dc_page(title, stage, scene_js, css_extra, cues, scrim="rgba(2,8,23,.72)", cid="hx-fx00", W=1440, H=900, phone=False):
    stage_dc = stage.replace("@@RM@@", "{{rm}}").replace("@@CLICK@@", 'onClick="{{cont}}"')
    inner = ('<sc-if value="{{run}}" hint-placeholder-val="{{ true }}">' + stage_dc + '</sc-if>'
             '<canvas id="fxcv" style="position:absolute;left:0;top:0;width:%dpx;height:%dpx;pointer-events:none"></canvas>' % (W, H) +
             '<div class="cue">%s</div>' % cues + (strip("views", "CANVAS ONLY", 3).replace("display:flex;justify-content:center", "display:flex;flex-wrap:wrap;justify-content:center") if phone else strip("views", "CANVAS ONLY · CLICK ONCE FOR SOUND", 3)))
    shell = page_shell(inner, cid, W=W, H=H, top="", scrimcss=scrim, mute=((8, 0) if phone else (40, 12)))
    logic = (DC_SCRIPT.replace("@@AUDIO@@", AUDIO_JS).replace("@@ENGINE@@", ENGINE_JS).replace("@@W@@", str(W)).replace("@@H@@", str(H))
             .replace("@@SCENE@@", scene_js).replace("@@MJ@@", MUTE_JS).replace("@@MV@@", MUTE_VALS))
    return doc(title, W, H, ECSS + STAGE_CSS + css_extra, shell, logic)

def harness(stage, scene_js, css_extra, scrim="rgba(2,8,23,.72)", W=1440, H=900):
    st = stage.replace("@@RM@@", "").replace("@@CLICK@@", "")
    bg = "background:radial-gradient(ellipse at 50% 45%,#0b2340 0%,#061426 55%,#020817 100%)"
    hexbg = ('<div style="position:absolute;inset:0;opacity:.5;background-image:linear-gradient(60deg,#1b3a63 1px,transparent 1px),linear-gradient(120deg,#1b3a63 1px,transparent 1px);background-size:92px 160px"></div>')
    return ('<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">'
            '<style>body{margin:0;background:#020817;color:#EAF4FF;font-family:\'Space Grotesk\',sans-serif}' + BASE_CSS + ECSS + APP_CSS + STAGE_CSS + css_extra + '</style></head><body>'
            '<div style="position:relative;width:%dpx;height:%dpx;overflow:hidden;%s">%s<div style="position:absolute;inset:0;background:%s"></div>%s<canvas id="fxcv" style="position:absolute;left:0;top:0;width:%dpx;height:%dpx"></canvas></div>' % (W, H, bg, hexbg, scrim, st, W, H) +
            '<script>' + AUDIO_JS + ENGINE_JS + 'const W=%d,H=%d;const SCENE=%s;' % (W, H, scene_js) +
            'const q=new URLSearchParams(location.search);const T=parseFloat(q.get("t")||"0");const red=q.get("rm")==="1";'
            'setTimeout(()=>{LUFX(document.getElementById("fxcv"),W,H,SCENE(W,H),{seekTo:T,silent:true,stage:document.getElementById("stage"),reduced:red});'
            'document.getAnimations().forEach(a=>{try{a.pause();a.currentTime=T*1000;}catch(e){}});document.title="ready";},300);</script></body></html>')
