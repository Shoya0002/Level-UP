"use client";

import { useState } from "react";
import { AlertTriangle } from "lucide-react";
import { DAILY_DRACHMAE, DAILY_XP, type RankId } from "@/lib/game/rules";
import { dailyRanks, MAX_NAME, MIN_NAME } from "@/lib/game/special";
import { Sheet } from "@/components/ui/Layer";
import { useGame } from "@/store/game";
import { DomainSelect, Field, SystemPanel } from "./shared";

export function DailyForm({ onClose, onSaved }: { onClose: () => void; onSaved: (id: string, name: string) => void }) {
  const game = useGame((s) => s.game);
  const domains = game.domains;
  const add = useGame((s) => s.addDaily);
  const [name, setName] = useState("");
  const [rank, setRank] = useState<RankId | "">("");
  const [domainId, setDomainId] = useState("");
  const ranks = dailyRanks(game, domainId).reverse(); // C, D, E
  const short = name.length > 0 && name.trim().length < MIN_NAME;
  const valid = name.trim().length >= MIN_NAME && rank !== "" && domainId !== "";
  const xp = rank ? DAILY_XP[rank] ?? 0 : 0;
  const dr = rank ? DAILY_DRACHMAE[rank] ?? 0 : 0;

  /** Each domain has its own rank, so changing the domain can close the rank that was chosen. */
  const pickDomain = (id: string) => {
    setDomainId(id);
    if (rank && !dailyRanks(game, id).find((r) => r.rank === rank)?.open) setRank("");
  };

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const save = async () => {
    if (!valid || !rank || busy) return;
    const before = useGame.getState().game.dailyQuests.map((q) => q.id);
    setBusy(true);
    const err = await add({ name, domainId, rank });
    setBusy(false);
    if (err) { setError(err); return; }
    const created = useGame.getState().game.dailyQuests.find((q) => !before.includes(q.id));
    if (created) onSaved(created.id, created.name);
  };

  return (
    <Sheet
      title="New daily quest"
      labelId="nd-title"
      onClose={onClose}
      foot={<>
        <button type="button" className="lu-btn lu-btn--sm" style={{ flex: 1 }} disabled={!valid || busy} onClick={() => void save()}>Save quest</button>
        <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={onClose}>Cancel</button>
      </>}
    >
      <form className="qf" onSubmit={(e) => { e.preventDefault(); void save(); }}>
        <Field id="nd-name" label="Quest name" error={short ? "NAME IS TOO SHORT" : undefined}>
          <input id="nd-name" className={`lu-input${short ? " is-error" : ""}`} value={name} maxLength={MAX_NAME} placeholder="Enter a quest name" autoComplete="off" aria-invalid={short} onChange={(e) => setName(e.target.value)} />
        </Field>
        <Field id="nd-domain" label="Domain"><DomainSelect id="nd-domain" domains={domains} value={domainId} onChange={pickDomain} /></Field>
        <div className="lu-field fw">
          <span className="lu-label" id="nd-rank">Rank</span>
          <div className="lu-seg" role="radiogroup" aria-labelledby="nd-rank" style={{ display: "flex", width: "100%" }}>
            {ranks.map((r) => (
              <button key={r.rank} type="button" role="radio" aria-checked={rank === r.rank} disabled={!r.open} aria-label={r.open ? `Rank ${r.rank}` : `Rank ${r.rank}, locked`} style={{ flex: 1 }} onClick={() => setRank(r.rank)}>{r.rank}</button>
            ))}
          </div>
          <div className="lu-help">{domainId === "" ? "Choose a domain first. Each domain has its own rank." : "Daily quests use ranks C, D and E, as far as this domain's rank allows."}</div>
        </div>
        <SystemPanel empty="Choose a rank to see the reward and the penalty.">
          {rank && (
            <div className="qf-sys__row"><span>+{xp} XP</span><span style={{ color: "var(--danger)" }}>−{xp} XP IF FAILED</span><span>+{dr} DR</span></div>
          )}
        </SystemPanel>
        <div className="cap qf-note">STARTS TOMORROW. DAILY QUESTS CAN NOT BE PAUSED OR DELETED.</div>
        {error && <div className="lu-msg" role="alert"><AlertTriangle size={16} aria-hidden />{error.toUpperCase()}</div>}
      </form>
    </Sheet>
  );
}
