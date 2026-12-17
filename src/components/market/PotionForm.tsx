"use client";

import { useState } from "react";
import { ChevronDown } from "lucide-react";
import { POTION_CATEGORIES, POTION_PRICE_MAX, RANK_ORDER, type RankId } from "@/lib/game/rules";
import { MAX_POTION_NAME, MAX_POTION_RULE, MIN_POTION_NAME, validPrice } from "@/lib/game/potions";
import type { Potion } from "@/lib/game/types";
import { Sheet } from "@/components/ui/Layer";
import { Field } from "@/components/quests/shared";
import { useGame } from "@/store/game";

const RANKS_DESC: RankId[] = [...RANK_ORDER].reverse();

/** Create a potion (no `potion`) or edit a listed one. */
export function PotionForm({ potion, onClose, onSaved }: { potion?: Potion; onClose: () => void; onSaved: (name: string) => void }) {
  const add = useGame((s) => s.addPotion);
  const change = useGame((s) => s.changePotion);
  const [name, setName] = useState(potion?.name ?? "");
  const [rank, setRank] = useState<RankId | "">(potion?.rank ?? "");
  const [cost, setCost] = useState(potion ? String(potion.price) : "");
  const [category, setCategory] = useState(potion?.category ?? "");
  const [rule, setRule] = useState(potion?.rule ?? "");
  const short = name.length > 0 && name.trim().length < MIN_POTION_NAME;
  const n = Number(cost);
  const costBad = cost !== "" && !validPrice(n);
  const valid = name.trim().length >= MIN_POTION_NAME && rank !== "" && validPrice(n) && category !== "" && rule.trim().length >= 2;

  const save = () => {
    if (!valid || !rank) return;
    const input = { name, rank, price: n, category, rule };
    const err = potion ? change(potion.id, input) : add(input);
    if (!err) onSaved(name.trim());
  };

  return (
    <Sheet
      title={potion ? "Edit potion" : "Create potion"}
      labelId="pf-title"
      onClose={onClose}
      foot={<>
        <button type="button" className="lu-btn lu-btn--sm" style={{ flex: 1 }} disabled={!valid} onClick={save}>{potion ? "Save potion" : "Create potion"}</button>
        <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={onClose}>Cancel</button>
      </>}
    >
      <form className="qf" onSubmit={(e) => { e.preventDefault(); save(); }}>
        <Field id="pf-name" label="Potion name" error={short ? "NAME IS TOO SHORT" : undefined}>
          <input id="pf-name" className={`lu-input${short ? " is-error" : ""}`} value={name} maxLength={MAX_POTION_NAME} placeholder="Enter a potion name" autoComplete="off" aria-invalid={short} onChange={(e) => setName(e.target.value)} />
        </Field>
        <div className="lu-field fw">
          <span className="lu-label" id="pf-rank">Rank</span>
          <div className="lu-chips" role="group" aria-labelledby="pf-rank">
            {RANKS_DESC.map((r) => (
              <button key={r} type="button" className="lu-chip" aria-pressed={rank === r} aria-label={`Rank ${r}`} onClick={() => setRank(r)}>{r}</button>
            ))}
          </div>
        </div>
        <Field id="pf-cost" label="Cost" error={costBad ? "INVALID COST" : undefined} help={`1 to ${POTION_PRICE_MAX.toLocaleString("en-US")} Drachmae.`}>
          <div className={`lu-affix${costBad ? " is-error" : ""}`}>
            <input id="pf-cost" className={`lu-input${costBad ? " is-error" : ""}`} inputMode="numeric" value={cost} placeholder="0" aria-invalid={costBad} onChange={(e) => setCost(e.target.value.replace(/[^0-9]/g, "").slice(0, 4))} />
            <span className="lu-unit" aria-hidden="true">DR</span>
          </div>
        </Field>
        <Field id="pf-cat" label="Category">
          <div className="lu-selectwrap">
            <select id="pf-cat" className="lu-select" value={category} onChange={(e) => setCategory(e.target.value)}>
              <option value="">Select a category</option>
              {POTION_CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
            <ChevronDown size={20} aria-hidden />
          </div>
        </Field>
        <Field id="pf-rule" label="Usage rule" help="For example: Use anytime. Weekends only.">
          <input id="pf-rule" className="lu-input" value={rule} maxLength={MAX_POTION_RULE} placeholder="When and how it can be used" autoComplete="off" onChange={(e) => setRule(e.target.value)} />
        </Field>
        <div className="cap qf-note">POTIONS ARE FREE TO CREATE. YOU PAY DRACHMAE ONLY WHEN YOU BUY ONE.</div>
      </form>
    </Sheet>
  );
}
