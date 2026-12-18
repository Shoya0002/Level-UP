"use client";

import { Award, Check } from "lucide-react";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { playSound } from "@/lib/fx/audio";
import type { GameState } from "@/lib/game/types";
import { useGame } from "@/store/game";

const when = (ms: number) => new Date(ms).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });

/** Every title earned so far. One can be shown under the nickname (Home and Profile). */
export function TitlesCard({ game }: { game: GameState }) {
  const equip = useGame((s) => s.equipTitle);
  const none = game.titles.length === 0;
  return (
    <SystemWindow title="TITLES">
      {none ? (
        <p className="pf-p" style={{ margin: 0 }}>No titles yet. Finish a perfect day, reach a new rank or clear a special quest to earn your first one.</p>
      ) : (
        <>
          <p className="pf-p">Choose one to show under your nickname.</p>
          <div className="ttl-list" role="group" aria-label="Earned titles">
            {game.titles.map((t) => {
              const on = game.equippedTitle === t.key;
              return (
                <button key={t.key} type="button" className="ttl-item" aria-pressed={on} onClick={() => { playSound("tick"); void equip(on ? null : t.key); }}>
                  <span className="ttl-item__ic" aria-hidden><Award size={22} strokeWidth={1.75} /></span>
                  <span className="ttl-item__tx">
                    <b>{t.name}</b>
                    <span>{t.line}</span>
                    <span className="cap">EARNED {when(t.earnedAt).toUpperCase()}</span>
                  </span>
                  {on && <span className="ttl-item__on"><Check size={14} strokeWidth={3} aria-hidden /> SHOWN</span>}
                </button>
              );
            })}
          </div>
        </>
      )}
    </SystemWindow>
  );
}
