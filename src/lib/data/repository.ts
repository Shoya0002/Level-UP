import type { GameState, ScenarioId } from "@/lib/game/types";

/** The data layer the app talks to. v0.1 ships an in-memory mock; a real backend implements the same interface later. */
export interface GameRepository {
  /** Load the full game state (a scenario, in the mock). */
  load(scenario?: ScenarioId): Promise<GameState>;
}
