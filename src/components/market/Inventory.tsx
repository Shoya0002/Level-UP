"use client";

import Link from "next/link";
import { useState } from "react";
import { Check, FlaskConical } from "lucide-react";
import { findPotion } from "@/lib/game/potions";
import type { RankId } from "@/lib/game/rules";
import type { Potion } from "@/lib/game/types";
import { Sheet } from "@/components/ui/Layer";
import { RankBadge } from "@/components/ui/RankBadge";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { useGame } from "@/store/game";
import { RANKS_DESC, RankChips } from "./Marketplace";

export function inventoryList(g: { potions: Potion[]; retired: Potion[]; inventory: Record<string, number> }): { potion: Potion; qty: number }[] {
  return [...g.potions, ...g.retired.filter((r) => !g.potions.some((p) => p.id === r.id))]
    .map((potion) => ({ potion, qty: g.inventory[potion.id] ?? 0 }))
    .filter((x) => x.qty > 0);
}

export function InventoryHead() {
  const game = useGame((s) => s.game);
  const total = inventoryList(game).reduce((a, x) => a + x.qty, 0);
  return <span className="cap">{total} {total === 1 ? "POTION" : "POTIONS"} OWNED</span>;
}

export function Inventory() {
  const game = useGame((s) => s.game);
  const drink = useGame((s) => s.drink);
  const [filter, setFilter] = useState<RankId | "All">("All");
  const [openId, setOpenId] = useState<string | null>(null);
  const [granted, setGranted] = useState(false);
  const [live, setLive] = useState("");
  const owned = inventoryList(game);
  const open = openId ? findPotion(game, openId) : undefined;
  const qty = open ? game.inventory[open.id] ?? 0 : 0;

  return (
    <>
      <SystemWindow title="INVENTORY" className="fu">
        {owned.length === 0 ? (
          <div className="hm-empty">
            <span style={{ color: "var(--border-control)" }}><FlaskConical size={44} strokeWidth={1.25} aria-hidden /></span>
            <h3>No potions owned</h3>
            <p>Buy potions in the Marketplace. They show up here, ready to use.</p>
            <Link href="/market" className="lu-btn" style={{ textDecoration: "none" }}>Open marketplace</Link>
          </div>
        ) : (
          <>
            <RankChips value={filter} onChange={setFilter} />
            {RANKS_DESC.filter((r) => filter === "All" || filter === r).map((r) => {
              const items = owned.filter((x) => x.potion.rank === r);
              return (
                <section key={r} className="mk-group" aria-label={`${r} rank`}>
                  <div className="mk-gh"><RankBadge rank={r} size={32} /><span>{r} RANK</span><i /></div>
                  {items.length === 0 ? (
                    <div className="mk-none">No {r}-Rank potions owned</div>
                  ) : (
                    <ul className="mk-grid">
                      {items.map(({ potion: p, qty: q }) => (
                        <li key={p.id} className={`lu-potion mk-card${p.rank === "S" ? " lu-potion--special" : ""}`}>
                          <button type="button" className="mk-card__open" onClick={() => { setOpenId(p.id); setGranted(false); }}>
                            <span className="lu-potion__top"><RankBadge rank={p.rank} size={44} /><span className={`lu-badge${p.rank === "S" ? " lu-badge--special" : ""}`}>{p.category.toUpperCase()}</span></span>
                            <h3 className="lu-potion__name">{p.name}</h3>
                            <p className="lu-potion__effect">{p.effect}</p>
                            <span className="lu-potion__foot"><span className="cap">OWNED</span><span className="lu-badge lu-badge--success">×{q}</span></span>
                          </button>
                        </li>
                      ))}
                    </ul>
                  )}
                </section>
              );
            })}
          </>
        )}
      </SystemWindow>

      {open && (
        <Sheet
          title="Potion detail"
          labelId="inv-title"
          onClose={() => { setOpenId(null); setGranted(false); }}
          foot={<button type="button" className="lu-btn lu-btn--block" disabled={qty === 0} onClick={() => { drink(open.id); setGranted(true); setLive(`Permission granted: ${open.name}. The potion was consumed.`); }}>Use potion</button>}
        >
          <div className="mk-detail">
            <RankBadge rank={open.rank} size={56} />
            <div>
              <span className={`lu-badge${open.rank === "S" ? " lu-badge--special" : ""}`}>{open.category.toUpperCase()}</span>
              <h2>{open.name}</h2>
            </div>
          </div>
          <dl className="qd-facts">
            <div><dt className="cap">ALLOWS</dt><dd style={{ fontSize: 13, textAlign: "right" }}>{open.effect}</dd></div>
            <div><dt className="cap">USAGE RULE</dt><dd style={{ fontSize: 13 }}>{open.rule}</dd></div>
            <div><dt className="cap">QUANTITY OWNED</dt><dd>×{qty}</dd></div>
          </dl>
          {granted && <p className="mk-granted" role="status"><Check size={18} strokeWidth={2.25} aria-hidden /> PERMISSION GRANTED</p>}
          {qty === 0 && <p className="mk-none-left">None left. Buy it again in the Marketplace.</p>}
        </Sheet>
      )}
      <div className="sr" role="status" aria-live="polite">{live}</div>
    </>
  );
}
