"use client";

import { useEffect } from "react";
import { riskState } from "@/lib/game/day";
import { pendingDailies } from "@/lib/game/quests";
import { AMBER_WINDOW_MS } from "@/lib/game/rules";
import { USE_API } from "@/lib/data";
import { pushOn } from "@/lib/push";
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

/**
 * When the clock passes the day-end time (or a special quest's deadline) while the app is open, the day ends.
 * Mock: the rules run here. API: the server does it, so this asks it for the state again (also when the tab comes
 * back into view, since a phone may have slept through a day end).
 */
export function DayWatcher() {
  const runEndDay = useGame((s) => s.runEndDay);
  const expireQuests = useGame((s) => s.expireQuests);
  const refresh = useGame((s) => s.refresh);
  useEffect(() => {
    const sent = new Set<string>();
    let lastAsk = 0;
    const id = window.setInterval(() => {
      const { game, skew, loaded } = useGame.getState();
      if (!game.onboarded || !loaded) return;
      if (USE_API) {
        const t = Date.now() + skew;
        const deadlines = game.specialQuests.filter((q) => q.status === "active" && q.deadlineAt > 0).map((q) => q.deadlineAt);
        const due = Math.min(game.dayEndsAt, ...deadlines);
        // A small margin for clock differences; if the server does not think it is due yet, ask again in 5 s.
        if (t > due + 500 && Date.now() - lastAsk > 5000) { lastAsk = Date.now(); void refresh(); }
      } else {
        if (Date.now() >= game.dayEndsAt && game.pendingReports.length === 0) void runEndDay();
        void expireQuests();
      }
      // With push on, the server sends these (they also arrive when the app is closed), so the tab stays quiet.
      if (!(USE_API && pushOn())) notify(sent, Date.now());
    }, 1000);
    const onVisible = () => {
      if (USE_API && document.visibilityState === "visible" && useGame.getState().game.onboarded) void refresh();
    };
    document.addEventListener("visibilitychange", onVisible);
    return () => { window.clearInterval(id); document.removeEventListener("visibilitychange", onVisible); };
  }, [runEndDay, expireQuests, refresh]);
  return null;
}
