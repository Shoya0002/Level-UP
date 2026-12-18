"use client";

import { useState } from "react";
import { AlertTriangle, Plus, Trash2, X } from "lucide-react";
import { Modal } from "@/components/ui/Layer";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { playSound } from "@/lib/fx/audio";
import { overallProgress } from "@/lib/game/levels";
import { domainNameTaken, domainsAfterChanges, MAX_DOMAIN_NAME, pendingChange } from "@/lib/game/profile";
import { WEIGHT_MAX } from "@/lib/game/rules";
import { useGame } from "@/store/game";

const WIPES = ["Its XP and level", "Its daily and special quests", "Its stats and history", "Its special quest log entries"];

/** Add, reweight and delete domains. The overall level follows the weights live. */
export function DomainsCard() {
  const game = useGame((s) => s.game);
  const setWeight = useGame((s) => s.setWeight);
  const add = useGame((s) => s.addDomain);
  const remove = useGame((s) => s.removeDomain);
  const cancel = useGame((s) => s.cancelDomainChange);
  // the overall level when this page opened, so the change is visible as "14 → 12"
  const [base] = useState(() => overallProgress(game.domains).level);
  const [name, setName] = useState("");
  const [del, setDel] = useState<string | null>(null);
  const [live, setLive] = useState("");
  const now = overallProgress(game.domains).level;
  // changes are scheduled for the day end, so show what the overall level will be then
  const scheduled = game.pendingDomainChanges.length > 0;
  const atDayEnd = overallProgress(domainsAfterChanges(game)).level;
  const leaving = game.pendingDomainChanges.filter((c) => c.kind === "delete").length;
  const lastOne = game.domains.length - leaving <= 1;
  const dupe = name.trim().length > 0 && domainNameTaken(game.domains, name);
  const target = game.domains.find((d) => d.id === del);
  const afterDelete = target ? overallProgress(domainsAfterChanges(game).filter((d) => d.id !== target.id)).level : now;

  const [addError, setAddError] = useState("");
  const submitAdd = async () => {
    if (!name.trim() || dupe) return;
    const err = await add(name);
    if (err) { setAddError(err); return; }
    setAddError("");
    playSound("tick"); setLive(`${name.trim()} added.`); setName("");
  };

  return (
    <SystemWindow title="DOMAINS">
      <div className="pf-dtop">
        <div className="cap" style={{ letterSpacing: ".14em" }}>WEIGHT 1 TO 10. HIGHER WEIGHT MOVES YOUR OVERALL LEVEL MORE. CHANGES AND DELETIONS TAKE EFFECT AT THE NEXT DAY END.</div>
        <div className="pf-overall"><span className="cap">OVERALL LEVEL</span><b role="status" aria-label={scheduled ? `Overall level ${now}, ${atDayEnd} at day end` : `Overall level ${now}`}>{scheduled ? `${now} → ${atDayEnd} AT DAY END` : now !== base ? `${base} → ${now}` : now}</b></div>
      </div>
      <ul className="pf-doms" aria-label="Domains">
        {game.domains.map((d) => {
          const ch = pendingChange(game, d.id);
          const dying = ch?.kind === "delete";
          return (
          <li className="pf-dr" key={d.id} style={dying ? { opacity: 0.6 } : undefined}>
            <span className="pf-dr__nm">{d.name.toUpperCase()}</span>
            <span className="cap pf-dr__lv">LEVEL {d.level}</span>
            <div className="pf-pips" role="radiogroup" aria-label={`${d.name} weight ${d.weight} of ${WEIGHT_MAX}`}>
              {Array.from({ length: WEIGHT_MAX }, (_, k) => (
                <button key={k} type="button" role="radio" className={`pf-pip${k < (ch?.kind === "weight" ? ch.weight ?? d.weight : d.weight) ? " on" : ""}`} aria-label={`Weight ${k + 1}`} aria-checked={k + 1 === (ch?.kind === "weight" ? ch.weight : d.weight)} disabled={dying} onClick={() => { playSound("tick"); setWeight(d.id, k + 1); }} />
              ))}
            </div>
            <span className="pf-dr__w">{ch?.kind === "weight" ? `${d.weight}→${ch.weight}` : d.weight}</span>
            {ch ? (
              <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" aria-label={`Cancel the scheduled change for ${d.name}`} onClick={() => { cancel(d.id); setLive(`Scheduled change for ${d.name} cancelled.`); }}>{dying ? "Undo delete" : "Cancel"}</button>
            ) : (
              <button type="button" className="pf-trash" aria-label={`Delete ${d.name}`} disabled={lastOne} onClick={() => setDel(d.id)}><Trash2 size={20} aria-hidden /></button>
            )}
            {ch && <span className="cap" style={{ gridColumn: "1 / -1", letterSpacing: ".14em" }}>{dying ? "DELETES AT THE NEXT DAY END" : `WEIGHT CHANGES TO ${ch.weight} AT THE NEXT DAY END`}</span>}
          </li>
          );
        })}
      </ul>
      <form className="pf-add" onSubmit={(e) => { e.preventDefault(); void submitAdd(); }}>
        <div className="lu-field" style={{ flex: 1, minWidth: 200 }}>
          <label className="lu-label" htmlFor="pf-newdom">New domain</label>
          <input id="pf-newdom" className="lu-input" maxLength={MAX_DOMAIN_NAME} value={name} placeholder="For example: Social" autoComplete="off" onChange={(e) => setName(e.target.value.slice(0, MAX_DOMAIN_NAME))} />
        </div>
        <button type="submit" className="lu-btn lu-btn--sm lu-btn--secondary" disabled={!name.trim() || dupe}><Plus size={18} strokeWidth={2} aria-hidden /> Add domain</button>
      </form>
      {dupe && <div className="lu-msg" style={{ marginTop: 8 }} role="alert"><AlertTriangle size={16} aria-hidden />THAT DOMAIN ALREADY EXISTS</div>}
      {addError && !dupe && <div className="lu-msg" style={{ marginTop: 8 }} role="alert"><AlertTriangle size={16} aria-hidden />{addError.toUpperCase()}</div>}
      {lastOne && <p className="cap" style={{ margin: "14px 0 0", letterSpacing: ".14em", lineHeight: "18px" }}>AT LEAST ONE DOMAIN IS REQUIRED, SO THE LAST ONE CAN NOT BE DELETED.</p>}
      <div className="sr" role="status" aria-live="polite">{live}</div>

      {target && (
        <Modal title="Delete domain" role="alertdialog" bar="WARNING" onClose={() => setDel(null)}>
          <dl className="lu-modal__rows">
            <dt>Domain</dt><dd>{target.name.toUpperCase()}</dd>
            <dt>Level</dt><dd>{target.level}</dd>
            <dt>Weight</dt><dd>{target.weight}</dd>
            <dt>Overall level at day end</dt><dd>{atDayEnd} → {afterDelete}</dd>
          </dl>
          <p className="pf-wipe-t">THIS WIPES</p>
          <ul className="pf-wipe">{WIPES.map((w) => <li key={w}><X size={16} strokeWidth={2.25} aria-hidden /><span>{w}</span></li>)}</ul>
          <p className="lu-modal__warn"><AlertTriangle size={18} aria-hidden /><span>It is deleted at the next day end and can not be undone after that. Until then you can cancel it.</span></p>
          <div className="lu-modal__actions">
            <button type="button" className="pf-bd" style={{ flex: 1 }} onClick={() => { remove(target.id); setLive(`${target.name} will be deleted at the next day end.`); setDel(null); }}>Schedule deletion</button>
            <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" style={{ flex: 1, height: 50 }} data-autofocus onClick={() => setDel(null)}>Cancel</button>
          </div>
        </Modal>
      )}
    </SystemWindow>
  );
}
