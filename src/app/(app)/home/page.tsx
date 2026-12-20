"use client";

import { PlayerStatus } from "@/components/home/PlayerStatus";
import { DailyQuests } from "@/components/home/DailyQuests";
import { SystemGuide } from "@/components/guide/SystemGuide";
import { DailyReportView } from "@/components/report/DailyReportView";
import { riskState } from "@/lib/game/day";
import { useNow } from "@/lib/useNow";
import { useGame } from "@/store/game";

export default function Home() {
  const game = useGame((s) => s.game);
  const overlaysIdle = useGame((s) => s.queue.length === 0);
  const markGuideSeen = useGame((s) => s.markGuideSeen);
  const clock = useNow();
  // before the first client tick (server render) fall back to the day's own start so rendering stays pure
  const now = clock || game.dayEndsAt - 24 * 3600 * 1000;
  const risk = riskState(game, now);
  return (
    <>
      <div className="hm">
        <PlayerStatus game={game} risk={risk} />
        <DailyQuests game={game} risk={risk} now={now} />
      </div>
      {game.onboarded && !game.guideSeen && overlaysIdle && game.pendingReports.length === 0 && <SystemGuide onClose={() => void markGuideSeen()} />}
      {game.pendingReports[0] && <DailyReportView key={game.pendingReports[0].endedAt} report={game.pendingReports[0]} />}
    </>
  );
}
