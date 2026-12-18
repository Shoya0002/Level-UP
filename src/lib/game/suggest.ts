import { summariseDomain } from "./history";
import { overallProgress } from "./levels";
import { rankForLevel } from "./ranks";
import { xpToNextLevel } from "./rules";
import type { GameState } from "./types";

/** SYSTEM SUGGESTS: up to three plain hints for one domain. PLACEHOLDER rules, to be replaced by the real ones later. */
export function suggestionsFor(g: GameState, domainId: string, now: number): string[] {
  const d = g.domains.find((x) => x.id === domainId);
  if (!d) return [];
  const out: string[] = [];
  const s = summariseDomain(g, domainId, now);
  const avg = overallProgress(g.domains).level;
  const dailies = g.dailyQuests.filter((q) => q.domainId === domainId).length;
  const specials = g.specialQuests.some((q) => q.domainId === domainId && (q.status === "active" || q.status === "inactive"));
  if (dailies === 0) out.push(`${d.name} has no daily quests. Add a rank E quest to start growing it.`);
  if (d.level < avg) out.push(`${d.name} is below your overall level. One rank C quest a week would close the gap.`);
  const toNext = xpToNextLevel(d.level) - d.xp;
  if (d.level < 100 && d.xp > 0 && toNext <= xpToNextLevel(d.level) / 4) out.push(`${d.name} is close to level ${d.level + 1}. Only ${toNext} XP to go.`);
  if (s.lost > 0 && s.lost * 4 >= s.gained) out.push(`You lost ${s.lost} XP here in the last 30 days. A lighter rank E quest may be easier to keep.`);
  if (!specials) out.push(`A special quest in ${d.name} would pay well. Rank ${rankForLevel(d.level)} fits this domain's level.`);
  if (out.length === 0) out.push(`${d.name} is steady. Keep your daily quests going.`);
  return out.slice(0, 3);
}
