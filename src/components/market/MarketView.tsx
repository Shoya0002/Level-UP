"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { useGame } from "@/store/game";
import { Inventory, InventoryHead } from "./Inventory";
import { MarketHead, Marketplace } from "./Marketplace";

/** Market tab: Marketplace | Inventory, chosen by ?tab= so it survives a refresh. */
export function MarketView() {
  const router = useRouter();
  const tab = useSearchParams().get("tab") === "inventory" ? "inventory" : "market";
  useGame((s) => s.game.potions); // keep the page in step with the store
  const [creating, setCreating] = useState(false);
  const go = (t: "market" | "inventory") => router.replace(t === "market" ? "/market" : "/market?tab=inventory", { scroll: false });

  return (
    <div className="qs">
      <div className="qs-head">
        <div className="lu-sub" role="tablist" aria-label="Market">
          <button type="button" role="tab" id="tab-market" aria-selected={tab === "market"} aria-controls="mk-panel" onClick={() => go("market")}>Marketplace</button>
          <button type="button" role="tab" id="tab-inventory" aria-selected={tab === "inventory"} aria-controls="mk-panel" onClick={() => go("inventory")}>Inventory</button>
        </div>
        {tab === "market" ? <MarketHead onCreate={() => setCreating(true)} /> : <InventoryHead />}
      </div>
      <div id="mk-panel" role="tabpanel" aria-labelledby={`tab-${tab}`}>
        {tab === "market" ? <Marketplace createOpen={creating} onCreate={() => setCreating(true)} onCloseCreate={() => setCreating(false)} /> : <Inventory />}
      </div>
    </div>
  );
}
