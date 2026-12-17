import type { CSSProperties, ReactNode } from "react";

/** The System window: clipped corners, 1px border, a title bar like "[ PLAYER STATUS ]". */
export function SystemWindow({ title, right, children, hero = false, style, className = "", bodyStyle }: { title: string; right?: ReactNode; children: ReactNode; hero?: boolean; style?: CSSProperties; className?: string; bodyStyle?: CSSProperties }) {
  return (
    <section className={`lu-window${hero ? " lu-window--hero" : ""} ${className}`} style={style} aria-label={title.replace(/[[\]]/g, "").trim()}>
      <div className="lu-window__in">
        <div className="lu-window__bar">
          <span>[ {title} ]</span>
          {right ?? (
            <span style={{ display: "flex", gap: 6 }} aria-hidden="true">
              <i style={{ width: 6, height: 6, background: "var(--accent)", display: "block" }} />
              <i style={{ width: 6, height: 6, background: "var(--accent-azure)", display: "block" }} />
              <i style={{ width: 6, height: 6, background: "var(--border-control)", display: "block" }} />
            </span>
          )}
        </div>
        <div className="lu-window__body" style={bodyStyle}>{children}</div>
      </div>
    </section>
  );
}
