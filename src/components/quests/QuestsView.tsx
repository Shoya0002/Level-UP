"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { useNow } from "@/lib/useNow";
import { useGame } from "@/store/game";
import { DailyForm } from "./DailyForm";
import { DailyHead, DailyTab } from "./DailyTab";
import { SpecialHead, SpecialTab } from "./SpecialTab";

/** Quests tab: Daily | Special, chosen by ?tab= so it can be linked to and survives a refresh. */
export function QuestsView() {
  const router = useRouter();
  const tab = useSearchParams().get("tab") === "special" ? "special" : "daily";
  const game = useGame((s) => s.game);
  const clock = useNow();
  const now = clock || game.now;
  const [newDaily, setNewDaily] = useState(false);
  const [newSpecial, setNewSpecial] = useState(false);
  const [live, setLive] = useState("");
  const [picked, setPicked] = useState("");
  const go = (t: "daily" | "special") => router.replace(t === "daily" ? "/quests" : "/quests?tab=special", { scroll: false });

  return (
    <div className="qs">
      <div className="qs-head">
        <div className="lu-sub" role="tablist" aria-label="Quest type">
          <button type="button" role="tab" id="tab-daily" aria-selected={tab === "daily"} aria-controls="panel" onClick={() => go("daily")}>Daily</button>
          <button type="button" role="tab" id="tab-special" className="is-special" aria-selected={tab === "special"} aria-controls="panel" onClick={() => go("special")}>Special</button>
        </div>
        {tab === "daily" ? <DailyHead now={now} onNew={() => setNewDaily(true)} /> : <SpecialHead onNew={() => setNewSpecial(true)} />}
      </div>
      <div id="panel" role="tabpanel" aria-labelledby={`tab-${tab}`}>
        {tab === "daily" ? (
          <DailyTab onNew={() => setNewDaily(true)} picked={picked} setPicked={setPicked} />
        ) : (
          <SpecialTab now={now} newOpen={newSpecial} onNew={() => setNewSpecial(true)} onCloseNew={() => setNewSpecial(false)} />
        )}
      </div>
      {newDaily && (
        <DailyForm onClose={() => setNewDaily(false)} onSaved={(id, name) => { setNewDaily(false); setPicked(id); setLive(`${name} added. It starts tomorrow.`); }} />
      )}
      <div className="sr" role="status" aria-live="polite">{live}</div>
    </div>
  );
}
