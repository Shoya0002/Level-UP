"use client";

import { PlayerStatus } from "@/components/home/PlayerStatus";
import { DailyQuests } from "@/components/home/DailyQuests";
import { DailyReportView } from "@/components/report/DailyReportView";
import { riskState } from "@/lib/game/day";
import { useNow } from "@/lib/useNow";
import { useGame } from "@/store/game";

export default function Home() {
  const game = useGame((s) => s.game);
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
      {game.pendingReports[0] && <DailyReportView key={game.pendingReports[0].endedAt} report={game.pendingReports[0]} />}
    </>
  );
}
