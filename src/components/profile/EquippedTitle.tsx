"use client";

import { Award } from "lucide-react";
import type { GameState } from "@/lib/game/types";

/** The title the player chose to show under their nickname (nothing when none is equipped). */
export function EquippedTitle({ game }: { game: Pick<GameState, "titles" | "equippedTitle"> }) {
  const t = game.titles.find((x) => x.key === game.equippedTitle);
  if (!t) return null;
  return (
    <div className="ttl-eq" data-testid="equipped-title">
      <Award size={14} strokeWidth={2} aria-hidden />
      <span>{t.name}</span>
    </div>
  );
}
