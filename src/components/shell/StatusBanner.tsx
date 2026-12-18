"use client";

import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { AlertTriangle, WifiOff, X } from "lucide-react";
import { USE_API } from "@/lib/data";
import { supabase } from "@/lib/supabase";
import { useGame } from "@/store/game";

/** "System offline" while the server can not be reached, and a short message when an action failed. */
export function StatusBanner() {
  const offline = useGame((s) => s.offline);
  const notice = useGame((s) => s.notice);
  const dismiss = useGame((s) => s.dismissNotice);

  useEffect(() => {
    if (!notice) return;
    const t = window.setTimeout(dismiss, 6000);
    return () => window.clearTimeout(t);
  }, [notice, dismiss]);

  if (offline) {
    return (
      <div className="sys-banner sys-banner--warn" role="alert">
        <WifiOff size={18} aria-hidden /><span>SYSTEM OFFLINE. RETRYING…</span>
      </div>
    );
  }
  if (!notice) return null;
  return (
    <div className="sys-banner" role="alert">
      <AlertTriangle size={18} aria-hidden /><span>{notice.toUpperCase()}</span>
      <button type="button" aria-label="Dismiss" onClick={dismiss}><X size={18} aria-hidden /></button>
    </div>
  );
}

/** Sends the player to Sign in when the session ends (signed out here or on another tab, or it can not be renewed). */
export function AuthWatcher() {
  const router = useRouter();
  const path = usePathname();
  useEffect(() => {
    if (!USE_API) return;
    const { data } = supabase().auth.onAuthStateChange((event) => {
      if (event !== "SIGNED_OUT") return;
      useGame.getState().signedOut();
      if (!["/login", "/reset", "/"].includes(window.location.pathname)) router.replace("/login");
    });
    return () => data.subscription.unsubscribe();
  }, [router, path]);
  return null;
}
