import type { RankId } from "@/lib/game/rules";
import { RANK_ORDER } from "@/lib/game/rules";

// Flat-top... pointy-top hexagon from the approved design system. Rank E lights 1 edge, S lights all 6.
const PTS: [number, number][] = [[12, 1.5], [21.5, 7], [21.5, 17], [12, 22.5], [2.5, 17], [2.5, 7]];

/** SVG markup (also used by the event overlays, which are filled as HTML strings). */
export function rankBadgeSvg(letter: string, size: number): string {
  const lit = Math.max(1, RANK_ORDER.indexOf(letter as RankId) + 1);
  const edges = Array.from({ length: lit }, (_, i) => {
    const a = PTS[i];
    const b = PTS[(i + 1) % 6];
    return `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" style="stroke:var(--accent)" stroke-width="2" stroke-linecap="round"/>`;
  }).join("");
  const poly = PTS.map((p) => p.join(",")).join(" ");
  const fill = letter === "S" ? "var(--accent-fill)" : "var(--bg-panel)";
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" role="img" aria-label="Rank ${letter}" style="flex:none"><polygon points="${poly}" style="fill:${fill};stroke:var(--border-disabled)" stroke-width="1.6"/>${edges}<text x="12" y="16" text-anchor="middle" style="font:700 11px var(--font-display);fill:var(--text-primary)">${letter}</text></svg>`;
}

export function RankBadge({ rank, size = 32 }: { rank: RankId; size?: number }) {
  return <span style={{ display: "inline-flex" }} dangerouslySetInnerHTML={{ __html: rankBadgeSvg(rank, size) }} />;
}
