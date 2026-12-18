import { apiRepository } from "./api";
import { mockRepository } from "./mockRepository";
import type { GameRepository } from "./repository";

/**
 * Where the game data comes from. The Level Up server when NEXT_PUBLIC_API_URL is set (and NEXT_PUBLIC_DATA is not
 * "mock"); otherwise the in-memory mock (development without a server, and the browser tests).
 */
export const USE_API = !!process.env.NEXT_PUBLIC_API_URL && process.env.NEXT_PUBLIC_DATA !== "mock";
export const repository: GameRepository = USE_API ? apiRepository : mockRepository;
