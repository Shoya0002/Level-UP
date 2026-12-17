"use client";

import { useRouter } from "next/navigation";
import { FieldError, Steps } from "@/components/onboarding/bits";
import { playSound } from "@/lib/fx/audio";
import { GENDERS, validateDetails } from "@/lib/validation/details";
import { useGame } from "@/store/game";

export default function Details() {
  const router = useRouter();
  const d = useGame((s) => s.draft);
  const patch = useGame((s) => s.patchDraft);
  const { errors, valid } = validateDetails({ realName: d.realName, dateOfBirth: d.dateOfBirth, gender: d.gender, weight: d.weight, height: d.height });

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!valid) return;
    playSound("bell");
    router.push("/onboarding/domains");
  };

  return (
    <main className="ob ob--top">
      <Steps n={1} title="PLAYER REGISTRATION" sub="ALL FIELDS ARE REQUIRED" />
      <form className="ob__form" onSubmit={submit} noValidate>
        <div className="lu-field">
          <label className="lu-label" htmlFor="nm">Real name</label>
          <input id="nm" className="lu-input" value={d.realName} onChange={(e) => patch({ realName: e.target.value })} aria-invalid={!!errors.realName} aria-describedby={errors.realName ? "nm-e" : undefined} placeholder="Enter your name" autoComplete="off" />
          {errors.realName && <FieldError id="nm-e">{errors.realName}</FieldError>}
        </div>
        <div className="lu-field">
          <label className="lu-label" htmlFor="db">Date of birth</label>
          <input id="db" type="date" className="lu-input" value={d.dateOfBirth} onChange={(e) => patch({ dateOfBirth: e.target.value })} aria-invalid={!!errors.dateOfBirth} aria-describedby={errors.dateOfBirth ? "db-e" : undefined} />
          {errors.dateOfBirth && <FieldError id="db-e">{errors.dateOfBirth}</FieldError>}
        </div>
        <div className="lu-field">
          <span className="lu-label" id="gl">Gender</span>
          <div className="lu-seg" role="radiogroup" aria-labelledby="gl" style={{ display: "flex", width: "100%" }}>
            {GENDERS.map((g) => (
              <button key={g} type="button" role="radio" aria-checked={d.gender === g} style={{ flex: 1, padding: "0 4px" }} onClick={() => { playSound("tick"); patch({ gender: g }); }}>
                {g}
              </button>
            ))}
          </div>
        </div>
        <div className="ob__two">
          <div className="lu-field">
            <label className="lu-label" htmlFor="wt">Weight</label>
            <div className={`lu-affix${errors.weight ? " is-error" : ""}`}>
              <input id="wt" className="lu-input" inputMode="decimal" value={d.weight} onChange={(e) => patch({ weight: e.target.value })} aria-invalid={!!errors.weight} aria-describedby={errors.weight ? "wt-e" : undefined} placeholder="0" aria-label="Weight in kilograms" />
              <span className="lu-unit" aria-hidden="true">KG</span>
            </div>
            {errors.weight && <FieldError id="wt-e">{errors.weight}</FieldError>}
          </div>
          <div className="lu-field">
            <label className="lu-label" htmlFor="ht">Height</label>
            <div className={`lu-affix${errors.height ? " is-error" : ""}`}>
              <input id="ht" className="lu-input" inputMode="decimal" value={d.height} onChange={(e) => patch({ height: e.target.value })} aria-invalid={!!errors.height} aria-describedby={errors.height ? "ht-e" : undefined} placeholder="0" aria-label="Height in centimetres" />
              <span className="lu-unit" aria-hidden="true">CM</span>
            </div>
            {errors.height && <FieldError id="ht-e">{errors.height}</FieldError>}
          </div>
        </div>
        <button type="submit" className="lu-btn lu-btn--block" disabled={!valid} style={{ marginTop: 4 }}>Register</button>
      </form>
    </main>
  );
}
