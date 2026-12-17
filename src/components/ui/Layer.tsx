"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { createPortal } from "react-dom";

const FOCUSABLE = 'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

/** Keeps focus inside the dialog, closes on Escape, and gives focus back when it closes. */
function useDialog(ref: React.RefObject<HTMLElement | null>, onClose: () => void) {
  const close = useRef(onClose);
  useEffect(() => { close.current = onClose; });
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const prev = document.activeElement as HTMLElement | null;
    const items = () => Array.from(el.querySelectorAll<HTMLElement>(FOCUSABLE));
    (el.querySelector<HTMLElement>("[data-autofocus]") ?? items()[0] ?? el).focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") { e.stopPropagation(); close.current(); return; }
      if (e.key !== "Tab") return;
      const f = items();
      if (f.length === 0) return;
      const first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    };
    document.addEventListener("keydown", onKey, true);
    return () => { document.removeEventListener("keydown", onKey, true); prev?.focus?.(); };
  }, [ref]);
}

function Portal({ children }: { children: ReactNode }) {
  if (typeof document === "undefined") return null;
  return createPortal(children, document.body);
}

/** Side sheet on desktop, bottom sheet on phones (see quests.css). */
export function Sheet({ title, onClose, children, foot, labelId }: { title: string; onClose: () => void; children: ReactNode; foot?: ReactNode; labelId: string }) {
  const ref = useRef<HTMLElement>(null);
  useDialog(ref, onClose);
  return (
    <Portal>
      <div className="layer">
        <div className="lu-scrim" onClick={onClose} />
        <aside ref={ref} className="lu-sheet qsheet" role="dialog" aria-modal="true" aria-labelledby={labelId} tabIndex={-1}>
          <div className="lu-sheet__head">
            <span id={labelId}>{title}</span>
            <button type="button" className="lu-icobtn" aria-label="Close" onClick={onClose}>
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12" /></svg>
            </button>
          </div>
          <div className="lu-sheet__body" tabIndex={0}>{children}</div>
          {foot && <div className="lu-sheet__foot">{foot}</div>}
        </aside>
      </div>
    </Portal>
  );
}

/** Centered confirmation window (contract, abandon). Not dismissed by the scrim, only by its own buttons or Escape. */
export function Modal({ title, onClose, children, role = "dialog", bar = "SYSTEM" }: { title: string; onClose: () => void; children: ReactNode; role?: "dialog" | "alertdialog"; bar?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  useDialog(ref, onClose);
  return (
    <Portal>
      <div className="layer layer--center">
        <div className="lu-scrim" />
        <div ref={ref} className="lu-window lu-window--hero lu-modal" role={role} aria-modal="true" aria-labelledby="modal-title" tabIndex={-1}>
          <div className="lu-window__in">
            <div className="lu-window__bar"><span>[ {bar} ]</span></div>
            <div className="lu-window__body">
              <h2 className="lu-modal__title" id="modal-title">{title}</h2>
              {children}
            </div>
          </div>
        </div>
      </div>
    </Portal>
  );
}
