"use client";

import { useEffect } from "react";
import { riskState } from "@/lib/game/day";
import { pendingDailies } from "@/lib/game/quests";
import { AMBER_WINDOW_MS } from "@/lib/game/rules";
import { useGame } from "@/store/game";

/** Browser notifications (only while the app is open in a tab: there is no background service in v0.1). Each fires once per day. */
function notify(sent: Set<string>, now: number) {
  if (typeof Notification === "undefined" || Notification.permission !== "granted") return;
  const { game } = useGame.getState();
  const { questReminders, warnings } = game.settings;
  const day = String(game.dayEndsAt);
  const left = game.dayEndsAt - now;
  const pending = pendingDailies(game).length;
  if (questReminders && pending > 0 && left <= AMBER_WINDOW_MS && !sent.has(`r${day}`)) {
    sent.add(`r${day}`);
    new Notification("LevelUp", { body: `${pending} daily quest${pending === 1 ? "" : "s"} still pending. The day ends soon.` });
  }
  const risk = riskState(game, now);
  if (warnings && risk.tone !== "none" && !sent.has(`w${day}${risk.tone}`)) {
    sent.add(`w${day}${risk.tone}`);
    new Notification("LevelUp", { body: risk.tone === "red" ? `Warning: failing today would drop you to level ${risk.lowerLevel}.` : `${risk.riskXp} XP is at risk today.` });
  }
}

/** When the clock passes the day-end time while the app is open, the day ends (penalties, report, fresh quest list). */
export function DayWatcher() {
  const runEndDay = useGame((s) => s.runEndDay);
  const expireQuests = useGame((s) => s.expireQuests);
  useEffect(() => {
    const sent = new Set<string>();
    const id = window.setInterval(() => {
      const { game } = useGame.getState();
      if (game.onboarded && Date.now() >= game.dayEndsAt && !game.pendingReport) runEndDay();
      if (game.onboarded) {
        expireQuests();
        notify(sent, Date.now());
      }
    }, 1000);
    return () => window.clearInterval(id);
  }, [runEndDay, expireQuests]);
  return null;
}
