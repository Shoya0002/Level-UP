"use client";

import { ChevronDown } from "lucide-react";
import type { ReactNode } from "react";
import type { Domain } from "@/lib/game/types";

export const MAX = 40;
export const fmtNum = (n: number) => n.toLocaleString("en-US");
export const fmtRange = (lo: number, hi: number) => `${fmtNum(lo)}–${fmtNum(hi)}`;

/** Label + control + optional error, as in the approved forms. */
export function Field({ id, label, children, help, error }: { id: string; label: string; children: ReactNode; help?: string; error?: string }) {
  return (
    <div className="lu-field fw">
      <label className="lu-label" htmlFor={id}>{label}</label>
      {children}
      {error ? <div className="lu-msg" role="alert">{error}</div> : help ? <div className="lu-help">{help}</div> : null}
    </div>
  );
}

export function DomainSelect({ id, domains, value, onChange }: { id: string; domains: Domain[]; value: string; onChange: (v: string) => void }) {
  return (
    <div className="lu-selectwrap">
      <select id={id} className="lu-select" value={value} onChange={(e) => onChange(e.target.value)}>
        <option value="">Select a domain</option>
        {domains.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
      </select>
      <ChevronDown size={20} aria-hidden />
    </div>
  );
}

/** The "SET BY THE SYSTEM" read-only panel. */
export function SystemPanel({ children, empty }: { children?: ReactNode; empty: string }) {
  return (
    <div className="qf-sys">
      <div className="cap">SET BY THE SYSTEM</div>
      {children ?? <div className="lu-help">{empty}</div>}
    </div>
  );
}
