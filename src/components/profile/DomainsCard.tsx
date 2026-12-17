"use client";

import { useState } from "react";
import { AlertTriangle, Plus, Trash2, X } from "lucide-react";
import { Modal } from "@/components/ui/Layer";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { playSound } from "@/lib/fx/audio";
import { overallProgress } from "@/lib/game/levels";
import { domainNameTaken, MAX_DOMAIN_NAME } from "@/lib/game/profile";
import { WEIGHT_MAX } from "@/lib/game/rules";
import { useGame } from "@/store/game";

const WIPES = ["Its XP and level", "Its daily and special quests", "Its stats and history", "Its special quest log entries"];

/** Add, reweight and delete domains. The overall level follows the weights live. */
export function DomainsCard() {
  const game = useGame((s) => s.game);
  const setWeight = useGame((s) => s.setWeight);
  const add = useGame((s) => s.addDomain);
  const remove = useGame((s) => s.removeDomain);
  // the overall level when this page opened, so the change is visible as "14 → 12"
  const [base] = useState(() => overallProgress(game.domains).level);
  const [name, setName] = useState("");
  const [del, setDel] = useState<string | null>(null);
  const [live, setLive] = useState("");
  const now = overallProgress(game.domains).level;
  const lastOne = game.domains.length <= 1;
  const dupe = name.trim().length > 0 && domainNameTaken(game.domains, name);
  const target = game.domains.find((d) => d.id === del);
  const afterDelete = target ? overallProgress(game.domains.filter((d) => d.id !== target.id)).level : now;

  const submitAdd = () => {
    if (!name.trim() || dupe) return;
    const err = add(name);
    if (!err) { playSound("tick"); setLive(`${name.trim()} added.`); setName(""); }
  };

  return (
    <SystemWindow title="DOMAINS">
      <div className="pf-dtop">
        <div className="cap" style={{ letterSpacing: ".14em" }}>WEIGHT 1 TO 10. HIGHER WEIGHT MOVES YOUR OVERALL LEVEL MORE.</div>
        <div className="pf-overall"><span className="cap">OVERALL LEVEL</span><b role="status" aria-label={`Overall level ${now}`}>{now !== base ? `${base} → ${now}` : now}</b></div>
      </div>
      <ul className="pf-doms" aria-label="Domains">
        {game.domains.map((d) => (
          <li className="pf-dr" key={d.id}>
            <span className="pf-dr__nm">{d.name.toUpperCase()}</span>
            <span className="cap pf-dr__lv">LEVEL {d.level}</span>
            <div className="pf-pips" role="radiogroup" aria-label={`${d.name} weight ${d.weight} of ${WEIGHT_MAX}`}>
              {Array.from({ length: WEIGHT_MAX }, (_, k) => (
                <button key={k} type="button" role="radio" className={`pf-pip${k < d.weight ? " on" : ""}`} aria-label={`Weight ${k + 1}`} aria-checked={k + 1 === d.weight} onClick={() => { playSound("tick"); setWeight(d.id, k + 1); }} />
              ))}
            </div>
            <span className="pf-dr__w">{d.weight}</span>
            <button type="button" className="pf-trash" aria-label={`Delete ${d.name}`} disabled={lastOne} onClick={() => setDel(d.id)}><Trash2 size={20} aria-hidden /></button>
          </li>
        ))}
      </ul>
      <form className="pf-add" onSubmit={(e) => { e.preventDefault(); submitAdd(); }}>
        <div className="lu-field" style={{ flex: 1, minWidth: 200 }}>
          <label className="lu-label" htmlFor="pf-newdom">New domain</label>
          <input id="pf-newdom" className="lu-input" maxLength={MAX_DOMAIN_NAME} value={name} placeholder="For example: Social" autoComplete="off" onChange={(e) => setName(e.target.value.slice(0, MAX_DOMAIN_NAME))} />
        </div>
        <button type="submit" className="lu-btn lu-btn--sm lu-btn--secondary" disabled={!name.trim() || dupe}><Plus size={18} strokeWidth={2} aria-hidden /> Add domain</button>
      </form>
      {dupe && <div className="lu-msg" style={{ marginTop: 8 }} role="alert"><AlertTriangle size={16} aria-hidden />THAT DOMAIN ALREADY EXISTS</div>}
      {lastOne && <p className="cap" style={{ margin: "14px 0 0", letterSpacing: ".14em", lineHeight: "18px" }}>AT LEAST ONE DOMAIN IS REQUIRED, SO THE LAST ONE CAN NOT BE DELETED.</p>}
      <div className="sr" role="status" aria-live="polite">{live}</div>

      {target && (
        <Modal title="Delete domain" role="alertdialog" bar="WARNING" onClose={() => setDel(null)}>
          <dl className="lu-modal__rows">
            <dt>Domain</dt><dd>{target.name.toUpperCase()}</dd>
            <dt>Level</dt><dd>{target.level}</dd>
            <dt>Weight</dt><dd>{target.weight}</dd>
            <dt>Overall level</dt><dd>{now} → {afterDelete}</dd>
          </dl>
          <p className="pf-wipe-t">THIS WIPES</p>
          <ul className="pf-wipe">{WIPES.map((w) => <li key={w}><X size={16} strokeWidth={2.25} aria-hidden /><span>{w}</span></li>)}</ul>
          <p className="lu-modal__warn"><AlertTriangle size={18} aria-hidden /><span>This can not be undone.</span></p>
          <div className="lu-modal__actions">
            <button type="button" className="pf-bd" style={{ flex: 1 }} onClick={() => { remove(target.id); setLive(`${target.name} deleted.`); setDel(null); }}>Delete domain</button>
            <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" style={{ flex: 1, height: 50 }} data-autofocus onClick={() => setDel(null)}>Cancel</button>
          </div>
        </Modal>
      )}
    </SystemWindow>
  );
}
