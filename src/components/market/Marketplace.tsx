"use client";

import { useState } from "react";
import { Coins, Pencil, Store, Trash2, TriangleAlert } from "lucide-react";
import { RANK_ORDER, type RankId } from "@/lib/game/rules";
import { canAfford } from "@/lib/game/potions";
import type { Potion } from "@/lib/game/types";
import { Modal } from "@/components/ui/Layer";
import { RankBadge } from "@/components/ui/RankBadge";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { fmtNum } from "@/components/quests/shared";
import { useGame } from "@/store/game";
import { PotionForm } from "./PotionForm";

export const RANKS_DESC: RankId[] = [...RANK_ORDER].reverse();

export function RankChips({ value, onChange }: { value: RankId | "All"; onChange: (v: RankId | "All") => void }) {
  return (
    <div className="lu-chips mk-chips" role="group" aria-label="Filter by rank">
      {(["All", ...RANKS_DESC] as const).map((r) => (
        <button key={r} type="button" className="lu-chip" aria-pressed={value === r} onClick={() => onChange(r)}>{r}</button>
      ))}
    </div>
  );
}

export function MarketHead({ onCreate }: { onCreate: () => void }) {
  return <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary qs-new" onClick={onCreate}>+ Create potion</button>;
}

export function Marketplace({ createOpen, onCreate, onCloseCreate }: { createOpen: boolean; onCreate: () => void; onCloseCreate: () => void }) {
  const game = useGame((s) => s.game);
  const buy = useGame((s) => s.buy);
  const remove = useGame((s) => s.removePotion);
  const [filter, setFilter] = useState<RankId | "All">("All");
  const [buying, setBuying] = useState<string | null>(null);
  const [editing, setEditing] = useState<string | null>(null);
  const [removing, setRemoving] = useState<string | null>(null);
  const [live, setLive] = useState("");
  const sorted = [...game.potions].sort((a, b) => RANK_ORDER.indexOf(b.rank) - RANK_ORDER.indexOf(a.rank));
  const list = sorted.filter((p) => filter === "All" || p.rank === filter);
  const find = (id: string | null) => game.potions.find((p) => p.id === id);
  const target = find(buying), editQ = find(editing), delQ = find(removing);
  const need = target ? target.price - game.drachmae : 0;

  const card = (p: Potion) => {
    const poor = !canAfford(game, p);
    const owned = game.inventory[p.id] ?? 0;
    return (
      <li key={p.id} className={`lu-potion mk-card${p.rank === "S" ? " lu-potion--special" : ""}${poor ? " is-locked" : ""}`}>
        <button type="button" className="mk-card__open" onClick={() => setBuying(p.id)}>
          <span className="lu-potion__top"><RankBadge rank={p.rank} size={44} /><span className={`lu-badge${p.rank === "S" ? " lu-badge--special" : ""}`}>{p.category.toUpperCase()}</span></span>
          <h3 className="lu-potion__name">{p.name}</h3>
          <p className="lu-potion__effect">{p.effect}</p>
          <span className="lu-potion__foot">
            {poor ? (
              <span className="lu-need"><TriangleAlert size={14} aria-hidden /> Need {fmtNum(p.price - game.drachmae)} more</span>
            ) : (
              <span className="lu-drach lu-drach--sm"><Coins size={18} aria-hidden /><b>{fmtNum(p.price)}</b></span>
            )}
            {owned > 0 && <span className="lu-badge lu-badge--success">×{owned} owned</span>}
          </span>
        </button>
        <span className="mk-card__tools">
          <button type="button" className="lu-icobtn" aria-label={`Edit ${p.name}`} onClick={() => setEditing(p.id)}><Pencil size={16} aria-hidden /></button>
          <button type="button" className="lu-icobtn" aria-label={`Remove ${p.name}`} onClick={() => setRemoving(p.id)}><Trash2 size={16} aria-hidden /></button>
        </span>
      </li>
    );
  };

  return (
    <>
      <SystemWindow title="MARKETPLACE" className="fu">
        {game.potions.length === 0 ? (
          <div className="hm-empty">
            <span style={{ color: "var(--border-control)" }}><Store size={44} strokeWidth={1.25} aria-hidden /></span>
            <h3>No potions in the market</h3>
            <p>Potions are rewards you create yourself, then buy with Drachmae. Create your first one.</p>
            <button type="button" className="lu-btn" onClick={onCreate}>Create potion</button>
          </div>
        ) : (
          <>
            <RankChips value={filter} onChange={setFilter} />
            {list.length === 0 ? (
              <div className="hm-empty"><p>No potions of this rank in the market.</p></div>
            ) : (
              <ul className="mk-grid">{list.map(card)}</ul>
            )}
          </>
        )}
      </SystemWindow>

      {createOpen && <PotionForm onClose={onCloseCreate} onSaved={(n) => { onCloseCreate(); setLive(`${n} is now in the Marketplace.`); }} />}
      {editQ && <PotionForm potion={editQ} onClose={() => setEditing(null)} onSaved={(n) => { setEditing(null); setLive(`${n} updated.`); }} />}

      {target && (
        <Modal title="Buy potion" onClose={() => setBuying(null)}>
          <dl className="lu-modal__rows">
            <dt>Potion</dt><dd>{target.name}</dd>
            <dt>Rank</dt><dd>{target.rank}</dd>
            <dt>Cost</dt><dd>{fmtNum(target.price)} DR</dd>
          </dl>
          <p className="mk-grants">This potion grants temporary permission.</p>
          {need > 0 && <p className="lu-need" style={{ margin: "0 0 16px" }}><TriangleAlert size={16} aria-hidden /> Need {fmtNum(need)} more Drachmae</p>}
          <div className="lu-modal__actions">
            <button type="button" className="lu-btn lu-btn--sm" style={{ flex: 1 }} disabled={need > 0} onClick={() => { buy(target.id); setBuying(null); setLive(`${target.name} bought for ${target.price} Drachmae. It is in your Inventory.`); }}>Buy potion</button>
            <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" style={{ flex: 1 }} onClick={() => setBuying(null)}>Cancel</button>
          </div>
        </Modal>
      )}
      {delQ && (
        <Modal title="Remove potion?" role="alertdialog" onClose={() => setRemoving(null)}>
          <dl className="lu-modal__rows"><dt>Potion</dt><dd>{delQ.name}</dd></dl>
          <p className="mk-grants">It leaves the Marketplace. Copies you already own stay in your Inventory.</p>
          <div className="lu-modal__actions">
            <button type="button" data-autofocus className="lu-btn lu-btn--sm" style={{ flex: 1 }} onClick={() => setRemoving(null)}>Keep potion</button>
            <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary qs-abandon" style={{ flex: 1 }} onClick={() => { remove(delQ.id); setRemoving(null); setLive(`${delQ.name} removed from the Marketplace.`); }}>Remove potion</button>
          </div>
        </Modal>
      )}
      <div className="sr" role="status" aria-live="polite">{live}</div>
    </>
  );
}
