import { Suspense } from "react";
import { QuestsView } from "@/components/quests/QuestsView";

export default function Page() {
  return (
    <Suspense fallback={null}>
      <QuestsView />
    </Suspense>
  );
}
