import type { RankId } from "./rules";

/** Things that happened because of an action. The overlay host plays them in order. */
export type GameEvent =
  | {
      type: "questComplete";
      questName: string;
      domainName: string;
      rank: RankId;
      xp: number;
      drachmae: number;
      xpFrom: number;
      xpTo: number;
      xpMax: number;
      toNext: number;
      nextLevel: number;
    }
  | { type: "chest"; questName: string; rank: RankId; drachmae: number; xp: number; lo: number; hi: number }
  | { type: "purchase"; name: string; rank: RankId; category: string; rule: string; cost: number; balFrom: number; balTo: number }
  | { type: "potionUse"; name: string; rank: RankId; category: string; rule: string; qFrom: number; qTo: number }
  | { type: "levelUp"; from: number; to: number; nextAt: number }
  | { type: "levelDown"; from: number; to: number; lost: number }
  | { type: "rankUp"; from: RankId; to: RankId }
  | { type: "rankDown"; from: RankId; to: RankId }
  | { type: "titleAcquired"; key: string; name: string; line: string };
