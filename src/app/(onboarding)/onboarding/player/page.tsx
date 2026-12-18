"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Check, Upload } from "lucide-react";
import { Steps } from "@/components/onboarding/bits";
import { CropDialog, type CropShape } from "@/components/onboarding/CropDialog";
import { playSound } from "@/lib/fx/audio";
import { useGame } from "@/store/game";

const AVATARS = ["1", "2", "3", "4", "5", "6", "7"];
const NICK_MAX = 15;
const MOMENT_MS = 3600;

export default function Player() {
  const router = useRouter();
  const d = useGame((s) => s.draft);
  const patch = useGame((s) => s.patchDraft);
  const finish = useGame((s) => s.finishOnboarding);
  const fileRef = useRef<HTMLInputElement>(null);
  const [cropSrc, setCropSrc] = useState("");
  const [shape, setShape] = useState<CropShape>("circle");
  const [entering, setEntering] = useState(false);
  const [error, setError] = useState("");

  // Free the object URL of a photo that is no longer being cropped.
  useEffect(() => () => { if (cropSrc) URL.revokeObjectURL(cropSrc); }, [cropSrc]);

  const canEnter = !!d.avatarId && d.nickname.trim().length > 0;

  const pickFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    e.target.value = "";
    if (f) setCropSrc(URL.createObjectURL(f));
  };

  const enter = () => {
    if (!canEnter) return;
    playSound("bell");
    setError("");
    setEntering(true);
  };

  // At the end of the welcome moment the player is created (on the server, in the API build). If that fails, the
  // moment ends and the error shows here so the player can try again.
  useEffect(() => {
    if (!entering) return;
    let live = true;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const timers = [
      window.setTimeout(() => playSound("chime"), 700),
      window.setTimeout(async () => {
        const err = await finish();
        if (!live) return;
        if (err) { setError(err); setEntering(false); return; }
        router.replace("/home");
      }, reduce ? 2200 : MOMENT_MS),
    ];
    return () => { live = false; timers.forEach(window.clearTimeout); };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- starts once per press of "Enter the system"
  }, [entering]);

  return (
    <main className="ob ob--top">
      <Steps n={3} title="PLAYER CREATION" />
      <span className="lu-label" style={{ margin: "20px 0 12px" }} id="av">Choose your avatar</span>
      <div className="pc pc-wrap" role="group" aria-labelledby="av">
        {AVATARS.map((id) => (
          <button key={id} type="button" className="lu-card" aria-pressed={d.avatarId === id} aria-label={`Avatar 0${id}`} onClick={() => { playSound("tick"); patch({ avatarId: id }); }}>
            <span className="lu-card__check" aria-hidden="true"><Check size={14} strokeWidth={3} /></span>
            <span className="lu-card__art">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={`/avatars/${id}.webp`} alt="" />
            </span>
            0{id}
          </button>
        ))}
        {d.uploadUrl ? (
          <button type="button" className="lu-card" aria-pressed={d.avatarId === "up"} aria-label="Your photo" onClick={() => { playSound("tick"); patch({ avatarId: "up" }); }}>
            <span className="lu-card__check" aria-hidden="true"><Check size={14} strokeWidth={3} /></span>
            <span className="lu-card__art" style={shape === "circle" ? undefined : { borderRadius: 0 }}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={d.uploadUrl} alt="" />
            </span>
            You
          </button>
        ) : null}
        <button type="button" className="lu-card" aria-label={d.uploadUrl ? "Upload a different photo" : "Upload a photo"} onClick={() => fileRef.current?.click()}>
          <span className="lu-card__art"><Upload size={26} strokeWidth={1.5} aria-hidden /></span>
          {d.uploadUrl ? "Change" : "Upload"}
        </button>
      </div>
      <input ref={fileRef} type="file" accept="image/*" hidden onChange={pickFile} />

      <div className="lu-field" style={{ marginTop: 24, maxWidth: 640 }}>
        <label className="lu-label" htmlFor="nk">Nickname</label>
        <input
          id="nk" className="lu-input" maxLength={NICK_MAX} value={d.nickname} placeholder="Enter a nickname" autoComplete="off"
          onChange={(e) => patch({ nickname: e.target.value.slice(0, NICK_MAX) })}
          onKeyDown={(e) => { if (e.key === "Enter") enter(); }}
        />
        <div className="lu-help lu-help--row">
          <span>This name will represent you inside the system.</span>
          <span aria-live="polite">{d.nickname.length}/{NICK_MAX}</span>
        </div>
      </div>

      <div className="ob__nav">
        <Link href="/onboarding/domains" className="lu-btn lu-btn--secondary" style={{ textDecoration: "none" }}>Back</Link>
        <button type="button" className="lu-btn" disabled={!canEnter} onClick={enter}>Enter the system</button>
      </div>
      {error && <div className="lu-msg" role="alert" style={{ marginTop: 12 }}>{error.toUpperCase()}</div>}

      {cropSrc && (
        <CropDialog
          src={cropSrc}
          initialShape={shape}
          onCancel={() => setCropSrc("")}
          onUse={(url, sh) => { setShape(sh); patch({ uploadUrl: url, avatarId: "up" }); setCropSrc(""); }}
        />
      )}

      {entering && (
        <div className="wm-wrap" role="status" aria-live="polite">
          <div aria-hidden="true">
            <div className="wm-ring" style={{ width: 520, height: 520, marginLeft: -260, marginTop: -260 }} />
            <div className="wm-ring" style={{ width: 320, height: 320, marginLeft: -160, marginTop: -160, animationDelay: ".8s" }} />
          </div>
          <div className="wm-s fu" style={{ animationDelay: ".3s" }}>SYSTEM STATUS: ONLINE</div>
          <div className="wm-w fu" style={{ animationDelay: ".7s" }}>WELCOME,</div>
          <div className="wm-n fu" style={{ animationDelay: "1.1s" }}>{d.nickname.trim()}</div>
        </div>
      )}
    </main>
  );
}
