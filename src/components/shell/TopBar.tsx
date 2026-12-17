"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ChartColumn, Coins, House, Scroll, Store, User } from "lucide-react";
import { useGame } from "@/store/game";
import { MuteButton } from "./MuteButton";

const TABS = [
  { href: "/market", label: "Market", Icon: Store },
  { href: "/stats", label: "Stats", Icon: ChartColumn },
  { href: "/home", label: "Home", Icon: House },
  { href: "/quests", label: "Quests", Icon: Scroll },
  { href: "/profile", label: "Profile", Icon: User },
] as const;

export function TopBar() {
  const path = usePathname();
  const drachmae = useGame((s) => s.game.drachmae);
  return (
    <header className="tb">
      <Link href="/home" className="tb__logo" aria-label="Level Up, home">
        <svg width="40" height="40" viewBox="0 0 24 24" role="img" aria-label="Level Up">
          <polygon points="12,1.5 21.5,7 21.5,17 12,22.5 2.5,17 2.5,7" fill="none" stroke="#00D9FF" strokeWidth="1.4" />
          <path d="M8 13.5l4-4 4 4M8 17l4-4 4 4" fill="none" stroke="#EAF4FF" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </Link>
      <nav className="tb__nav" aria-label="Main">
        {TABS.map(({ href, label, Icon }) => {
          const on = path === href || path.startsWith(`${href}/`);
          return (
            <Link key={href} href={href} className={`tile${on ? " on" : ""}`} aria-label={label} aria-current={on ? "page" : undefined}>
              <Icon size={24} strokeWidth={1.75} aria-hidden />
              <span>{label}</span>
            </Link>
          );
        })}
      </nav>
      <div className="tb__bal" role="status" aria-label={`Drachmae balance ${drachmae.toLocaleString("en-US")}`}>
        <Coins size={22} strokeWidth={1.75} aria-hidden />
        <span className="tb__num">{drachmae.toLocaleString("en-US")}</span>
        <span className="tb__unit">DRACHMAE</span>
      </div>
      <MuteButton />
    </header>
  );
}
