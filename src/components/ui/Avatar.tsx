import { User } from "lucide-react";
import type { Player } from "@/lib/game/types";

/** Hexagon avatar: one of the 7 preset pictures (public/avatars/1..7.webp) or the player's own cropped photo. */
const PRESETS = ["1", "2", "3", "4", "5", "6", "7"];

export function Avatar({ player, size }: { player: Pick<Player, "avatarId" | "avatarUrl">; size: number }) {
  const preset = PRESETS.includes(player.avatarId) ? `/avatars/${player.avatarId}.webp` : "";
  const photo = preset || (player.avatarId === "up" && player.avatarUrl);
  const id = `hxc-${size}`;
  return (
    <span className="hm-avatar" style={{ width: size, height: size, display: "inline-flex", position: "relative" }} role="img" aria-label="Player avatar">
      <svg width={size} height={size} viewBox="0 0 24 24" style={{ position: "absolute", inset: 0 }} aria-hidden="true">
        <defs><clipPath id={id}><polygon points="12,1 22,6.5 22,17.5 12,23 2,17.5 2,6.5" /></clipPath></defs>
        <polygon points="12,1 22,6.5 22,17.5 12,23 2,17.5 2,6.5" fill="#0B2340" />
        {photo ? <image href={photo as string} x="2" y="1" width="20" height="22" preserveAspectRatio="xMidYMid slice" clipPath={`url(#${id})`} /> : null}
        <polygon points="12,1 22,6.5 22,17.5 12,23 2,17.5 2,6.5" fill="none" stroke="#2F8CFF" strokeWidth=".8" />
      </svg>
      {!photo && (
        <span style={{ position: "relative", margin: "auto", color: "var(--text-muted)", display: "flex" }}>
          <User size={Math.round(size * 0.42)} strokeWidth={1.6} aria-hidden />
        </span>
      )}
    </span>
  );
}
