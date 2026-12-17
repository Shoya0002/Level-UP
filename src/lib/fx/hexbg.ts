// @ts-nocheck -- verbatim port of the approved canvas component (design-tools/ds/project/components/HexBackground/hexbg.js).
// Only the wrapper changed: a module export instead of a window global. Wave speed is the approved one (8/1.3 s).
// Usage: const stop = startHexBg(canvas, { w, h, r, ox, oy }); call stop() on unmount.
export interface HexBgOptions {
  w: number; h: number;
  /** hexagon radius (46 desktop, 34 phone) */
  r?: number;
  /** wave origin as a fraction of the width / height */
  ox?: number; oy?: number; cy?: number;
  frame?: number; clear?: number;
  /** '1' freezes the background to one still frame */
  still?: "0" | "1";
  /** '1' plays the 5 s boot loop */
  boot?: "0" | "1";
}
export function startHexBg(canvas: HTMLCanvasElement | null, opts: HexBgOptions): () => void {
  var state = { raf: 0 };
  (function () {
    const p = opts || {};
    const num = (v, d) => { const x = parseFloat(v); return isNaN(x) ? d : x; };
    const W = num(p.w, 1440), H = num(p.h, 900), R = num(p.r, 46), S = Math.sqrt(3) * R;
    const CX = W / 2, CY = H * num(p.cy, 0.5);
    const OX = num(p.ox, 0.5) * W, OY = num(p.oy, 0.5) * H;
    const RF = num(p.frame, 0), CLR = num(p.clear, 0), BOOT = p.boot === '1';
    const c = canvas; if (!c) return function(){};
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    c.width = W * dpr; c.height = H * dpr;
    const g = c.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const reduce = p.still === '1' || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

    // ---- geometry (computed once) ----
    const nodes = [], nmap = {}, emap = {}, raw = [];
    const nid = (x, y) => { const k = Math.round(x * 4) + ',' + Math.round(y * 4); if (nmap[k] === undefined) { nmap[k] = nodes.length; nodes.push([x, y]); } return nmap[k]; };
    const NI = Math.ceil(W / 2 / (1.5 * R)) + 2, NJ = Math.ceil(H / S) + 2;
    for (let i = -NI; i <= NI; i++) for (let j = -NJ; j <= NJ; j++) {
      const cx = CX + 1.5 * R * i, cy = CY + S * (j + ((i & 1) ? 0.5 : 0));
      if (cx < -R * 2 || cx > W + R * 2 || cy < -R * 2 || cy > H + R * 2) continue;
      const ids = [];
      for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; ids.push(nid(cx + R * Math.cos(a), cy + R * Math.sin(a))); }
      for (let k = 0; k < 6; k++) { const a = ids[k], b = ids[(k + 1) % 6]; const key = Math.min(a, b) + '_' + Math.max(a, b); if (!emap[key]) { emap[key] = 1; raw.push([a, b]); } }
    }
    const inHex = (x, y, r) => { const dx = Math.abs(x - CX), dy = Math.abs(y - CY), h = r * Math.sqrt(3) / 2; return dy <= h && dx * Math.sqrt(3) / 2 + dy * 0.5 <= h; };
    const cleared = (x, y) => RF > 0 ? inHex(x, y, RF + R * 0.2) : (CLR > 0 && Math.hypot(x - CX, y - CY) < CLR);
    const E = [], alive = new Set(), adj = {};
    raw.forEach(([a, b]) => {
      const [x1, y1] = nodes[a], [x2, y2] = nodes[b], mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
      if (cleared(mx, my)) return;
      E.push({ x1, y1, x2, y2, mx, my, w: 0 }); alive.add(a); alive.add(b);
      (adj[a] = adj[a] || []).push(b); (adj[b] = adj[b] || []).push(a);
    });
    const frameE = [];
    if (RF > 0) {
      const fv = []; for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; fv.push([CX + RF * Math.cos(a), CY + RF * Math.sin(a)]); }
      for (let k = 0; k < 6; k++) { const [x1, y1] = fv[k], [x2, y2] = fv[(k + 1) % 6]; frameE.push({ x1, y1, x2, y2, mx: (x1 + x2) / 2, my: (y1 + y2) / 2, w: 1 }); }
      for (let k = 0; k < 6; k++) {
        const a = k * Math.PI / 3, tx = CX + (RF + R * 1.6) * Math.cos(a), ty = CY + (RF + R * 1.6) * Math.sin(a);
        let best = -1, bd = 1e9;
        alive.forEach(id => { const [x, y] = nodes[id]; if (Math.hypot(x - CX, y - CY) < RF + R * 0.5) return; const d = Math.hypot(x - tx, y - ty); if (d < bd) { bd = d; best = id; } });
        if (best >= 0) { const [x2, y2] = nodes[best], [x1, y1] = fv[k]; frameE.push({ x1, y1, x2, y2, mx: (x1 + x2) / 2, my: (y1 + y2) / 2, w: 2 }); }
      }
    }
    const ALL = E.concat(frameE);
    const maxD = Math.hypot(Math.max(OX, W - OX), Math.max(OY, H - OY));

    // ---- static base layer (edges + nodes, faded toward the bottom) ----
    const bc = document.createElement('canvas'); bc.width = W * dpr; bc.height = H * dpr;
    const b = bc.getContext('2d'); b.setTransform(dpr, 0, 0, dpr, 0, 0);
    b.strokeStyle = 'rgba(47,140,255,.28)'; b.lineWidth = 1.2; b.beginPath();
    E.forEach(e => { b.moveTo(e.x1, e.y1); b.lineTo(e.x2, e.y2); }); b.stroke();
    b.fillStyle = 'rgba(130,195,255,.5)'; b.beginPath();
    alive.forEach(id => { const [x, y] = nodes[id]; b.moveTo(x + 1.6, y); b.arc(x, y, 1.6, 0, 6.2832); }); b.fill();
    b.globalCompositeOperation = 'destination-in';
    const gr = b.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,.2)');
    b.fillStyle = gr; b.fillRect(0, 0, W, H);

    // ---- particles + pulses state ----
    const P = []; for (let i = 0; i < 28; i++) P.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - 0.5) * 8, vy: -2 - Math.random() * 6, r: 0.6 + Math.random() * 1.1, a: 0.12 + Math.random() * 0.25 });
    const aliveArr = Array.from(alive);
    let pulse = null, nextPulse = 2.5 + Math.random() * 3;
    const mkPulse = (t) => {
      let n = aliveArr[(Math.random() * aliveArr.length) | 0], prev = -1; const path = [n];
      for (let s = 0; s < 3; s++) { const o = (adj[n] || []).filter(x => x !== prev); if (!o.length) break; const nx = o[(Math.random() * o.length) | 0]; prev = n; n = nx; path.push(n); }
      return { path, t0: t };
    };
    const T = 8 / 1.3, BAND = 120, fade = y => 1 - 0.6 * (y / H);
    let t0 = null, last = 0;

    const draw = (ts) => {
      if (t0 === null) t0 = ts;
      if (document.hidden) { state.raf = requestAnimationFrame(draw); return; }
      const t = reduce ? 2.4 : (ts - t0) / 1000, dt = Math.min(0.05, t - last); last = t;
      g.clearRect(0, 0, W, H);
      let ph = 0, rr = 1e9, ga = 1;
      if (BOOT) { ph = ((ts - t0) / 1000) % 5; rr = ph < 2.8 ? 0 : (ph < 3.8 ? (ph - 2.8) * maxD * 1.05 : 1e9); ga = ph > 4.6 ? Math.max(0, 1 - (ph - 4.6) / 0.4) : 1; }
      if (BOOT && rr <= 0) { state.raf = requestAnimationFrame(draw); return; }
      g.save(); g.globalAlpha = ga;
      if (rr < 1e8) { g.beginPath(); g.arc(CX, CY, rr, 0, 6.2832); g.clip(); }
      g.drawImage(bc, 0, 0, W, H);
      const tw = BOOT ? Math.max(0, ph - 3.3) : t;
      const front = ((tw % T) / T) * (maxD + 2 * BAND) - BAND;
      g.lineCap = 'round';
      for (let i = 0; i < ALL.length; i++) {
        const e = ALL[i], d = Math.hypot(e.mx - OX, e.my - OY) - front, f = fade(e.my);
        const bb = Math.exp(-(d * d) / (BAND * BAND));
        const base = e.w ? (e.w === 2 ? 0.5 : 0.62) : 0;
        const k = Math.min(1, base + bb);
        if (k < 0.04) continue;
        g.beginPath(); g.moveTo(e.x1, e.y1); g.lineTo(e.x2, e.y2);
        if (e.w) { g.strokeStyle = 'rgba(0,217,255,' + (0.1 * k) + ')'; g.lineWidth = 7; g.stroke(); }
        else if (bb > 0.12) { g.strokeStyle = 'rgba(0,217,255,' + (0.1 * bb * f) + ')'; g.lineWidth = 4; g.stroke(); g.beginPath(); g.moveTo(e.x1, e.y1); g.lineTo(e.x2, e.y2); }
        g.strokeStyle = 'rgba(' + (e.w ? '0,217,255' : '25,191,255') + ',' + (e.w ? k : 0.85 * bb * f) + ')'; g.lineWidth = e.w ? 1.8 : 1.4; g.stroke();
      }
      // lit nodes along the wave
      alive.forEach(id => {
        const x = nodes[id][0], y = nodes[id][1], d = Math.hypot(x - OX, y - OY) - front, bb = Math.exp(-(d * d) / (BAND * BAND));
        if (bb < 0.35) return; const f = fade(y);
        g.fillStyle = 'rgba(0,217,255,' + (0.1 * bb * f) + ')'; g.beginPath(); g.arc(x, y, 6, 0, 6.2832); g.fill();
        g.fillStyle = 'rgba(180,240,255,' + (0.9 * bb * f) + ')'; g.beginPath(); g.arc(x, y, 2, 0, 6.2832); g.fill();
      });
      if (!reduce) {
        // particles
        g.fillStyle = '#9FD6FF';
        for (let i = 0; i < P.length; i++) { const q = P[i]; q.x += q.vx * dt; q.y += q.vy * dt; if (q.y < -5) q.y = H + 5; if (q.x < -5) q.x = W + 5; if (q.x > W + 5) q.x = -5; g.globalAlpha = q.a; g.beginPath(); g.arc(q.x, q.y, q.r, 0, 6.2832); g.fill(); }
        g.globalAlpha = 1;
        // energy pulses
        if (!pulse && t > nextPulse) pulse = mkPulse(t);
        if (pulse) {
          const tt = t - pulse.t0, fo = Math.max(0, 1 - tt / 2.4);
          if (fo <= 0) { pulse = null; nextPulse = t + 4 + Math.random() * 4; }
          else {
            const pa = pulse.path, flash = Math.max(0, 1 - tt / 0.6);
            g.fillStyle = 'rgba(0,217,255,' + (0.5 * flash) + ')'; g.beginPath(); g.arc(nodes[pa[0]][0], nodes[pa[0]][1], 10 + 8 * (1 - flash), 0, 6.2832); g.fill();
            for (let s = 0; s < pa.length - 1; s++) {
              const q = Math.max(0, Math.min(1, (tt / 1.6) * 3 - s)); if (q <= 0) continue;
              const A = nodes[pa[s]], B = nodes[pa[s + 1]], hx = A[0] + (B[0] - A[0]) * q, hy = A[1] + (B[1] - A[1]) * q;
              g.strokeStyle = 'rgba(0,217,255,' + (0.9 * fo) + ')'; g.lineWidth = 2; g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(hx, hy); g.stroke();
              if (q < 1) { g.fillStyle = 'rgba(200,245,255,' + fo + ')'; g.beginPath(); g.arc(hx, hy, 2.6, 0, 6.2832); g.fill(); }
            }
          }
        }
        g.restore();
        state.raf = requestAnimationFrame(draw);
      }
    };
    state.raf = requestAnimationFrame(draw);
  })();
  return function () { cancelAnimationFrame(state.raf); };
}
