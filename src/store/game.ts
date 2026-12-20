"use client";

import { create } from "zustand";
import { repository, USE_API } from "@/lib/data";
import type { Action, Draft, Result } from "@/lib/data/repository";
import type { GameEvent } from "@/lib/game/events";
import type { IdentityInput } from "@/lib/game/profile";
import type { PotionInput } from "@/lib/game/potions";
import type { RankId } from "@/lib/game/rules";
import type { GameState, Player, ScenarioId } from "@/lib/game/types";
import { buildScenario } from "@/mocks/scenarios";
import { setMuted as setAudioMuted } from "@/lib/fx/audio";

/** What the player types during onboarding. Kept in memory until "Enter the system". */
export type OnboardingDraft = Draft;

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

type SpecialInput = { name: string; domainId: string; rank: RankId; days: number };
export type AuthState = "unknown" | "signedOut" | "signedIn";
export type BootResult = "ready" | "signedOut" | "offline";

interface GameStore {
  scenario: ScenarioId;
  game: GameState;
  muted: boolean;
  /** true once the boot sequence has played in this page load (boot plays on every full page load) */
  booted: boolean;
  draft: OnboardingDraft;
  /** Events waiting to be played as full-screen overlays, oldest first. */
  queue: GameEvent[];
  /** Signed-in state (the mock is always signed in). */
  auth: AuthState;
  /** The game state has been loaded (the mock is loaded from the start). */
  loaded: boolean;
  /** The server can not be reached; the app keeps retrying. */
  offline: boolean;
  /** A short system message for an action that failed (shown as a banner). */
  notice: string | null;
  /** Server time minus this device's clock, in ms, from the last answer. */
  skew: number;
  setScenario: (id: ScenarioId) => Promise<void>;
  setMuted: (m: boolean) => void;
  setBooted: () => void;
  patch: (fn: (g: GameState) => GameState) => void;
  patchDraft: (p: Partial<OnboardingDraft>) => void;
  dismissNotice: () => void;

  /** Check the sign-in and load the player's state (API), or do nothing (mock). */
  bootstrap: () => Promise<BootResult>;
  /** Ask the server for the state again. It ends any days that passed and expires overdue quests. */
  refresh: () => Promise<void>;
  /** The sign-in ended (signed out, or the session could not be renewed): forget everything on screen. */
  signedOut: () => void;

  /** Turn the draft into a real player. Called by "Enter the system". Returns an error message, or null. */
  finishOnboarding: () => Promise<string | null>;
  /** The player finished the press-and-hold on a daily quest. */
  complete: (questId: string) => Promise<void>;
  /** The day is over (the clock passed the day-end time). */
  runEndDay: () => Promise<void>;
  ackReport: () => Promise<void>;
  /** The player closed the first-visit guide (finished or skipped). */
  markGuideSeen: () => Promise<void>;
  /** Quests tab. Each returns an error message, or null when it worked. */
  addDaily: (input: { name: string; domainId: string; rank: RankId }) => Promise<string | null>;
  addSpecial: (input: SpecialInput) => Promise<string | null>;
  editQuest: (id: string, input: SpecialInput) => Promise<string | null>;
  acceptQuest: (id: string) => Promise<void>;
  abandonQuest: (id: string) => Promise<void>;
  completeQuest: (id: string) => Promise<void>;
  /** Market tab. Create / edit return an error message, or null when it worked. */
  addPotion: (input: PotionInput) => Promise<string | null>;
  changePotion: (id: string, input: PotionInput) => Promise<string | null>;
  removePotion: (id: string) => Promise<void>;
  buy: (id: string) => Promise<void>;
  drink: (id: string) => Promise<void>;
  /** Profile tab. These return an error message, or null when it worked. */
  saveProfile: (input: IdentityInput, avatar?: Pick<Player, "avatarId" | "avatarUrl">) => Promise<string | null>;
  addDomain: (name: string) => Promise<string | null>;
  setWeight: (id: string, weight: number) => Promise<void>;
  /** Deleting a domain is scheduled for the next day end. */
  removeDomain: (id: string) => Promise<string | null>;
  /** Cancel a scheduled weight change or deletion. */
  cancelDomainChange: (id: string) => Promise<void>;
  chooseDayEnd: (hhmm: string) => Promise<string | null>;
  setSettings: (patch: Partial<Pick<GameState["settings"], "questReminders" | "warnings">>) => Promise<void>;
  equipTitle: (key: string | null) => Promise<void>;
  /** The backup file (text + name). In the API this also records the backup time. */
  backup: () => Promise<{ json: string; filename: string } | { error: string }>;
  deleteAccount: () => Promise<string | null>;
  /** After a successful delete: leave (API: drop the local session; mock: back to a new player). */
  leaveAfterDelete: () => Promise<void>;
  /** Special quests whose deadline passed become overdue (penalty applied). Mock only: the server does this itself. */
  expireQuests: () => Promise<void>;
  /** The overlay on screen was dismissed. */
  shiftEvent: () => void;
}

// ---- one request at a time ------------------------------------------------------------------------------------
// Every action waits for the one before it, so each is applied to the newest state and two quick taps can not race.
let chain: Promise<unknown> = Promise.resolve();
function enqueue<T>(fn: () => Promise<T>): Promise<T> {
  const p = chain.then(fn, fn);
  chain = p.catch(() => undefined);
  return p;
}
/** Actions of this kind already waiting or running (a double tap is dropped). */
const inFlight = new Set<string>();

const blankState = (): GameState => buildScenario("newPlayer");

export const useGame = create<GameStore>((set, get) => {
  let retry: number | undefined;
  /** The first load, shared by everyone who asks (the boot screen starts it early). Only a success is kept. */
  let booting: Promise<BootResult> | null = null;

  /** Keep asking until the server answers again. */
  const startRetry = () => {
    if (retry !== undefined || typeof window === "undefined") return;
    retry = window.setInterval(() => { void get().refresh(); }, 5000);
  };
  const stopRetry = () => {
    if (retry !== undefined) window.clearInterval(retry);
    retry = undefined;
  };

  /** Put a server answer on screen. Returns an error message, or null when it worked. */
  function apply(r: Result): string | null {
    if (r.signedOut) { get().signedOut(); return r.error ?? null; }
    if (r.offline) { set({ offline: true }); startRetry(); return r.error ?? null; }
    if (r.error) {
      // Another device changed things: pull the real state in the background.
      if (r.stale) void get().refresh();
      return r.error;
    }
    stopRetry();
    set((s) => ({
      game: r.state,
      // keep the same array when nothing new is queued, so nothing re-renders for a no-op answer
      queue: r.events.length ? [...s.queue, ...r.events] : s.queue,
      offline: false,
      loaded: true,
      skew: USE_API ? r.state.now - Date.now() : 0,
    }));
    return null;
  }

  const perform = (action: Action): Promise<string | null> =>
    enqueue(async () => apply(await repository.act(action, get().game)));

  /** An action with no form to show an error in: a failure becomes a banner. A repeat tap is ignored. */
  const fire = async (action: Action): Promise<void> => {
    const key = "id" in action ? `${action.type}:${action.id}` : action.type;
    if (inFlight.has(key)) return;
    inFlight.add(key);
    try {
      const err = await perform(action);
      if (err && !get().offline) set({ notice: err });
    } finally {
      inFlight.delete(key);
    }
  };

  return {
    scenario: "default",
    game: USE_API ? blankState() : buildScenario("default"),
    muted: false, // sound starts on; it plays after the first click (browser rule)
    booted: false,
    draft: newDraft(),
    queue: [],
    auth: USE_API ? "unknown" : "signedIn",
    loaded: !USE_API,
    offline: false,
    notice: null,
    skew: 0,

    async setScenario(id) {
      if (USE_API) return;
      const r = await repository.load(id);
      set({ scenario: id, game: r.state, draft: newDraft(), queue: [] });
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
    dismissNotice: () => set({ notice: null }),

    bootstrap() {
      if (!USE_API) return Promise.resolve("ready");
      if (!booting) {
        booting = (async (): Promise<BootResult> => {
          const { supabase } = await import("@/lib/supabase");
          const { data } = await supabase().auth.getSession();
          if (!data.session) { set({ auth: "signedOut" }); return "signedOut"; }
          set({ auth: "signedIn" });
          const r = await enqueue(() => repository.load());
          if (r.signedOut) { get().signedOut(); return "signedOut"; }
          if (r.offline || r.error) {
            set({ offline: true });
            startRetry();
            return "offline";
          }
          apply(r);
          return "ready";
        })().then((r) => {
          if (r !== "ready") booting = null;
          return r;
        });
      }
      return booting;
    },
    async refresh() {
      if (!USE_API) return;
      // A failed refresh while offline stays quiet: the retry timer is already running.
      await enqueue(async () => { apply(await repository.load()); });
    },
    signedOut() {
      stopRetry();
      booting = null;
      set({ auth: "signedOut", game: blankState(), draft: newDraft(), queue: [], loaded: false, offline: false, notice: null });
    },

    async finishOnboarding() {
      const err = await enqueue(async () => {
        const r = await repository.onboard(get().draft, get().game);
        return apply(r);
      });
      return err;
    },
    complete: (id) => fire({ type: "completeDaily", id }),
    async runEndDay() {
      if (USE_API) return get().refresh();
      await perform({ type: "endDay" });
    },
    async ackReport() {
      const first = get().game.pendingReports[0];
      if (!first) return;
      // Closing a report is not worth waiting for: it goes away at once, and the server hears about it.
      set((s) => ({ game: { ...s.game, pendingReports: s.game.pendingReports.slice(1) } }));
      if (USE_API) await fire({ type: "ackReport", endedAt: first.endedAt });
    },
    async markGuideSeen() {
      if (get().game.guideSeen) return;
      // The guide closes at once; the server hears about it afterwards.
      set((s) => ({ game: { ...s.game, guideSeen: true } }));
      await fire({ type: "markGuideSeen" });
    },
    addDaily: (input) => perform({ type: "addDaily", input }),
    addSpecial: (input) => perform({ type: "addSpecial", input }),
    editQuest: (id, input) => perform({ type: "editSpecial", id, input }),
    acceptQuest: (id) => fire({ type: "acceptSpecial", id }),
    abandonQuest: (id) => fire({ type: "abandonSpecial", id }),
    completeQuest: (id) => fire({ type: "completeSpecial", id }),
    async expireQuests() {
      if (USE_API) return;
      await perform({ type: "expireSpecials" });
    },
    addPotion: (input) => perform({ type: "addPotion", input }),
    changePotion: (id, input) => perform({ type: "editPotion", id, input }),
    removePotion: (id) => fire({ type: "deletePotion", id }),
    buy: (id) => fire({ type: "buyPotion", id }),
    drink: (id) => fire({ type: "usePotion", id }),
    saveProfile: (input, avatar) => perform({ type: "saveProfile", input, avatar }),
    addDomain: (name) => perform({ type: "addDomain", name }),
    setWeight: (id, weight) => fire({ type: "setWeight", id, weight }),
    removeDomain: (id) => perform({ type: "removeDomain", id }),
    cancelDomainChange: (id) => fire({ type: "cancelDomainChange", id }),
    chooseDayEnd: (hhmm) => perform({ type: "setDayEnd", hhmm }),
    setSettings: (patch) => fire({ type: "setSettings", patch }),
    equipTitle: (key) => fire({ type: "equipTitle", key }),
    async backup() {
      const r = await enqueue(() => repository.backup(get().game));
      if ("error" in r) {
        if (r.offline) { set({ offline: true }); startRetry(); }
        return { error: r.error };
      }
      // The file is made; record the backup time (the server did it already) and show it.
      await perform({ type: "markBackup" });
      return r;
    },
    async deleteAccount() {
      return enqueue(() => repository.deleteAccount());
    },
    async leaveAfterDelete() {
      if (USE_API) {
        const { supabase } = await import("@/lib/supabase");
        await supabase().auth.signOut({ scope: "local" });
        get().signedOut();
      } else {
        await get().setScenario("newPlayer");
      }
    },
    shiftEvent: () => set((s) => ({ queue: s.queue.slice(1) })),
  };
});

// Dev only: lets the browser tests (and you, in the console) push events such as a rank change into the overlay queue.
if (process.env.NODE_ENV !== "production" && typeof window !== "undefined") {
  (window as unknown as { __lu?: typeof useGame }).__lu = useGame;
}
