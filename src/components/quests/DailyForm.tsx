"use client";

import { useState } from "react";
import { DAILY_DRACHMAE, DAILY_RANKS, DAILY_XP, type RankId } from "@/lib/game/rules";
import { MAX_NAME, MIN_NAME } from "@/lib/game/special";
import { Sheet } from "@/components/ui/Layer";
import { useGame } from "@/store/game";
import { DomainSelect, Field, SystemPanel } from "./shared";

export function DailyForm({ onClose, onSaved }: { onClose: () => void; onSaved: (id: string, name: string) => void }) {
  const domains = useGame((s) => s.game.domains);
  const add = useGame((s) => s.addDaily);
  const [name, setName] = useState("");
  const [rank, setRank] = useState<RankId | "">("");
  const [domainId, setDomainId] = useState("");
  const short = name.length > 0 && name.trim().length < MIN_NAME;
  const valid = name.trim().length >= MIN_NAME && rank !== "" && domainId !== "";
  const xp = rank ? DAILY_XP[rank] ?? 0 : 0;
  const dr = rank ? DAILY_DRACHMAE[rank] ?? 0 : 0;

  const save = () => {
    if (!valid || !rank) return;
    const before = useGame.getState().game.dailyQuests.map((q) => q.id);
    if (add({ name, domainId, rank })) return;
    const created = useGame.getState().game.dailyQuests.find((q) => !before.includes(q.id));
    if (created) onSaved(created.id, created.name);
  };

  return (
    <Sheet
      title="New daily quest"
      labelId="nd-title"
      onClose={onClose}
      foot={<>
        <button type="button" className="lu-btn lu-btn--sm" style={{ flex: 1 }} disabled={!valid} onClick={save}>Save quest</button>
        <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={onClose}>Cancel</button>
      </>}
    >
      <form className="qf" onSubmit={(e) => { e.preventDefault(); save(); }}>
        <Field id="nd-name" label="Quest name" error={short ? "NAME IS TOO SHORT" : undefined}>
          <input id="nd-name" className={`lu-input${short ? " is-error" : ""}`} value={name} maxLength={MAX_NAME} placeholder="Enter a quest name" autoComplete="off" aria-invalid={short} onChange={(e) => setName(e.target.value)} />
        </Field>
        <div className="lu-field fw">
          <span className="lu-label" id="nd-rank">Rank</span>
          <div className="lu-seg" role="radiogroup" aria-labelledby="nd-rank" style={{ display: "flex", width: "100%" }}>
            {[...DAILY_RANKS].map((r) => (
              <button key={r} type="button" role="radio" aria-checked={rank === r} style={{ flex: 1 }} onClick={() => setRank(r)}>{r}</button>
            ))}
          </div>
          <div className="lu-help">Daily quests use ranks C, D and E.</div>
        </div>
        <Field id="nd-domain" label="Domain"><DomainSelect id="nd-domain" domains={domains} value={domainId} onChange={setDomainId} /></Field>
        <SystemPanel empty="Choose a rank to see the reward and the penalty.">
          {rank && (
            <div className="qf-sys__row"><span>+{xp} XP</span><span style={{ color: "var(--danger)" }}>−{xp} XP IF FAILED</span><span>+{dr} DR</span></div>
          )}
        </SystemPanel>
        <div className="cap qf-note">STARTS TOMORROW. DAILY QUESTS CAN NOT BE PAUSED OR DELETED.</div>
      </form>
    </Sheet>
  );
}
