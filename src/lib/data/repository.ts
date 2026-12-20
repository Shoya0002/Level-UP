import type { GameEvent } from "@/lib/game/events";
import type { RankId } from "@/lib/game/rules";
import type { IdentityInput } from "@/lib/game/profile";
import type { PotionInput } from "@/lib/game/potions";
import type { GameState, Player, ScenarioId, Settings } from "@/lib/game/types";

/** Every change the player can make. The mock repository runs the rules in the browser; the API repository sends the
 * same action to the server, which decides. */
export type Action =
  | { type: "completeDaily"; id: string }
  | { type: "addDaily"; input: { name: string; domainId: string; rank: RankId } }
  | { type: "addSpecial"; input: SpecialInput }
  | { type: "editSpecial"; id: string; input: SpecialInput }
  | { type: "acceptSpecial" | "abandonSpecial" | "completeSpecial"; id: string }
  | { type: "addPotion"; input: PotionInput }
  | { type: "editPotion"; id: string; input: PotionInput }
  | { type: "deletePotion" | "buyPotion" | "usePotion"; id: string }
  | { type: "saveProfile"; input: IdentityInput; avatar?: Pick<Player, "avatarId" | "avatarUrl"> }
  | { type: "addDomain"; name: string }
  | { type: "setWeight"; id: string; weight: number }
  | { type: "removeDomain" | "cancelDomainChange"; id: string }
  | { type: "setDayEnd"; hhmm: string }
  | { type: "setSettings"; patch: Partial<Pick<Settings, "questReminders" | "warnings">> }
  | { type: "ackReport"; endedAt: number }
  | { type: "equipTitle"; key: string | null }
  | { type: "markGuideSeen" }
  // Mock only: in the API the server ends days and expires quests itself (see GameRepository.load).
  | { type: "endDay" | "expireSpecials" }
  | { type: "markBackup" };

export interface SpecialInput { name: string; domainId: string; rank: RankId; days: number }

export interface Draft {
  realName: string;
  dateOfBirth: string;
  gender: string;
  weight: string;
  height: string;
  domains: { id: string; name: string; weight: number }[];
  avatarId: string;
  uploadUrl: string;
  nickname: string;
}

/** What came back: the new state and the overlays to play, or an error to show. */
export interface Result {
  state: GameState;
  events: GameEvent[];
  error?: string;
  /** the request never reached the server */
  offline?: boolean;
  /** the answer said the action no longer applies or the id is unknown: the state on screen may be stale */
  stale?: boolean;
  /** the sign-in is no longer valid */
  signedOut?: boolean;
}

/** The data layer the app talks to. `mock` keeps everything in memory (dev and tests); `api` is the Level Up server. */
export interface GameRepository {
  readonly kind: "mock" | "api";
  /** Load the full state (a scenario, in the mock). In the API this also ends any days that passed. */
  load(scenario?: ScenarioId): Promise<Result>;
  act(action: Action, current: GameState): Promise<Result>;
  onboard(draft: Draft, current: GameState): Promise<Result>;
  /** The backup file: its text and a file name. */
  backup(current: GameState): Promise<{ json: string; filename: string } | { error: string; offline?: boolean }>;
  /** Delete everything of this player. Resolves with an error message, or null. */
  deleteAccount(): Promise<string | null>;
}
