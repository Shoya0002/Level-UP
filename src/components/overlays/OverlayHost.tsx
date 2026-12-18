"use client";

import { useEffect, useMemo } from "react";
import type { GameEvent } from "@/lib/game/events";
import type { OverlayParams } from "@/lib/fx/overlay-html";
import { questSegments, rankGeometry } from "@/lib/fx/overlay-html";
import { RANKS, RANK_ORDER } from "@/lib/game/rules";
import { useGame } from "@/store/game";
import dynamic from "next/dynamic";

// The overlay scenes and particle engine (about 95 KB) are only downloaded when the first overlay plays.
const OverlayStage = dynamic(() => import("./OverlayStage").then((m) => m.OverlayStage), { ssr: false });

interface Built { kind: string; label: string; params: OverlayParams }

/** Turn a game event into the overlay that shows it. */
export function buildOverlay(e: GameEvent): Built {
  switch (e.type) {
    case "questComplete": {
      const litFrom = Math.round((e.xpFrom / e.xpMax) * 25);
      const litTo = Math.max(litFrom, Math.round((e.xpTo / e.xpMax) * 25));
      return {
        kind: "quest",
        label: "Quest complete",
        params: {
          name: e.questName.toUpperCase(),
          label: `DAILY QUEST · ${e.domainName.toUpperCase()}`,
          rankLetter: e.rank,
          xp: e.xp,
          dr: e.drachmae,
          xpFrom: e.xpFrom,
          xpTo: e.xpTo,
          xpMax: e.xpMax,
          toNext: e.toNext,
          nextLevel: e.nextLevel,
          segs: questSegments(litFrom, litTo),
          barIdx: (litFrom + litTo) / 2,
        },
      };
    }
    case "levelUp":
      return { kind: "levelup", label: "Level up", params: { lv: e.to, prev: e.from, nextAt: e.nextAt } };
    case "levelDown":
      return { kind: "leveldown", label: "Level down", params: { lv: e.to, prev: e.from, lost: e.lost } };
    case "rankUp":
    case "rankDown": {
      const up = e.type === "rankUp";
      const hi = RANK_ORDER.indexOf(up ? e.to : e.from);
      return {
        kind: up ? "rankup" : "rankdown",
        label: up ? "Rank up" : "Rank down",
        params: { fromL: e.from, toL: e.to, rankName: RANKS[e.to].title.toUpperCase(), ...rankGeometry(hi) },
      };
    }
    case "purchase":
      return { kind: "buy", label: "Purchase complete", params: { name: e.name.toUpperCase(), label: `${e.category.toUpperCase()} · ${e.rule.toUpperCase().replace(/\.$/, "")}`, rankLetter: e.rank, cost: e.cost, balFrom: e.balFrom, balTo: e.balTo } };
    case "potionUse":
      return { kind: "use", label: "Permission granted", params: { name: e.name.toUpperCase(), cat: e.category.toUpperCase(), rankLetter: e.rank, rule: e.rule.toUpperCase().replace(/\.$/, ""), qFrom: e.qFrom, qTo: e.qTo } };
    case "titleAcquired":
      return { kind: "title", label: "Title acquired", params: { name: e.name.toUpperCase(), line: e.line.toUpperCase().replace(/\.$/, "") } };
    case "chest":
      return { kind: "chest", label: "Special quest complete", params: { amt: e.drachmae, lo: e.lo, hi: e.hi, xp: e.xp } };
  }
}

/** Plays queued events one after the other. Waits while the Daily Report is on screen. */
export function OverlayHost() {
  const queue = useGame((s) => s.queue);
  const reportOpen = useGame((s) => s.game.pendingReports.length > 0);
  const shift = useGame((s) => s.shiftEvent);
  const head = queue[0];
  const built = useMemo(() => (head ? buildOverlay(head) : null), [head]);

  // an event with no overlay is dropped
  const skip = !!head && !built && !reportOpen;
  useEffect(() => {
    if (skip) shift();
  }, [skip, shift]);

  if (reportOpen || !head || !built) return null;
  return <OverlayStage key={queue.length + head.type} kind={built.kind} params={built.params} label={built.label} onContinue={shift} />;
}
