"use client";

import { create } from "zustand";
import { mockRepository } from "@/lib/data/mockRepository";
import { endDay } from "@/lib/game/day";
import type { GameEvent } from "@/lib/game/events";
import { completeDaily } from "@/lib/game/quests";
import { abandonSpecial, acceptSpecial, completeSpecial, createDaily, createSpecial, editSpecial, expireSpecials } from "@/lib/game/special";
import type { RankId } from "@/lib/game/rules";
import { addDomain, deleteDomain, setDayEnd, setDomainWeight, updatePlayer, type IdentityInput } from "@/lib/game/profile";
import { buyPotion, createPotion, deletePotion, editPotion, consumePotion, type PotionInput } from "@/lib/game/potions";
import type { Domain, GameState, Player, ScenarioId } from "@/lib/game/types";
import { buildScenario } from "@/mocks/scenarios";
import { setMuted as setAudioMuted } from "@/lib/fx/audio";

/** What the player types during onboarding. Kept in memory until "Enter the system". */
export interface OnboardingDraft {
  realName: string;
  dateOfBirth: string;
  gender: string;
  weight: string;
  height: string;
  domains: { id: string; name: string; weight: number }[];
  /** "1".."7" for a preset avatar, "up" for an uploaded photo */
  avatarId: string;
  /** cropped upload as a data URL (kept in memory only) */
  uploadUrl: string;
  nickname: string;
}

export const newDraft = (): OnboardingDraft => ({
  realName: "",
  dateOfBirth: "",
  gender: "",
  weight: "",
  height: "",
  // Career, Health and Studies are the preset domains (requirements.md). Weight 5 is a starting point.
  domains: [
    { id: "pre-career", name: "Career", weight: 5 },
    { id: "pre-health", name: "Health", weight: 5 },
    { id: "pre-studies", name: "Studies", weight: 5 },
  ],
  avatarId: "",
  uploadUrl: "",
  nickname: "",
});

interface GameStore {
  scenario: ScenarioId;
  game: GameState;
  muted: boolean;
  /** true once the boot sequence has played in this page load (boot plays on every full page load) */
  booted: boolean;
  draft: OnboardingDraft;
  /** Events waiting to be played as full-screen overlays, oldest first. */
  queue: GameEvent[];
  setScenario: (id: ScenarioId) => Promise<void>;
  setMuted: (m: boolean) => void;
  setBooted: () => void;
  patch: (fn: (g: GameState) => GameState) => void;
  patchDraft: (p: Partial<OnboardingDraft>) => void;
  /** Turn the draft into a real player. Called by "Enter the system". */
  finishOnboarding: () => void;
  /** The player finished the press-and-hold on a daily quest. */
  complete: (questId: string) => void;
  /** The day is over (the clock passed the day-end time). */
  runEndDay: () => void;
  ackReport: () => void;
  /** Quests tab. Each returns an error message, or null when it worked. */
  addDaily: (input: { name: string; domainId: string; rank: RankId }) => string | null;
  addSpecial: (input: { name: string; domainId: string; rank: RankId; days: number }) => string | null;
  editQuest: (id: string, input: { name: string; domainId: string; rank: RankId; days: number }) => string | null;
  acceptQuest: (id: string) => void;
  abandonQuest: (id: string) => void;
  completeQuest: (id: string) => void;
  /** Market tab. Create / edit return an error message, or null when it worked. */
  addPotion: (input: PotionInput) => string | null;
  changePotion: (id: string, input: PotionInput) => string | null;
  removePotion: (id: string) => void;
  buy: (id: string) => void;
  drink: (id: string) => void;
  /** Profile tab. These return an error message, or null when it worked. */
  saveProfile: (input: IdentityInput, avatar?: Pick<Player, "avatarId" | "avatarUrl">) => string | null;
  addDomain: (name: string) => string | null;
  setWeight: (id: string, weight: number) => void;
  removeDomain: (id: string) => string | null;
  chooseDayEnd: (hhmm: string) => string | null;
  markBackup: () => void;
  setSettings: (patch: Partial<GameState["settings"]>) => void;
  /** Special quests whose deadline passed become overdue (penalty applied). */
  expireQuests: () => void;
  /** The overlay on screen was dismissed. */
  shiftEvent: () => void;
}

export const useGame = create<GameStore>((set, get) => ({
  scenario: "default",
  game: buildScenario("default"),
  muted: false, // sound starts on; it plays after the first click (browser rule)
  booted: false,
  draft: newDraft(),
  queue: [],
  async setScenario(id) {
    const game = await mockRepository.load(id);
    set({ scenario: id, game, draft: newDraft(), queue: [] });
  },
  setMuted(m) {
    setAudioMuted(m);
    set({ muted: m });
  },
  setBooted: () => set({ booted: true }),
  patch(fn) {
    set((s) => ({ game: fn(s.game) }));
  },
  patchDraft(p) {
    set((s) => ({ draft: { ...s.draft, ...p } }));
  },
  finishOnboarding() {
    const { draft } = get();
    const domains: Domain[] = draft.domains.map((d) => ({ id: d.id, name: d.name, weight: d.weight, level: 1, xp: 0 }));
    set((s) => ({
      game: {
        ...s.game,
        onboarded: true,
        player: {
          ...s.game.player,
          nickname: draft.nickname.trim(),
          realName: draft.realName.trim(),
          dateOfBirth: draft.dateOfBirth,
          gender: draft.gender,
          weightKg: parseFloat(draft.weight),
          heightCm: parseFloat(draft.height),
          avatarId: draft.avatarId,
          avatarUrl: draft.avatarId === "up" ? draft.uploadUrl : undefined,
        },
        domains,
        dailyQuests: [],
        specialQuests: [],
        potions: [],
        retired: [],
        inventory: {},
        drachmae: 0,
        days: [],
        xpLog: [],
        rankHistory: [],
      },
    }));
  },
  complete(questId) {
    const r = completeDaily(get().game, questId);
    if (r.events.length === 0) return;
    set((s) => ({ game: r.state, queue: [...s.queue, ...r.events] }));
  },
  runEndDay() {
    const r = endDay(get().game);
    set((s) => ({ game: r.state, queue: [...s.queue, ...r.events] }));
  },
  addDaily(input) {
    const r = createDaily(get().game, input);
    if (r.error) return r.error;
    set({ game: r.state });
    return null;
  },
  addSpecial(input) {
    const r = createSpecial(get().game, input);
    if (r.error) return r.error;
    set({ game: r.state });
    return null;
  },
  editQuest(id, input) {
    const r = editSpecial(get().game, id, input);
    if (r.error) return r.error;
    set({ game: r.state });
    return null;
  },
  acceptQuest: (id) => set((s) => ({ game: acceptSpecial(s.game, id, Date.now()) })),
  abandonQuest(id) {
    const r = abandonSpecial(get().game, id);
    set((s) => ({ game: r.state, queue: [...s.queue, ...r.events] }));
  },
  completeQuest(id) {
    const r = completeSpecial(get().game, id, Date.now());
    if (r.events.length === 0) return;
    set((s) => ({ game: r.state, queue: [...s.queue, ...r.events] }));
  },
  expireQuests() {
    const r = expireSpecials(get().game, Date.now());
    if (r.state === get().game) return;
    set((s) => ({ game: r.state, queue: [...s.queue, ...r.events] }));
  },
  addPotion(input) {
    const r = createPotion(get().game, input);
    if (r.error) return r.error;
    set({ game: r.state });
    return null;
  },
  changePotion(id, input) {
    const r = editPotion(get().game, id, input);
    if (r.error) return r.error;
    set({ game: r.state });
    return null;
  },
  removePotion: (id) => set((s) => ({ game: deletePotion(s.game, id) })),
  buy(id) {
    const r = buyPotion(get().game, id);
    if (r.events.length === 0) return;
    set((s) => ({ game: r.state, queue: [...s.queue, ...r.events] }));
  },
  drink(id) {
    const r = consumePotion(get().game, id);
    if (r.events.length === 0) return;
    set((s) => ({ game: r.state, queue: [...s.queue, ...r.events] }));
  },
  saveProfile(input, avatar) {
    const r = updatePlayer(get().game, input, avatar);
    if (r.error) return r.error;
    set({ game: r.state });
    return null;
  },
  addDomain(name) {
    const r = addDomain(get().game, name);
    if (r.error) return r.error;
    set({ game: r.state });
    return null;
  },
  setWeight: (id, weight) => set((s) => ({ game: setDomainWeight(s.game, id, weight) })),
  removeDomain(id) {
    const r = deleteDomain(get().game, id);
    if (r.error) return r.error;
    set({ game: r.state });
    return null;
  },
  chooseDayEnd(hhmm) {
    const r = setDayEnd(get().game, hhmm, Date.now());
    if (r.error) return r.error;
    set({ game: r.state });
    return null;
  },
  markBackup: () => set((s) => ({ game: { ...s.game, settings: { ...s.game.settings, lastBackupAt: Date.now() } } })),
  setSettings: (patch) => set((s) => ({ game: { ...s.game, settings: { ...s.game.settings, ...patch } } })),
  ackReport: () => set((s) => ({ game: { ...s.game, pendingReport: null } })),
  shiftEvent: () => set((s) => ({ queue: s.queue.slice(1) })),
}));

// Dev only: lets the browser tests (and you, in the console) push events such as a rank change into the overlay queue.
if (process.env.NODE_ENV !== "production" && typeof window !== "undefined") {
  (window as unknown as { __lu?: typeof useGame }).__lu = useGame;
}
