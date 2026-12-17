import { Suspense } from "react";
import { MarketView } from "@/components/market/MarketView";

export default function Page() {
  return (
    <Suspense fallback={null}>
      <MarketView />
    </Suspense>
  );
}
