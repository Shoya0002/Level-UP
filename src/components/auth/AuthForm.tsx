"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { AlertCircle, Check } from "lucide-react";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { enterGame } from "@/lib/enter";
import { playSound } from "@/lib/fx/audio";
import { supabase } from "@/lib/supabase";

type Mode = "in" | "up" | "forgot";

const TITLES: Record<Mode, string> = { in: "SIGN IN", up: "CREATE ACCOUNT", forgot: "RESET PASSWORD" };
export const MIN_PASSWORD = 8;
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/** Supabase's messages, in the System's words. */
export function friendly(message: string): string {
  const m = message.toLowerCase();
  if (m.includes("invalid login")) return "WRONG EMAIL OR PASSWORD";
  if (m.includes("not confirmed")) return "CONFIRM YOUR EMAIL FIRST. CHECK YOUR INBOX.";
  if (m.includes("already registered") || m.includes("already been registered")) return "AN ACCOUNT WITH THIS EMAIL ALREADY EXISTS";
  if (m.includes("rate limit") || m.includes("too many")) return "TOO MANY TRIES. WAIT A MOMENT AND TRY AGAIN.";
  if (m.includes("fetch") || m.includes("network")) return "CAN NOT REACH THE SERVER. CHECK YOUR CONNECTION.";
  if (m.includes("password")) return message.toUpperCase();
  return "SOMETHING WENT WRONG. TRY AGAIN.";
}

export function validate(mode: Mode, email: string, password: string, again: string): string {
  if (!EMAIL.test(email.trim())) return "ENTER A VALID EMAIL";
  if (mode === "forgot") return "";
  if (mode === "up" && password.length < MIN_PASSWORD) return `PASSWORD NEEDS AT LEAST ${MIN_PASSWORD} CHARACTERS`;
  if (password.length === 0) return "ENTER YOUR PASSWORD";
  if (mode === "up" && password !== again) return "THE PASSWORDS DO NOT MATCH";
  return "";
}

export function AuthForm() {
  const router = useRouter();
  const [mode, setMode] = useState<Mode>("in");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [again, setAgain] = useState("");
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");
  const [busy, setBusy] = useState(false);
  const [syncing, setSyncing] = useState(false);

  const pick = (m: Mode) => { setMode(m); setError(""); setInfo(""); playSound("tick"); };

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (busy) return;
    const problem = validate(mode, email, password, again);
    if (problem) { setError(problem); setInfo(""); return; }
    setBusy(true);
    setError("");
    setInfo("");
    try {
      const auth = supabase().auth;
      if (mode === "in") {
        const { error: err } = await auth.signInWithPassword({ email: email.trim(), password });
        if (err) throw err;
        playSound("bell");
        await enterGame(router, null, () => setSyncing(true));
      } else if (mode === "up") {
        const { data, error: err } = await auth.signUp({ email: email.trim(), password, options: { emailRedirectTo: `${window.location.origin}/` } });
        if (err) throw err;
        if (data.session) { playSound("bell"); await enterGame(router, null, () => setSyncing(true)); }
        else setInfo("ACCOUNT CREATED. WE SENT A LINK TO YOUR EMAIL. OPEN IT TO CONFIRM, THEN SIGN IN.");
      } else {
        const { error: err } = await auth.resetPasswordForEmail(email.trim(), { redirectTo: `${window.location.origin}/reset` });
        if (err) throw err;
        setInfo("IF AN ACCOUNT EXISTS FOR THIS EMAIL, A RESET LINK IS ON ITS WAY.");
      }
    } catch (err) {
      setError(friendly(err instanceof Error ? err.message : String(err)));
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="ob au">
      <h1 className="wm au__wm">LEVEL UP</h1>
      <div className="au__card">
        <SystemWindow title={TITLES[mode]}>
          {mode !== "forgot" && (
            <div className="au__tabs" role="tablist" aria-label="Account">
              <button type="button" role="tab" aria-selected={mode === "in"} className={`au__tab${mode === "in" ? " on" : ""}`} onClick={() => pick("in")}>Sign in</button>
              <button type="button" role="tab" aria-selected={mode === "up"} className={`au__tab${mode === "up" ? " on" : ""}`} onClick={() => pick("up")}>Create account</button>
            </div>
          )}
          <form className="au__form" noValidate onSubmit={submit}>
            <div className="lu-field fw">
              <label className="lu-label" htmlFor="au-email">Email</label>
              <input id="au-email" className="lu-input" type="email" inputMode="email" autoComplete="email" value={email} placeholder="you@example.com" data-autofocus onChange={(e) => setEmail(e.target.value)} />
            </div>
            {mode !== "forgot" && (
              <div className="lu-field fw">
                <label className="lu-label" htmlFor="au-pw">Password</label>
                <input id="au-pw" className="lu-input" type="password" autoComplete={mode === "in" ? "current-password" : "new-password"} value={password} placeholder={mode === "up" ? `At least ${MIN_PASSWORD} characters` : "Your password"} onChange={(e) => setPassword(e.target.value)} />
              </div>
            )}
            {mode === "up" && (
              <div className="lu-field fw">
                <label className="lu-label" htmlFor="au-pw2">Repeat password</label>
                <input id="au-pw2" className="lu-input" type="password" autoComplete="new-password" value={again} onChange={(e) => setAgain(e.target.value)} />
              </div>
            )}
            {error && <div className="lu-msg" role="alert"><AlertCircle size={14} aria-hidden />{error}</div>}
            {info && <p role="status" className="pf-ok au__info"><Check size={16} strokeWidth={2.25} aria-hidden />{info}</p>}
            {syncing && <p role="status" className="cap" style={{ letterSpacing: ".14em" }}>SYNCING… THE SERVER IS WAKING UP.</p>}
            <button type="submit" className="lu-btn" disabled={busy}>{busy ? "Please wait" : mode === "in" ? "Sign in" : mode === "up" ? "Create account" : "Send reset link"}</button>
          </form>
          <div className="au__links">
            {mode === "in" && <button type="button" className="pf-link" onClick={() => pick("forgot")}>Forgot your password?</button>}
            {mode === "forgot" && <button type="button" className="pf-link" onClick={() => pick("in")}>Back to sign in</button>}
          </div>
        </SystemWindow>
      </div>
    </main>
  );
}
