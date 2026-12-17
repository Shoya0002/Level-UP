"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { AlertCircle, Plus, X } from "lucide-react";
import { FieldError, Steps } from "@/components/onboarding/bits";
import { WeightPips } from "@/components/onboarding/WeightPips";
import { playSound } from "@/lib/fx/audio";
import { useGame } from "@/store/game";

const two = (n: number) => (n < 10 ? `0${n}` : `${n}`);
let seq = 0;

export default function Domains() {
  const router = useRouter();
  const domains = useGame((s) => s.draft.domains);
  const patch = useGame((s) => s.patchDraft);
  const [adding, setAdding] = useState(false);
  const [newName, setNewName] = useState("");
  const [newWeight, setNewWeight] = useState(5);

  const trimmed = newName.trim();
  const duplicate = domains.some((d) => d.name.toLowerCase() === trimmed.toLowerCase());
  const setWeight = (id: string, weight: number) => patch({ domains: domains.map((d) => (d.id === id ? { ...d, weight } : d)) });
  const remove = (id: string) => { playSound("tick"); patch({ domains: domains.filter((d) => d.id !== id) }); };
  const reset = () => { setAdding(false); setNewName(""); setNewWeight(5); };
  const confirmAdd = () => {
    if (!trimmed || duplicate) return;
    playSound("lock");
    patch({ domains: [...domains, { id: `d-${Date.now()}-${seq++}`, name: trimmed, weight: newWeight }] });
    reset();
  };

  return (
    <main className="ob ob--top">
      <Steps n={2} title="DOMAIN CONFIGURATION" lead="Higher weight means a domain counts more toward your overall level." />
      <div className="dm-list pc-wrap">
        {domains.map((d) => (
          <div key={d.id} className="dm-row">
            <div className="dm-l1">
              <span className="dm-name">{d.name}</span>
              <span className="dm-val" aria-label={`Weight ${d.weight}`}>{two(d.weight)}</span>
              <button type="button" className="dm-x" aria-label={`Remove ${d.name}`} onClick={() => remove(d.id)}><X size={18} aria-hidden /></button>
            </div>
            <WeightPips name={d.name} value={d.weight} onChange={(n) => setWeight(d.id, n)} />
          </div>
        ))}
        {domains.length === 0 && (
          <div className="lu-msg" role="alert" style={{ padding: "8px 0" }}>
            <AlertCircle size={14} aria-hidden /> At least one domain required
          </div>
        )}
        {adding ? (
          <div className="dm-row dm-add" style={{ flexDirection: "column", alignItems: "stretch", padding: "16px 12px 16px 16px" }}>
            <div className="dm-l1" style={{ display: "flex" }}>
              <input
                className="lu-input" style={{ flex: 1, height: 48 }} placeholder="Domain name" aria-label="Domain name" maxLength={24} value={newName} autoFocus
                onChange={(e) => setNewName(e.target.value)}
                onKeyDown={(e) => { if (e.key === "Enter") confirmAdd(); if (e.key === "Escape") reset(); }}
              />
              <button type="button" className="dm-x" aria-label="Cancel" onClick={reset}><X size={18} aria-hidden /></button>
            </div>
            <div className="dm-l1" style={{ display: "flex" }}>
              <div style={{ flex: 1 }}>
                <WeightPips name="the new domain" value={newWeight} onChange={setNewWeight} />
              </div>
              <span className="dm-val" style={{ display: "block" }}>{two(newWeight)}</span>
            </div>
            {duplicate && <FieldError>You already have this domain</FieldError>}
            <button type="button" className="lu-btn lu-btn--sm lu-btn--block" onClick={confirmAdd} disabled={!trimmed || duplicate}>Add domain</button>
          </div>
        ) : (
          <button type="button" className="lu-btn lu-btn--secondary lu-btn--sm" style={{ alignSelf: "flex-start" }} onClick={() => setAdding(true)}>
            <Plus size={16} aria-hidden /> Add domain
          </button>
        )}
      </div>
      <div className="ob__nav">
        <Link href="/onboarding/details" className="lu-btn lu-btn--secondary" style={{ textDecoration: "none" }}>Back</Link>
        <button type="button" className="lu-btn" disabled={domains.length === 0} onClick={() => { playSound("bell"); router.push("/onboarding/player"); }}>Continue</button>
      </div>
    </main>
  );
}
