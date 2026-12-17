import { buildScenario } from "@/mocks/scenarios";
import type { GameRepository } from "./repository";

export const mockRepository: GameRepository = {
  async load(scenario = "default") {
    return buildScenario(scenario);
  },
};
