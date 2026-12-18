"use client";

import { useState } from "react";
import { AlertTriangle, ChevronDown, Lock } from "lucide-react";
import { chestRangeFor, RANK_ORDER, SPECIAL_DURATIONS, type RankId } from "@/lib/game/rules";
import { MAX_NAME, MIN_NAME, specialRanks, specialXp } from "@/lib/game/special";
import type { SpecialQuest } from "@/lib/game/types";
import { Sheet } from "@/components/ui/Layer";
import { useGame } from "@/store/game";
import { DomainSelect, Field, fmtRange, SystemPanel } from "./shared";

/** Create (no `quest`) or edit a saved special quest. Edit keeps the rank from going down. */
export function SpecialForm({ quest, onClose, onSaved }: { quest?: SpecialQuest; onClose: () => void; onSaved: (name: string) => void }) {
  const game = useGame((s) => s.game);
  const add = useGame((s) => s.addSpecial);
  const edit = useGame((s) => s.editQuest);
  const [name, setName] = useState(quest?.name ?? "");
  const [domainId, setDomainId] = useState(quest?.domainId ?? "");
  const [rank, setRank] = useState<RankId | "">(quest?.rank ?? "");
  const [days, setDays] = useState(quest ? String(quest.durationDays) : "");
  const ranks = specialRanks(game, domainId);
  const nDays = Number(days) || 1;
  const floor = quest ? RANK_ORDER.indexOf(quest.rank) : 0;
  const short = name.length > 0 && name.trim().length < MIN_NAME;
  const valid = name.trim().length >= MIN_NAME && rank !== "" && domainId !== "" && days !== "";
  const challenge = ranks.find((r) => r.rank === rank)?.challenge ?? false;

  /** Each domain has its own rank, so changing the domain can close the rank that was chosen. */
  const pickDomain = (id: string) => {
    setDomainId(id);
    if (rank && !specialRanks(game, id).find((r) => r.rank === rank)?.open) setRank("");
  };

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const save = async () => {
    if (!valid || !rank || busy) return;
    const input = { name, domainId, rank, days: Number(days) };
    setBusy(true);
    const err = await (quest ? edit(quest.id, input) : add(input));
    setBusy(false);
    if (err) setError(err);
    else onSaved(name.trim());
  };

  return (
    <Sheet
      title={quest ? "Edit special quest" : "New special quest"}
      labelId="ns-title"
      onClose={onClose}
      foot={<>
        <button type="button" className="lu-btn lu-btn--sm" style={{ flex: 1 }} disabled={!valid || busy} onClick={() => void save()}>Save quest</button>
        <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={onClose}>Cancel</button>
      </>}
    >
      <form className="qf" onSubmit={(e) => { e.preventDefault(); void save(); }}>
        <Field id="ns-name" label="Quest name" error={short ? "NAME IS TOO SHORT" : undefined}>
          <input id="ns-name" className={`lu-input${short ? " is-error" : ""}`} value={name} maxLength={MAX_NAME} placeholder="Enter a quest name" autoComplete="off" aria-invalid={short} onChange={(e) => setName(e.target.value)} />
        </Field>
        <Field id="ns-domain" label="Domain"><DomainSelect id="ns-domain" domains={game.domains} value={domainId} onChange={pickDomain} /></Field>
        <div className="lu-field fw">
          <span className="lu-label" id="ns-rank">Rank</span>
          <div className="lu-chips" role="group" aria-labelledby="ns-rank">
            {ranks.map((r, i) => {
              const off = !r.open || i < floor;
              return (
                <button key={r.rank} type="button" className="lu-chip" aria-pressed={rank === r.rank} disabled={off} aria-label={!r.open ? `Rank ${r.rank}, locked` : `Rank ${r.rank}`} onClick={() => setRank(r.rank)}>
                  {!r.open && <Lock size={12} aria-hidden />}{r.rank}
                </button>
              );
            })}
          </div>
          <div className="lu-help">{domainId === "" ? "Choose a domain first. Each domain has its own rank." : `${ranks.filter((r) => r.open).map((r) => r.rank).join(", ")} are open in this domain. Higher ranks unlock as the domain levels up. The rank just above the domain's is a CHALLENGE. Rank can not be lowered after creation.`}</div>
          {challenge && <span className="lu-badge lu-badge--warning" style={{ alignSelf: "flex-start", marginTop: 4 }}>Challenge · one above your rank</span>}
        </div>
        <Field id="ns-days" label="Duration">
          <div className="lu-selectwrap">
            <select id="ns-days" className="lu-select" value={days} onChange={(e) => setDays(e.target.value)}>
              <option value="">Select a duration</option>
              {SPECIAL_DURATIONS.map((d) => <option key={d} value={d}>{d} {d === 1 ? "day" : "days"}</option>)}
            </select>
            <ChevronDown size={20} aria-hidden />
          </div>
        </Field>
        <SystemPanel empty="Choose a rank (and a duration) to see the reward, the penalty and the chest.">
          {rank && (
            <div className="qf-sys__row">
              <span>+{specialXp(rank, nDays)} XP</span>
              <span style={{ color: "var(--danger)" }}>−{specialXp(rank, nDays)} XP IF FAILED</span>
              <span style={{ color: "var(--special)" }}>CHEST {fmtRange(...chestRangeFor(rank, nDays))} DR</span>
            </div>
          )}
        </SystemPanel>
        <div className="cap qf-note">SAVED AS INACTIVE. THE TIMER STARTS ONLY WHEN YOU ACCEPT THE CONTRACT.</div>
        {error && <div className="lu-msg" role="alert"><AlertTriangle size={16} aria-hidden />{error.toUpperCase()}</div>}
      </form>
    </Sheet>
  );
}
