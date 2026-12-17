/** Fills {{tokens}} in an overlay's stage HTML. Text values are escaped; keys in RAW are trusted HTML built here. */
const ESC: Record<string, string> = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
export const escapeHtml = (s: string) => s.replace(/[&<>"']/g, (c) => ESC[c]);

const RAW = new Set(["segs", "rm", "statics"]);

export type OverlayParams = Record<string, string | number>;

/** `{{name}}` -> escaped value. `{{badge:56}}` -> rank badge SVG (letter = params.rankLetter). */
export function fillOverlayHtml(html: string, params: OverlayParams, badge: (letter: string, size: number) => string): string {
  return html.replace(/\{\{(\w+)(?::(\d+))?\}\}/g, (_m, key: string, size?: string) => {
    if (key === "badge") return badge(String(params.rankLetter ?? "E"), Number(size ?? 44));
    const v = params[key];
    if (v === undefined) return "";
    return RAW.has(key) ? String(v) : escapeHtml(String(v));
  });
}

/** The 25-segment XP bar of the Quest complete overlay: segments from `from` to `to` light up one by one. */
export function questSegments(litFrom: number, litTo: number): string {
  let out = "";
  for (let i = 0; i < 25; i++) {
    if (i < litFrom) out += '<i class="on"></i>';
    else if (i < litTo) out += `<i class="on" style="animation:segOn .5s ease-out ${(2.05 + (i - litFrom) * 0.14).toFixed(2)}s both"></i>`;
    else out += "<i></i>";
  }
  return out;
}

const HEX: [number, number][] = [[12, 1.5], [21.5, 7], [21.5, 17], [12, 22.5], [2.5, 17], [2.5, 7]];
// crack across the broken edge: [position along the edge, sideways offset]
const CRACK: [number, number][] = [[0.371, 0.742], [0.477, 0.141], [0.485, -0.615], [0.58, -0.82], [0.587, -1.353]];

/**
 * Geometry of the rank badge for a move between two neighbouring ranks. A rank has (index + 1) lit edges.
 * `hi` is the index of the higher rank: edges 0..hi-1 stay lit, edge `hi` is the one drawn (rank up) or broken (rank down).
 */
export function rankGeometry(hi: number): OverlayParams {
  const line = (k: number) => {
    const a = HEX[k % 6], b = HEX[(k + 1) % 6];
    return { x1: a[0], y1: a[1], x2: b[0], y2: b[1] };
  };
  let statics = "";
  for (let k = 0; k < hi; k++) {
    const l = line(k);
    statics += `<line x1="${l.x1}" y1="${l.y1}" x2="${l.x2}" y2="${l.y2}" stroke="#00D9FF" stroke-width=".7" stroke-linecap="round" style="filter:drop-shadow(0 0 .6px #00D9FF)"/>`;
  }
  const e = line(hi);
  const dx = e.x2 - e.x1, dy = e.y2 - e.y1, len = Math.hypot(dx, dy);
  const ux = dx / len, uy = dy / len, nx = -uy, ny = ux;
  const crack = CRACK.map(([t, o]) => `${(e.x1 + ux * len * t + nx * o).toFixed(2)},${(e.y1 + uy * len * t + ny * o).toFixed(2)}`).join(" ");
  return { statics, ex1: e.x1, ey1: e.y1, ex2: e.x2, ey2: e.y2, crack, mx: (e.x1 + e.x2) / 2, my: (e.y1 + e.y2) / 2 };
}
