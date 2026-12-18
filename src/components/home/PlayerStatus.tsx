"use client";

import { overallProgress } from "@/lib/game/levels";
import type { Risk } from "@/lib/game/day";
import { rankForLevel, rankTitle } from "@/lib/game/ranks";
import { MAX_LEVEL } from "@/lib/game/rules";
import type { GameState } from "@/lib/game/types";
import { Avatar } from "@/components/ui/Avatar";
import { RankBadge } from "@/components/ui/RankBadge";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { XpBar } from "@/components/ui/XpBar";
import { EquippedTitle } from "@/components/profile/EquippedTitle";

export function PlayerStatus({ game, risk }: { game: GameState; risk: Risk }) {
  const o = overallProgress(game.domains);
  const rank = rankForLevel(o.level);
  const maxed = o.level >= MAX_LEVEL;
  const lit = Math.round((o.xp / o.need) * 25);
  const riskSegs = risk.tone === "none" ? 0 : Math.max(1, Math.min(lit, Math.round((Math.min(risk.riskXp, o.xp) / o.need) * 25)));
  const title = rankTitle(rank);
  return (
    <SystemWindow title="PLAYER STATUS" hero className="fu">
      <div className="hm-id">
        <span className="hm-av-d"><Avatar player={game.player} size={88} /></span>
        <div style={{ flex: 1, minWidth: 0 }}>
          <h1 className="hm-name">{game.player.nickname}</h1>
          <EquippedTitle game={game} />
          <div className="hm-title-row" style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 8 }}>
            <RankBadge rank={rank} size={20} />
            <span className="hm-title">{title}</span>
          </div>
        </div>
        <div className="hm-lv">
          <div className="cap">LEVEL</div>
          <b>{o.level}</b>
        </div>
      </div>
      <div className="hm-stat">
        <div><span className="cap">RANK</span><span style={{ display: "flex", alignItems: "center", gap: 10 }}><RankBadge rank={rank} size={26} /><b>{title.toUpperCase()}</b></span></div>
        <div><span className="cap">LEVEL</span><b className="big">{o.level}</b></div>
        <div><span className="cap">XP</span><b>{maxed ? "MAX" : `${o.xp} / ${o.need}`}</b></div>
      </div>
      <div className="hm-xp">
        <XpBar xp={maxed ? o.need : o.xp} max={o.need} tone={risk.tone} riskSegs={riskSegs} label={maxed ? "XP maxed" : `XP ${o.xp} of ${o.need}`} />
        <div className="cap">
          <span>{maxed ? "MAX" : `${o.xp} / ${o.need} XP`}</span>
          {maxed ? <span style={{ color: "var(--accent)" }}>MAX LEVEL</span> : <span>{o.need - o.xp} TO LEVEL {o.level + 1}</span>}
        </div>
      </div>
    </SystemWindow>
  );
}
