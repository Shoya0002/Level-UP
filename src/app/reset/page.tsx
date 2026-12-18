"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AlertCircle } from "lucide-react";
import { friendly, MIN_PASSWORD } from "@/components/auth/AuthForm";
import { HexBackground } from "@/components/shell/HexBackground";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { USE_API } from "@/lib/data";
import { enterGame } from "@/lib/enter";
import { supabase } from "@/lib/supabase";

/**
 * The page the password-reset email links to. It sits outside the boot sequence on purpose: the link carries the
 * recovery session in the address, and the boot redirect would throw it away.
 */
export default function Reset() {
  const router = useRouter();
  const [state, setState] = useState<"checking" | "form" | "invalid">("checking");
  const [password, setPassword] = useState("");
  const [again, setAgain] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!USE_API) { router.replace("/home"); return; }
    const auth = supabase().auth;
    const { data } = auth.onAuthStateChange((event, session) => {
      if (event === "PASSWORD_RECOVERY" || (event === "SIGNED_IN" && session)) setState("form");
    });
    // If the link was already read, the session exists now; if not, give the link a moment, then call it invalid.
    void auth.getSession().then(({ data: s }) => { if (s.session) setState("form"); });
    const t = window.setTimeout(() => setState((x) => (x === "checking" ? "invalid" : x)), 4000);
    return () => { data.subscription.unsubscribe(); window.clearTimeout(t); };
  }, [router]);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (busy) return;
    if (password.length < MIN_PASSWORD) return setError(`PASSWORD NEEDS AT LEAST ${MIN_PASSWORD} CHARACTERS`);
    if (password !== again) return setError("THE PASSWORDS DO NOT MATCH");
    setBusy(true);
    setError("");
    const { error: err } = await supabase().auth.updateUser({ password });
    if (err) { setError(friendly(err.message)); setBusy(false); return; }
    await enterGame(router);
  };

  if (!USE_API) return null;
  return (
    <>
      <HexBackground />
      <div className="ob-scrim" aria-hidden="true" />
      <main className="ob au">
        <h1 className="wm au__wm">LEVEL UP</h1>
        <div className="au__card">
          <SystemWindow title="NEW PASSWORD">
            {state === "checking" && <p className="cap" role="status" style={{ letterSpacing: ".14em" }}>CHECKING YOUR LINK…</p>}
            {state === "invalid" && (
              <>
                <p className="pf-p" role="alert">This reset link is not valid any more. Ask for a new one.</p>
                <Link href="/login" className="lu-btn" style={{ textDecoration: "none", marginTop: 12 }}>Back to sign in</Link>
              </>
            )}
            {state === "form" && (
              <form className="au__form" noValidate onSubmit={submit}>
                <div className="lu-field fw">
                  <label className="lu-label" htmlFor="rs-pw">New password</label>
                  <input id="rs-pw" className="lu-input" type="password" autoComplete="new-password" value={password} placeholder={`At least ${MIN_PASSWORD} characters`} data-autofocus onChange={(e) => setPassword(e.target.value)} />
                </div>
                <div className="lu-field fw">
                  <label className="lu-label" htmlFor="rs-pw2">Repeat password</label>
                  <input id="rs-pw2" className="lu-input" type="password" autoComplete="new-password" value={again} onChange={(e) => setAgain(e.target.value)} />
                </div>
                {error && <div className="lu-msg" role="alert"><AlertCircle size={14} aria-hidden />{error}</div>}
                <button type="submit" className="lu-btn" disabled={busy}>{busy ? "Please wait" : "Save password"}</button>
              </form>
            )}
          </SystemWindow>
        </div>
      </main>
    </>
  );
}
