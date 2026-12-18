"use client";

import { useEffect, useRef, useState } from "react";
import { Check, Upload } from "lucide-react";
import { CropDialog, type CropShape } from "@/components/onboarding/CropDialog";
import { Avatar } from "@/components/ui/Avatar";
import { Sheet } from "@/components/ui/Layer";
import { RankBadge } from "@/components/ui/RankBadge";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { playSound } from "@/lib/fx/audio";
import { MAX_NICKNAME, type IdentityErrors } from "@/lib/game/profile";
import { overallProgress } from "@/lib/game/levels";
import { rankForLevel, rankTitle } from "@/lib/game/ranks";
import type { GameState } from "@/lib/game/types";
import { GENDERS } from "@/lib/validation/details";
import { EquippedTitle } from "./EquippedTitle";

export interface Identity {
  nickname: string;
  realName: string;
  dateOfBirth: string;
  gender: string;
  weight: string;
  height: string;
  avatarId: string;
  avatarUrl: string;
}

export const identityOf = (g: GameState): Identity => ({
  nickname: g.player.nickname,
  realName: g.player.realName,
  dateOfBirth: g.player.dateOfBirth,
  gender: g.player.gender,
  weight: g.player.weightKg == null ? "" : String(g.player.weightKg),
  height: g.player.heightCm == null ? "" : String(g.player.heightCm),
  avatarId: g.player.avatarId,
  avatarUrl: g.player.avatarUrl ?? "",
});

const AVATARS = ["1", "2", "3", "4", "5", "6", "7"];

function AvatarPicker({ value, onPick, onClose }: { value: Pick<Identity, "avatarId" | "avatarUrl">; onPick: (id: string, url: string) => void; onClose: () => void }) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [cropSrc, setCropSrc] = useState("");
  const [shape, setShape] = useState<CropShape>("circle");
  useEffect(() => () => { if (cropSrc) URL.revokeObjectURL(cropSrc); }, [cropSrc]);
  const pickFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    e.target.value = "";
    if (f) setCropSrc(URL.createObjectURL(f));
  };
  return (
    <>
      <Sheet title="Change avatar" labelId="av-title" onClose={onClose} foot={<button type="button" className="lu-btn lu-btn--sm" style={{ flex: 1 }} onClick={onClose}>Done</button>}>
        <div className="pc pf-avatars" role="group" aria-label="Avatars">
          {AVATARS.map((id) => (
            <button key={id} type="button" className="lu-card" aria-pressed={value.avatarId === id} aria-label={`Avatar 0${id}`} onClick={() => { playSound("tick"); onPick(id, value.avatarUrl); }}>
              <span className="lu-card__check" aria-hidden="true"><Check size={14} strokeWidth={3} /></span>
              <span className="lu-card__art">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={`/avatars/${id}.webp`} alt="" />
              </span>
              0{id}
            </button>
          ))}
          {value.avatarUrl ? (
            <button type="button" className="lu-card" aria-pressed={value.avatarId === "up"} aria-label="Your photo" onClick={() => { playSound("tick"); onPick("up", value.avatarUrl); }}>
              <span className="lu-card__check" aria-hidden="true"><Check size={14} strokeWidth={3} /></span>
              <span className="lu-card__art" style={shape === "circle" ? undefined : { borderRadius: 0 }}>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={value.avatarUrl} alt="" />
              </span>
              You
            </button>
          ) : null}
          <button type="button" className="lu-card" aria-label={value.avatarUrl ? "Upload a different photo" : "Upload a photo"} onClick={() => fileRef.current?.click()}>
            <span className="lu-card__art"><Upload size={26} strokeWidth={1.5} aria-hidden /></span>
            {value.avatarUrl ? "Change" : "Upload"}
          </button>
        </div>
        <input ref={fileRef} type="file" accept="image/*" hidden onChange={pickFile} data-testid="avatar-file" />
      </Sheet>
      {cropSrc && (
        <CropDialog src={cropSrc} initialShape={shape} onCancel={() => setCropSrc("")} onUse={(url, sh) => { setShape(sh); onPick("up", url); setCropSrc(""); }} />
      )}
    </>
  );
}

export function PlayerCard({ game, id, errors, onChange }: { game: GameState; id: Identity; errors: IdentityErrors; onChange: (p: Partial<Identity>) => void }) {
  const [picking, setPicking] = useState(false);
  const o = overallProgress(game.domains);
  const rank = rankForLevel(o.level);
  return (
    <SystemWindow title="PLAYER">
      <div className="pf-stack">
        <div className="pf-av">
          <Avatar player={{ avatarId: id.avatarId, avatarUrl: id.avatarUrl }} size={104} />
          <div className="pf-av__side">
            <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={() => setPicking(true)}>Change avatar</button>
            <span className="cap">PNG OR JPG, CROPPED TO FIT</span>
          </div>
        </div>
        <div className="lu-field fw">
          <label className="lu-label" htmlFor="pf-nick">Nickname</label>
          <input id="pf-nick" className={`lu-input${errors.nickname ? " is-error" : ""}`} maxLength={MAX_NICKNAME} value={id.nickname} autoComplete="off" aria-invalid={!!errors.nickname} aria-describedby={errors.nickname ? "pf-nick-e" : undefined} onChange={(e) => onChange({ nickname: e.target.value.slice(0, MAX_NICKNAME) })} />
          <div className="pf-row">
            {errors.nickname ? <div className="lu-msg" id="pf-nick-e" role="alert">{errors.nickname}</div> : <span />}
            <span className="cap">{id.nickname.length} / {MAX_NICKNAME}</span>
          </div>
        </div>
        <div className="pf-rank">
          <RankBadge rank={rank} size={56} />
          <div>
            <div className="cap">RANK</div>
            <div className="pf-rank__v">{rankTitle(rank).toUpperCase()} · LEVEL {o.level}</div>
            <EquippedTitle game={game} />
            <div className="cap" style={{ letterSpacing: ".1em", marginTop: 6 }}>COMES FROM YOUR LEVEL. NOT EDITABLE.</div>
          </div>
        </div>
      </div>
      {picking && <AvatarPicker value={id} onPick={(avatarId, avatarUrl) => onChange({ avatarId, avatarUrl })} onClose={() => setPicking(false)} />}
    </SystemWindow>
  );
}

export function DetailsCard({ id, errors, canSave, saved, error, onChange, onSave }: { id: Identity; errors: IdentityErrors; canSave: boolean; saved: boolean; error?: string; onChange: (p: Partial<Identity>) => void; onSave: () => void }) {
  return (
    <SystemWindow title="PERSONAL DETAILS">
      <form className="pf-grid" noValidate onSubmit={(e) => { e.preventDefault(); if (canSave) onSave(); }}>
        <div className="lu-field fw">
          <label className="lu-label" htmlFor="pf-name">Real name</label>
          <input id="pf-name" className={`lu-input${errors.realName ? " is-error" : ""}`} value={id.realName} autoComplete="off" aria-invalid={!!errors.realName} onChange={(e) => onChange({ realName: e.target.value })} />
          {errors.realName && <div className="lu-msg" role="alert">{errors.realName}</div>}
        </div>
        <div className="lu-field fw">
          <label className="lu-label" htmlFor="pf-dob">Date of birth</label>
          <input id="pf-dob" type="date" className="lu-input" value={id.dateOfBirth} onChange={(e) => onChange({ dateOfBirth: e.target.value })} />
        </div>
        <div className="lu-field fw pf-full">
          <span className="lu-label" id="pf-gl">Gender</span>
          <div className="lu-seg" role="radiogroup" aria-labelledby="pf-gl" style={{ display: "flex", width: "100%" }}>
            {GENDERS.map((g) => (
              <button key={g} type="button" role="radio" aria-checked={id.gender === g} style={{ flex: 1, padding: "0 4px" }} onClick={() => { playSound("tick"); onChange({ gender: g }); }}>{g}</button>
            ))}
          </div>
        </div>
        <div className="lu-field fw">
          <label className="lu-label" htmlFor="pf-kg">Body weight</label>
          <div className={`lu-affix${errors.weight ? " is-error" : ""}`}>
            <input id="pf-kg" className={`lu-input${errors.weight ? " is-error" : ""}`} inputMode="decimal" value={id.weight} aria-invalid={!!errors.weight} onChange={(e) => onChange({ weight: e.target.value })} />
            <span className="lu-unit" aria-hidden="true">KG</span>
          </div>
          {errors.weight && <div className="lu-msg" role="alert">{errors.weight}</div>}
        </div>
        <div className="lu-field fw">
          <label className="lu-label" htmlFor="pf-cm">Height</label>
          <div className={`lu-affix${errors.height ? " is-error" : ""}`}>
            <input id="pf-cm" className={`lu-input${errors.height ? " is-error" : ""}`} inputMode="decimal" value={id.height} aria-invalid={!!errors.height} onChange={(e) => onChange({ height: e.target.value })} />
            <span className="lu-unit" aria-hidden="true">CM</span>
          </div>
          {errors.height && <div className="lu-msg" role="alert">{errors.height}</div>}
        </div>
        <div className="pf-save pf-full">
          <button type="submit" className="lu-btn lu-btn--sm" disabled={!canSave}>Save changes</button>
          {saved && <span role="status" className="pf-ok"><Check size={16} strokeWidth={2.25} aria-hidden />SAVED</span>}
          {error && <span className="lu-msg" role="alert">{error.toUpperCase()}</span>}
        </div>
      </form>
    </SystemWindow>
  );
}
