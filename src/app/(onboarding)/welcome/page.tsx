"use client";

import Link from "next/link";
import { useCallback, useEffect } from "react";
import { CornerDownLeft } from "lucide-react";
import { playSound } from "@/lib/fx/audio";
import { useRouter } from "next/navigation";

const LOG = [
  { t: "[00:01]", label: "CORE MODULES", ok: "OK", d: 0.2 },
  { t: "[00:02]", label: "DOMAIN ENGINE", ok: "OK", d: 0.5 },
  { t: "[00:03]", label: "PLAYER DATA", ok: "NOT FOUND", d: 0.8 },
];

export default function Welcome() {
  const router = useRouter();
  const go = useCallback(() => {
    playSound("bell");
    router.push("/onboarding/details");
  }, [router]);

  useEffect(() => {
    // tick per log line, soft impact when the wordmark types in
    const ts = [0.2, 0.5, 0.8].map((s) => window.setTimeout(() => playSound("tick"), s * 1000 + 100));
    ts.push(window.setTimeout(() => playSound("lock"), 1400));
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Enter" && !(e.target instanceof HTMLButtonElement) && !(e.target instanceof HTMLAnchorElement)) go();
    };
    window.addEventListener("keydown", onKey);
    return () => {
      ts.forEach(window.clearTimeout);
      window.removeEventListener("keydown", onKey);
    };
  }, [go]);

  return (
    <main className="ob ob--wide">
      <div className="wl__log">
        {LOG.map((l) => (
          <div key={l.t} className="wl__line ty" style={{ animationDelay: `${l.d}s` }}>
            <b>{l.t}</b>
            <span>&gt; {l.label}</span>
            <i />
            <span style={{ color: l.ok === "OK" ? "var(--accent)" : "var(--text-primary)" }}>{l.ok}</span>
          </div>
        ))}
      </div>
      <div className="wl__status fu" style={{ animationDelay: "1.1s" }}>
        <span className="dot" aria-hidden="true" />
        SYSTEM STATUS: ONLINE
      </div>
      <div className="wl__wm">
        <h1 className="wm">LEVEL UP</h1>
        <div className="wl__bc bc" aria-hidden="true" />
      </div>
      <p className="wl__tag fu" style={{ animationDelay: "2s" }}>A personal progression system designed to turn discipline into power.</p>
      <Link
        href="/onboarding/details"
        className="wl__cta fb"
        onMouseEnter={() => playSound("tick")}
        onClick={() => playSound("bell")}
      >
        <span>
          <em aria-hidden="true">&gt;</em>INITIALIZE PROFILE<span className="cur" aria-hidden="true" style={{ color: "var(--accent)" }}>_</span>
        </span>
        <span className="wl__enter" aria-hidden="true">
          ENTER <CornerDownLeft size={14} strokeWidth={2} />
        </span>
      </Link>
    </main>
  );
}
