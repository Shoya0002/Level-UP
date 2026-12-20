"use client";

import { useEffect, useState, useSyncExternalStore } from "react";
import { AlertTriangle, BookOpen, Check, ChevronDown, Download, FileText, Lock, LogOut, Smartphone, X } from "lucide-react";
import { Modal, Sheet } from "@/components/ui/Layer";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { dayEndLocked } from "@/lib/game/day";
import { overallProgress } from "@/lib/game/levels";
import { DAY_END_OPTIONS, formatClock } from "@/lib/game/profile";
import { USE_API } from "@/lib/data";
import { rankForLevel, rankTitle } from "@/lib/game/ranks";
import type { GameState } from "@/lib/game/types";
import { canInstall, install, isInstalled, subscribeInstall } from "@/lib/install";
import { disablePush, enablePush, pushStatus, type PushStatus } from "@/lib/push";
import { useNow } from "@/lib/useNow";
import { useGame } from "@/store/game";
import { fmtTime } from "@/components/stats/format";
import { SystemGuide } from "@/components/guide/SystemGuide";

type Perm = "granted" | "denied" | "default" | "unsupported";
const readPerm = (): Perm => (typeof Notification === "undefined" ? "unsupported" : Notification.permission);

function Switch({ label, on, disabled, onChange }: { label: string; on: boolean; disabled?: boolean; onChange: (v: boolean) => void }) {
  return (
    <button type="button" className="lu-switch" role="switch" aria-checked={on} aria-label={label} disabled={disabled} onClick={() => onChange(!on)}>
      <span className="lu-switch__track"><i className="lu-switch__thumb" /></span>
      <span className="lu-switch__state">{on ? "ON" : "OFF"}</span>
    </button>
  );
}

export function PrefsCard({ game }: { game: GameState }) {
  const setSettings = useGame((s) => s.setSettings);
  const chooseDayEnd = useGame((s) => s.chooseDayEnd);
  const [perm, setPerm] = useState<Perm>(readPerm);
  const [note, setNote] = useState("");
  const now = useNow(15_000) || game.now;
  const locked = dayEndLocked(game, now);
  const minLeft = Math.max(1, Math.ceil((game.dayEndsAt - now) / 60_000));
  // With the server, notifications are real push messages (they arrive with the app closed); otherwise in-tab ones.
  const [push, setPush] = useState<PushStatus>("off");
  const [pushNote, setPushNote] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (USE_API) void pushStatus().then(setPush); }, []);
  const granted = USE_API ? push === "on" : perm === "granted";
  const offerInstall = useSyncExternalStore(subscribeInstall, canInstall, () => false);
  const togglePush = async () => {
    setBusy(true);
    setPushNote("");
    const err = push === "on" ? await disablePush() : await enablePush();
    setPushNote(err ?? "");
    setPush(await pushStatus());
    setBusy(false);
  };
  const value = game.settings.nextDayEnd ?? game.settings.dayEnd;

  const enable = async () => {
    if (typeof Notification === "undefined") return;
    setPerm(await Notification.requestPermission());
  };

  return (
    <SystemWindow title="NOTIFICATIONS AND DAY">
      {USE_API && (
        <div className="pf-perm">
          <div>
            <div className="pf-tt">PUSH NOTIFICATIONS</div>
            {push === "unsupported" && <div className="pf-d">This browser does not support push notifications.</div>}
            {push === "denied" && <div className="pf-d" style={{ color: "var(--warning)" }}>Blocked in your browser. Allow notifications for this site in the browser settings, then reload.</div>}
            {push === "off" && <div className="pf-d">Get reminders and warnings on this device, even when LevelUp is closed.</div>}
            {push === "on" && <div className="pf-d">This device gets reminders and warnings, even when LevelUp is closed.</div>}
            {pushNote && <div className="pf-d" role="alert" style={{ color: "var(--warning)" }}>{pushNote}</div>}
          </div>
          {push === "on" && <span className="lu-badge lu-badge--success">On</span>}
          {push === "denied" && <span className="lu-badge lu-badge--warning">Blocked</span>}
          {(push === "off" || push === "on") && <button type="button" className="lu-btn lu-btn--sm" disabled={busy} onClick={() => void togglePush()}>{push === "on" ? "Turn off" : "Turn on"}</button>}
        </div>
      )}
      {USE_API && offerInstall && !isInstalled() && (
        <div className="pf-perm">
          <div>
            <div className="pf-tt">INSTALL APP</div>
            <div className="pf-d">Add LevelUp to your home screen so it opens like an app.</div>
          </div>
          <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={() => void install()}><Smartphone size={16} aria-hidden /> Install</button>
        </div>
      )}
      {!USE_API && <div className="pf-perm">
        <div>
          <div className="pf-tt">BROWSER NOTIFICATIONS</div>
          {perm === "denied" && <div className="pf-d" style={{ color: "var(--warning)" }}>Blocked in your browser. Allow notifications for this site in the browser settings, then reload.</div>}
          {perm === "default" && <div className="pf-d">Your browser asks for permission first. Nothing is sent until you allow it.</div>}
          {perm === "unsupported" && <div className="pf-d">This browser does not support notifications.</div>}
          {granted && <div className="pf-d">Reminders only appear while LevelUp is open in a tab.</div>}
        </div>
        {granted && <span className="lu-badge lu-badge--success">Allowed</span>}
        {perm === "denied" && <span className="lu-badge lu-badge--warning">Blocked</span>}
        {perm === "default" && <button type="button" className="lu-btn lu-btn--sm" onClick={enable}>Enable notifications</button>}
      </div>}
      <div className="pf-sw">
        <div><div className="pf-tt">QUEST REMINDERS</div><div className="pf-d">A reminder when daily quests are still pending before the day ends.</div></div>
        <Switch label="Quest reminders" on={game.settings.questReminders && granted} disabled={!granted} onChange={(v) => setSettings({ questReminders: v })} />
      </div>
      <div className="pf-sw">
        <div><div className="pf-tt">WARNINGS</div><div className="pf-d">Alerts when XP is at risk or you are close to a level down.</div></div>
        <Switch label="Warnings" on={game.settings.warnings && granted} disabled={!granted} onChange={(v) => setSettings({ warnings: v })} />
      </div>

      <div className="lu-field fw" style={{ marginTop: 18 }}>
        <label className="lu-label" htmlFor="pf-dayend">Day ends at</label>
        <div className="lu-selectwrap">
          <select id="pf-dayend" className="lu-select" disabled={locked} value={value} aria-describedby="pf-dayend-h" onChange={async (e) => { const v = e.target.value; const err = await chooseDayEnd(v); setNote(err ? err.toUpperCase() : v === game.settings.dayEnd ? "" : `Starts with tomorrow: ${formatClock(v)}.`); }}>
            {DAY_END_OPTIONS.map((o) => <option key={o} value={o}>{formatClock(o)}{o === "00:00" ? " (default)" : ""}</option>)}
          </select>
          <ChevronDown size={20} aria-hidden />
        </div>
        {locked ? (
          <p role="status" className="pf-lock" id="pf-dayend-h"><Lock size={16} strokeWidth={2} aria-hidden /><span>LOCKED. YOUR DAY ENDS IN {minLeft} MIN. YOU CAN CHANGE THIS AFTER THE DAY RESETS.</span></p>
        ) : (
          <div className="lu-help" id="pf-dayend-h">Your day resets at this time. A change starts from the next day. It is locked during the last hour before the day ends.</div>
        )}
        {game.settings.nextDayEnd && !locked && <div className="pf-next" role="status">{note || `Starts with tomorrow: ${formatClock(game.settings.nextDayEnd)}.`}</div>}
        {game.settings.nextDayEnd && locked && <div className="pf-next" role="status">{`Starts with tomorrow: ${formatClock(game.settings.nextDayEnd)}.`}</div>}
      </div>
    </SystemWindow>
  );
}

export function DataCard({ game }: { game: GameState }) {
  const backup = useGame((s) => s.backup);
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");
  const last = game.settings.lastBackupAt;
  const back = async () => {
    setDone(false);
    setError("");
    const r = await backup();
    if ("error" in r) { setError(r.error); return; }
    const blob = new Blob([r.json], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = r.filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    setDone(true);
  };
  return (
    <SystemWindow title="YOUR DATA">
      <div className="pf-sw">
        <div>
          <div className="pf-tt">BACK UP DATA</div>
          <div className="pf-d">Saves a copy of your profile, domains, quests and history.</div>
          <div className="cap" style={{ marginTop: 8, letterSpacing: ".12em" }}>LAST BACKUP: <b style={{ color: "var(--text-primary)", fontWeight: 600 }}>{last ? `Today, ${fmtTime(last)}` : "Never"}</b></div>
        </div>
        <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={() => void back()}><Download size={18} strokeWidth={2} aria-hidden /> Back up now</button>
      </div>
      {done && <p role="status" className="pf-ok" style={{ margin: "8px 0 0" }}><Check size={16} strokeWidth={2.25} aria-hidden />BACKUP SAVED</p>}
      {error && <p className="lu-msg" role="alert" style={{ margin: "8px 0 0" }}>{error.toUpperCase()}</p>}
      <div className="pf-sw">
        <div><div className="pf-tt" style={{ color: "var(--text-secondary)" }}>EXPORT DATA</div><div className="pf-d">Download your data as a file.</div></div>
        <span style={{ display: "flex", alignItems: "center", gap: 12 }}><span className="lu-badge lu-badge--neutral">Coming soon</span><button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" disabled>Export</button></span>
      </div>
    </SystemWindow>
  );
}

const WIPE_ALL = ["Your profile, avatar and personal details", "All domains, XP and levels", "All quests and your special quest log", "Stats, rank history and potions", "Your Drachmae balance"];

export function DangerCard({ game }: { game: GameState }) {
  const deleteAccount = useGame((s) => s.deleteAccount);
  const leave = useGame((s) => s.leaveAfterDelete);
  const [open, setOpen] = useState(false);
  const [typed, setTyped] = useState("");
  const [gone, setGone] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const o = overallProgress(game.domains);
  const confirm = async () => {
    if (busy) return;
    setBusy(true);
    setError("");
    const err = await deleteAccount();
    setBusy(false);
    if (err) { setError(err); return; }
    setGone(true);
    // Back to sign-in (or, in the mock, to Welcome as a new player).
    window.setTimeout(() => { void leave(); }, 1400);
  };
  return (
    <SystemWindow title="DANGER ZONE">
      <p className="pf-p">Deleting your account wipes everything: your profile, domains, quests, stats, history, potions and Drachmae. This can not be undone.</p>
      <button type="button" className="pf-bdo" onClick={() => { setTyped(""); setOpen(true); }}>Delete account</button>
      {open && (
        <Modal title="Delete account" role="alertdialog" bar="WARNING" onClose={() => { if (!gone) setOpen(false); }}>
          <dl className="lu-modal__rows">
            <dt>Player</dt><dd>{game.player.nickname}</dd>
            <dt>Rank</dt><dd>{rankTitle(rankForLevel(o.level)).toUpperCase()}</dd>
            <dt>Level</dt><dd>{o.level}</dd>
          </dl>
          <p className="pf-wipe-t">THIS WIPES EVERYTHING</p>
          <ul className="pf-wipe">{WIPE_ALL.map((w) => <li key={w}><X size={16} strokeWidth={2.25} aria-hidden /><span>{w}</span></li>)}</ul>
          {!gone ? (
            <>
              <div className="lu-field fw" style={{ marginBottom: 16 }}>
                <label className="lu-label" htmlFor="pf-type">Type DELETE to confirm</label>
                <input id="pf-type" className="lu-input" value={typed} placeholder="DELETE" autoComplete="off" data-autofocus onChange={(e) => setTyped(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter" && typed.trim().toUpperCase() === "DELETE") void confirm(); }} />
              </div>
              <p className="lu-modal__warn"><AlertTriangle size={18} aria-hidden /><span>This can not be undone.</span></p>
              {error && <p className="lu-msg" role="alert">{error.toUpperCase()}</p>}
              <div className="lu-modal__actions">
                <button type="button" className="pf-bd" style={{ flex: 1 }} disabled={busy || typed.trim().toUpperCase() !== "DELETE"} onClick={() => void confirm()}>Delete account</button>
                <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" style={{ flex: 1, height: 50 }} onClick={() => setOpen(false)}>Cancel</button>
              </div>
            </>
          ) : (
            <p role="status" className="pf-gone">ACCOUNT DELETED. RETURNING TO WELCOME.</p>
          )}
        </Modal>
      )}
    </SystemWindow>
  );
}

export function AboutCard() {
  const [terms, setTerms] = useState(false);
  const [guide, setGuide] = useState(false);
  const [leaving, setLeaving] = useState(false);
  const signOut = async () => {
    setLeaving(true);
    const { supabase } = await import("@/lib/supabase");
    await supabase().auth.signOut();
  };
  return (
    <SystemWindow title="ABOUT">
      <div className="pf-stack" style={{ gap: 14 }}>
        <div className="cap" style={{ letterSpacing: ".14em", color: "var(--text-primary)" }}>{USE_API ? "LEVELUP — V0.2" : "LEVELUP — V0.1 (LOCAL BUILD)"}</div>
        <button type="button" className="pf-link" onClick={() => setGuide(true)}><BookOpen size={18} strokeWidth={2} aria-hidden />How to play</button>
        <button type="button" className="pf-link" onClick={() => setTerms(true)}><FileText size={18} strokeWidth={2} aria-hidden />Terms and conditions</button>
        {USE_API && <button type="button" className="pf-link" disabled={leaving} onClick={() => void signOut()}><LogOut size={18} strokeWidth={2} aria-hidden />Sign out</button>}
      </div>
      {guide && <SystemGuide onClose={() => setGuide(false)} />}
      {terms && (
        <Sheet title="Terms and conditions" labelId="tc-title" onClose={() => setTerms(false)} foot={<button type="button" className="lu-btn lu-btn--sm" style={{ flex: 1 }} onClick={() => setTerms(false)}>Close</button>}>
          {USE_API ? (
            <p className="pf-p" style={{ marginTop: 0 }}>The terms are not written yet. Your account and game data, including the personal details you enter (name, date of birth, weight, height and photo), are stored in the cloud. They are deleted for good when you delete your account.</p>
          ) : (
            <p className="pf-p" style={{ marginTop: 0 }}>The terms are not written yet. This is a local build: nothing you enter leaves your browser, and a reload resets everything.</p>
          )}
          <p className="pf-p">The real Terms and Conditions will be added before the first public version.</p>
        </Sheet>
      )}
    </SystemWindow>
  );
}
