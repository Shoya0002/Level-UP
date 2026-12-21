"use client";

import { useEffect, useState, type ComponentType } from "react";
import { BarChart3, BookOpen, CalendarCheck, FlaskConical, Scroll, TrendingUp, type LucideProps } from "lucide-react";
import { Modal } from "@/components/ui/Layer";
import { playSound } from "@/lib/fx/audio";
import { DAILY_RANKS, RANKS } from "@/lib/game/rules";

interface Page { icon: ComponentType<LucideProps>; title: string; lead: string; points: string[] }

const dailyRanks = [...DAILY_RANKS].sort().join(" / ");

const PAGES: Page[] = [
  {
    icon: BookOpen,
    title: "Welcome, Player",
    lead: "The System turns discipline into power.",
    points: [
      "Your life is split into domains, such as Career, Health and Studies.",
      "Finish quests to earn XP in those domains and level up.",
      "Skip your duties and you lose progress, so the System keeps you honest.",
    ],
  },
  {
    icon: CalendarCheck,
    title: "Daily quests",
    lead: "Small habits you repeat every day.",
    points: [
      `Create them in Quests, under Daily. Ranks ${dailyRanks}.`,
      "They renew by themselves each day and can never be deleted.",
      "To finish one, press and hold it on Home.",
      "Anything left undone when the day ends costs XP.",
    ],
  },
  {
    icon: Scroll,
    title: "Special quests",
    lead: "Big goals with a deadline and a big reward.",
    points: [
      "Create one in Quests, under Special: pick a domain, a rank and up to 30 days.",
      "Sign the contract to accept it. The timer starts only then.",
      "Abandoning it, or missing the deadline, counts as failure.",
      "You can take quests of your own rank or below, plus one rank above.",
    ],
  },
  {
    icon: TrendingUp,
    title: "XP, levels and ranks",
    lead: "Every quest feeds the domain it belongs to, and your overall level.",
    points: [
      "Your overall level gets the quest's XP too: more from heavier domains, less from lighter ones.",
      `Ranks climb from ${RANKS.E.title} to ${RANKS.S.title}. Levels and ranks can fall too.`,
      "Press and hold the XP bar on Home to see exact numbers.",
      "An amber bar means XP is at stake. A red bar means failing would drop you a level.",
    ],
  },
  {
    icon: FlaskConical,
    title: "Drachmae and the Market",
    lead: "Earn Drachmae, then spend it on rewards you choose.",
    points: [
      "Quests pay Drachmae. Special quests pay a chest. Failing never costs any.",
      "In Market, create a potion for a reward you want, such as a 2-hour gaming session.",
      "Buy it with Drachmae, then use it from Inventory when you have earned it.",
    ],
  },
  {
    icon: BarChart3,
    title: "Track your progress",
    lead: "See where you are strong and where you slip.",
    points: [
      "Stats shows your radar, a daily grid, domain levels and your history.",
      "Profile holds your domains, day-end time, notifications and titles.",
      "You can open this guide again from Profile, under About.",
    ],
  },
];

/** The first-visit guide: step-by-step pages in a System window. Escape and Skip both count as closing it. */
export function SystemGuide({ onClose }: { onClose: () => void }) {
  const [i, setI] = useState(0);
  const last = i === PAGES.length - 1;
  const page = PAGES[i];
  const Icon = page.icon;

  const go = (n: number) => {
    if (n < 0 || n >= PAGES.length || n === i) return;
    playSound("tick");
    setI(n);
  };

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "ArrowRight") { e.preventDefault(); go(i + 1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); go(i - 1); }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  return (
    <Modal title="System guide" bar="SYSTEM GUIDE" onClose={onClose}>
      <div className="gd" aria-live="polite">
        <div className="gd__count">{String(i + 1).padStart(2, "0")} / {String(PAGES.length).padStart(2, "0")}</div>
        <div className="gd__page" key={i}>
          <div className="gd__head">
            <span className="gd__icon" aria-hidden="true"><Icon size={22} strokeWidth={1.75} /></span>
            <h3 className="gd__title">{page.title}</h3>
          </div>
          <p className="gd__lead">{page.lead}</p>
          <ul className="gd__list">
            {page.points.map((p) => <li key={p}>{p}</li>)}
          </ul>
        </div>
      </div>
      <div className="gd__pips" role="group" aria-label="Guide pages">
        {PAGES.map((p, n) => (
          <button key={p.title} type="button" className="gd__pip" aria-label={`Page ${n + 1}: ${p.title}`} aria-current={n === i ? "step" : undefined} onClick={() => go(n)} />
        ))}
      </div>
      <div className="lu-modal__actions gd__actions">
        {!last && <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={onClose}>Skip</button>}
        <span className="gd__gap" />
        {i > 0 && <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={() => go(i - 1)}>Back</button>}
        {last
          ? <button type="button" data-autofocus className="lu-btn lu-btn--sm" onClick={onClose}>Enter the system</button>
          : <button type="button" data-autofocus className="lu-btn lu-btn--sm" onClick={() => go(i + 1)}>Next</button>}
      </div>
    </Modal>
  );
}
