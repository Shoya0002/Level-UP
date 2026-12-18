"use client";

import { useState } from "react";
import { AlertTriangle, Clock, ScrollText } from "lucide-react";
import { SPECIAL_WARN_MS, chestRangeFor } from "@/lib/game/rules";
import { formatCountdown, specialRanks, specialXp } from "@/lib/game/special";
import type { GameState, SpecialQuest } from "@/lib/game/types";
import { Modal } from "@/components/ui/Layer";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { useGame } from "@/store/game";
import { SpecialForm } from "./SpecialForm";
import { fmtRange } from "./shared";

const listed = (g: GameState) => g.specialQuests.filter((q) => q.status === "inactive" || q.status === "active" || q.status === "overdue");

function Meta({ q, domain, challenge, now }: { q: SpecialQuest; domain: string; challenge: boolean; now: number }) {
  const left = q.deadlineAt - now;
  const cls = q.status === "overdue" ? "is-over" : left < SPECIAL_WARN_MS ? "is-warn" : "";
  return (
    <div className="qd__meta2">
      <span>{domain.toUpperCase()}</span>
      {q.status === "active" && <span className="lu-badge lu-badge--special">Active</span>}
      {q.status === "inactive" && <span className="lu-badge lu-badge--neutral">Inactive</span>}
      {q.status === "overdue" && <span className="lu-badge lu-badge--danger"><AlertTriangle size={12} aria-hidden /> Overdue</span>}
      {challenge && <span className="lu-badge lu-badge--warning">Challenge</span>}
      {q.status === "inactive" && <span>{q.durationDays} {q.durationDays === 1 ? "DAY" : "DAYS"}</span>}
      {q.status !== "inactive" && (
        <span className={`lu-count ${cls}`}><Clock size={14} aria-hidden /><b>{formatCountdown(q.status === "overdue" ? -left : left)}</b> {q.status === "overdue" ? "late" : "left"}</span>
      )}
    </div>
  );
}

export function SpecialHead({ onNew }: { onNew: () => void }) {
  const all = listed(useGame((s) => s.game));
  return (
    <>
      <span className="cap">{all.filter((q) => q.status === "active").length} ACTIVE  ·  {all.filter((q) => q.status === "inactive").length} INACTIVE</span>
      <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary qs-new" onClick={onNew}>New special quest</button>
    </>
  );
}

export function SpecialTab({ now, newOpen, onNew, onCloseNew }: { now: number; newOpen: boolean; onNew: () => void; onCloseNew: () => void }) {
  const game = useGame((s) => s.game);
  const accept = useGame((s) => s.acceptQuest);
  const abandon = useGame((s) => s.abandonQuest);
  const complete = useGame((s) => s.completeQuest);
  const [contract, setContract] = useState<string | null>(null);
  const [aband, setAband] = useState<string | null>(null);
  const [editing, setEditing] = useState<string | null>(null);
  const [live, setLive] = useState("");
  const all = listed(game);
  const groups = [
    { title: "EXPIRED  ·  PENALTY APPLIED", cls: "r", items: all.filter((q) => q.status === "overdue") },
    { title: "ACTIVE", cls: "", items: all.filter((q) => q.status === "active") },
    { title: "INACTIVE", cls: "", items: all.filter((q) => q.status === "inactive") },
  ].filter((g) => g.items.length);
  const domain = (q: SpecialQuest) => game.domains.find((d) => d.id === q.domainId)?.name ?? "";
  const isChallenge = (q: SpecialQuest) => specialRanks(game, q.domainId).find((r) => r.rank === q.rank)?.challenge ?? false;
  const target = game.specialQuests.find((q) => q.id === (contract ?? aband));
  const editQ = game.specialQuests.find((q) => q.id === editing);

  return (
    <>
      <SystemWindow title="SPECIAL QUESTS" className="fu">
        {all.length === 0 ? (
          <div className="hm-empty">
            <span style={{ color: "var(--border-control)" }}><ScrollText size={44} strokeWidth={1.25} aria-hidden /></span>
            <h3>No special quests</h3>
            <p>Special quests are big, one-off goals with a deadline, a contract and a chest. Create one when you are ready for a challenge.</p>
            <button type="button" className="lu-btn" onClick={onNew}>New special quest</button>
          </div>
        ) : (
          <>
            {groups.map((g) => (
              <section key={g.title} aria-label={g.title}>
                <div className={`gt ${g.cls}`}>{g.title}</div>
                <ul className="qd-list">
                  {g.items.map((q) => (
                    <li key={q.id} className={`lu-quest lu-quest--special sp is-${q.status}`}>
                      <span className="lu-quest__rk">{q.rank}</span>
                      <div className="sp__main">
                        <div className="lu-quest__name">{q.name}</div>
                        <Meta q={q} domain={domain(q)} challenge={isChallenge(q)} now={now} />
                      </div>
                      <div className="sp__num">
                        <div className="sp__xp"><span>+{specialXp(q.rank, q.durationDays)} XP</span><span style={{ color: "var(--danger)" }}>−{specialXp(q.rank, q.durationDays)} XP</span></div>
                        <div className="qd__meta" style={{ color: "var(--special)" }}>CHEST {fmtRange(...chestRangeFor(q.rank, q.durationDays))} DR</div>
                      </div>
                      <div className="sp__acts">
                        {q.status === "active" && (
                          <>
                            <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={() => { complete(q.id); setLive(`${q.name} complete. Chest reveal follows.`); }}>Complete</button>
                            <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary qs-abandon" onClick={() => setAband(q.id)}>Abandon</button>
                          </>
                        )}
                        {q.status === "inactive" && (
                          <>
                            <button type="button" className="lu-btn lu-btn--sm" onClick={() => setContract(q.id)}>Accept</button>
                            <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={() => setEditing(q.id)}>Edit</button>
                          </>
                        )}
                      </div>
                    </li>
                  ))}
                </ul>
              </section>
            ))}
            <div className="cap qs-foot">SPECIAL QUESTS CAN NOT BE EDITED AFTER ACCEPTANCE. ABANDONING COUNTS AS FAILURE.</div>
          </>
        )}
      </SystemWindow>

      {newOpen && <SpecialForm onClose={onCloseNew} onSaved={(n) => { onCloseNew(); setLive(`${n} saved as inactive. Accept it to start the timer.`); }} />}
      {editQ && <SpecialForm quest={editQ} onClose={() => setEditing(null)} onSaved={(n) => { setEditing(null); setLive(`${n} updated.`); }} />}

      {contract && target && (
        <Modal title="Special quest contract" onClose={() => setContract(null)}>
          <dl className="lu-modal__rows">
            <dt>Quest</dt><dd>{target.name}</dd>
            <dt>Rank</dt><dd>{target.rank}{isChallenge(target) ? " · CHALLENGE" : ""}</dd>
            <dt>Duration</dt><dd>{target.durationDays} {target.durationDays === 1 ? "day" : "days"}</dd>
            <dt>Reward</dt><dd>+{specialXp(target.rank, target.durationDays)} XP</dd>
            <dt>Penalty</dt><dd style={{ color: "var(--danger)" }}>−{specialXp(target.rank, target.durationDays)} XP</dd>
            <dt>Chest</dt><dd style={{ color: "var(--special)" }}>{fmtRange(...chestRangeFor(target.rank, target.durationDays))} DR</dd>
          </dl>
          <p className="lu-modal__warn"><AlertTriangle size={18} aria-hidden />Failure will damage progression.</p>
          <div className="lu-modal__actions">
            <button type="button" className="lu-btn lu-btn--sm" style={{ flex: 1 }} onClick={() => { accept(target.id); setContract(null); setLive(`${target.name} accepted. The timer has started.`); }}>Accept quest</button>
            <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" style={{ flex: 1 }} onClick={() => setContract(null)}>Cancel</button>
          </div>
        </Modal>
      )}
      {aband && target && (
        <Modal title="Abandon quest?" role="alertdialog" onClose={() => setAband(null)}>
          <dl className="lu-modal__rows">
            <dt>Quest</dt><dd>{target.name}</dd>
            <dt>Penalty</dt><dd style={{ color: "var(--danger)" }}>−{specialXp(target.rank, target.durationDays)} XP</dd>
          </dl>
          <p className="lu-modal__warn"><AlertTriangle size={18} aria-hidden />This counts as failure. It can not be undone.</p>
          <div className="lu-modal__actions">
            <button type="button" data-autofocus className="lu-btn lu-btn--sm" style={{ flex: 1 }} onClick={() => setAband(null)}>Keep quest</button>
            <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary qs-abandon" style={{ flex: 1 }} onClick={() => { abandon(target.id); setAband(null); setLive(`${target.name} abandoned. A penalty of ${specialXp(target.rank, target.durationDays)} XP was applied.`); }}>Abandon quest</button>
          </div>
        </Modal>
      )}
      <div className="sr" role="status" aria-live="polite">{live}</div>
    </>
  );
}
