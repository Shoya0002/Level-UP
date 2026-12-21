import { endDay } from "@/lib/game/day";
import { mainFromDomains, overallProgress } from "@/lib/game/levels";
import { completeDaily } from "@/lib/game/quests";
import { dateKey } from "@/lib/game/history";
import { DAILY_XP, specialXpFor, xpToNextLevel } from "@/lib/game/rules";
import type { DailyQuest, DayRecord, Domain, GameState, Potion, RankChange, ScenarioId, SpecialQuest, XpEntry } from "@/lib/game/types";

const HOUR = 60 * 60 * 1000;
const MIN = 60 * 1000;
const DAY = 24 * HOUR;

// Chosen so the default player is level 14 (Warrior) with 114 / 226 XP (the overall bar is about half full).
const domains = (): Domain[] => [
  { id: "d-fit", name: "Fitness", weight: 8, level: 15, xp: 70 },
  { id: "d-stu", name: "Studies", weight: 9, level: 17, xp: 20 },
  { id: "d-car", name: "Career", weight: 7, level: 18, xp: 130 },
  { id: "d-fin", name: "Finance", weight: 5, level: 9, xp: 40 },
  { id: "d-mnd", name: "Mindfulness", weight: 4, level: 12, xp: 60 },
  { id: "d-cre", name: "Creativity", weight: 3, level: 7, xp: 20 },
];

const dailies = (): DailyQuest[] => [
  { id: "q1", name: "Morning workout", domainId: "d-fit", rank: "C", done: false },
  { id: "q2", name: "Read 20 pages", domainId: "d-stu", rank: "D", done: false },
  { id: "q3", name: "Budget review", domainId: "d-fin", rank: "D", done: false },
  { id: "q4", name: "Inbox zero", domainId: "d-car", rank: "E", done: true },
];

const potions = (): Potion[] => [
  { id: "p1", rank: "S", category: "Special", name: "Day of nothing", effect: "A full day wiped clean of every task.", rule: "Use on a day with no deadlines.", price: 5000 },
  { id: "p2", rank: "A", category: "Leisure", name: "Weekend away", effect: "Two days off everything.", rule: "Plan it ahead.", price: 1500 },
  { id: "p3", rank: "B", category: "Leisure", name: "Gaming night", effect: "Three hours of games, no guilt.", rule: "Use anytime.", price: 800 },
  { id: "p4", rank: "B", category: "Food", name: "Dinner out", effect: "A proper dinner at a restaurant.", rule: "Once per week.", price: 600 },
  { id: "p5", rank: "C", category: "Food", name: "Cheat meal", effect: "One meal off the plan.", rule: "Use anytime.", price: 300 },
  { id: "p6", rank: "C", category: "Shopping", name: "Shopping trip", effect: "One hour of browsing, one purchase.", rule: "Weekends only.", price: 340 },
  { id: "p7", rank: "D", category: "Rest", name: "Coffee break", effect: "One guilt-free 20-minute break.", rule: "Use anytime.", price: 120 },
  { id: "p8", rank: "D", category: "Leisure", name: "Movie night", effect: "One film, no phone.", rule: "Evenings only.", price: 150 },
  { id: "p9", rank: "E", category: "Rest", name: "Nap", effect: "A 30-minute nap.", rule: "Use anytime.", price: 60 },
  { id: "p10", rank: "E", category: "Social", name: "Call a friend", effect: "A long chat with someone you like.", rule: "Use anytime.", price: 40 },
];


/** About 90 days of believable sample history, so Stats is not empty. Deterministic: the same every load. */
function buildHistory(now: number, d: Domain[]): { days: DayRecord[]; xpLog: XpEntry[]; rankHistory: RankChange[]; past: SpecialQuest[] } {
  const startOfToday = new Date(now);
  startOfToday.setHours(0, 0, 0, 0);
  const midnight = startOfToday.getTime();
  const quests = dailies();
  const hours = [7.7, 20.9, 12.5, 6.2]; // when each quest is usually done
  const levelOf = (id: string, at: number) => Math.max(1, (d.find((x) => x.id === id)?.level ?? 1) - Math.round((now - at) / DAY * 0.12));
  const days: DayRecord[] = [];
  const xpLog: XpEntry[] = [];
  for (let k = 89; k >= 1; k--) {
    if (k >= 82) continue; // the first week has no data, like a player who just started
    const r = (k * 7 + 3) % 11;
    const failIdx = r < 6 ? -1 : r < 9 ? k % 4 : -2; // -1 all done, -2 all failed
    const dayStart = midnight - k * DAY;
    const rec: DayRecord = { date: dateKey(dayStart + 12 * HOUR), quests: [] };
    quests.forEach((q, i) => {
      const done = failIdx === -1 || (failIdx >= 0 && failIdx !== i);
      const xp = DAILY_XP[q.rank] ?? 0;
      rec.quests.push({ name: q.name, rank: q.rank, domainId: q.domainId, done, xp });
      const at = done ? dayStart + hours[i] * HOUR : dayStart + DAY - MIN;
      xpLog.push({ at, domainId: q.domainId, source: done ? "daily" : "penalty", name: q.name, amount: done ? xp : -xp, levelAfter: levelOf(q.domainId, at) });
    });
    days.push(rec);
  }
  // today: the one quest already done
  xpLog.push({ at: midnight + 6.2 * HOUR, domainId: "d-car", source: "daily", name: "Inbox zero", amount: DAILY_XP.E ?? 0, levelAfter: levelOf("d-car", now) });
  const past: SpecialQuest[] = [
    { id: "h1", name: "Ship the portfolio site", domainId: "d-car", rank: "B", status: "completed", durationDays: 14, deadlineAt: now - 24 * DAY, acceptedAt: now - 38 * DAY, endedAt: now - 24 * DAY, reward: 168 },
    { id: "h2", name: "Finish the online course", domainId: "d-stu", rank: "C", status: "failed", durationDays: 14, deadlineAt: now - 42 * DAY, acceptedAt: now - 56 * DAY, endedAt: now - 42 * DAY },
    { id: "h3", name: "Run a 10K", domainId: "d-fit", rank: "C", status: "completed", durationDays: 14, deadlineAt: now - 56 * DAY, acceptedAt: now - 70 * DAY, endedAt: now - 56 * DAY, reward: 96 },
    { id: "h4", name: "Save 1,000 Drachmae", domainId: "d-fin", rank: "D", status: "completed", durationDays: 30, deadlineAt: now - 58 * DAY, acceptedAt: now - 88 * DAY, endedAt: now - 58 * DAY, reward: 58 },
    { id: "h5", name: "Write a short story", domainId: "d-cre", rank: "D", status: "abandoned", durationDays: 30, deadlineAt: now - 20 * DAY, acceptedAt: now - 60 * DAY, endedAt: now - 47 * DAY },
  ];
  for (const q of past) {
    const xp = specialXpFor(q.rank, q.durationDays);
    const ok = q.status === "completed";
    xpLog.push({ at: q.endedAt ?? now, domainId: q.domainId, source: ok ? "special" : "penalty", name: q.name, amount: ok ? xp : -xp, levelAfter: levelOf(q.domainId, q.endedAt ?? now) });
  }
  xpLog.sort((a, b) => a.at - b.at);
  const rankHistory: RankChange[] = [
    { kind: "up", from: "E", to: "D", at: now - 76 * DAY + 7 * HOUR },
    { kind: "down", from: "D", to: "E", at: now - 58 * DAY + 0.03 * HOUR },
    { kind: "up", from: "E", to: "D", at: now - 50 * DAY + 21 * HOUR },
  ];
  return { days, xpLog, rankHistory, past };
}

const base = (now: number): GameState => {
  const d = domains();
  const h = buildHistory(now, d);
  return {
    onboarded: true,
    player: { nickname: "Shoya", realName: "Alex Morgan", dateOfBirth: "1998-08-14", gender: "Male", weightKg: 72, heightCm: 178, avatarId: "1" },
    settings: { questReminders: false, warnings: false, dayEnd: "00:00" },
    drachmae: 1240,
    domains: d,
    main: mainFromDomains(d),
    dailyQuests: dailies(),
    specialQuests: [
      { id: "s1", name: "Launch the side project", domainId: "d-car", rank: "C", status: "active", durationDays: 14, deadlineAt: now + 100 * MIN },
      { id: "s2", name: "Run a half marathon", domainId: "d-fit", rank: "D", status: "active", durationDays: 30, deadlineAt: now + (12 * 24 + 4) * 60 * MIN },
      { id: "s3", name: "Save 2,000 Drachmae", domainId: "d-fin", rank: "E", status: "inactive", durationDays: 30, deadlineAt: 0 },
      ...h.past,
    ],
    potions: potions(),
    retired: [],
    inventory: { p3: 1, p5: 1, p7: 2, p9: 3 },
    days: h.days,
    xpLog: h.xpLog,
    rankHistory: h.rankHistory,
    now,
    dayEndsAt: now + 6 * HOUR + 12 * MIN,
    dayStart: overallProgress(d),
    pendingReports: [],
    pendingDomainChanges: [],
    titles: [],
    equippedTitle: null,
    guideSeen: true,
  };
};

/** Build a scenario. `now` is injectable so tests are deterministic. */
export function buildScenario(id: ScenarioId, now: number = Date.now()): GameState {
  const s = base(now);
  switch (id) {
    case "default":
      return {
        ...s,
        titles: [
          { key: "awakened", name: "Awakened", line: "Finish every daily quest on your first day.", earnedAt: now - 74 * DAY },
          { key: "unbroken", name: "Unbroken", line: "Finish every daily quest 7 days in a row.", earnedAt: now - 60 * DAY },
          { key: "rank:D", name: "Sworn Warrior", line: "Reach D-rank overall.", earnedAt: now - 76 * DAY },
        ],
      };
    case "newPlayer":
      return {
        ...s,
        onboarded: false,
        guideSeen: false,
        player: { ...s.player, nickname: "", avatarId: "" },
        drachmae: 0,
        domains: [],
        main: { level: 1, xp: 0 },
        dailyQuests: [],
        specialQuests: [],
        potions: [],
        retired: [],
        inventory: {},
        days: [],
        xpLog: [],
        rankHistory: [],
        dayStart: { level: 1, xp: 0, need: xpToNextLevel(1) },
      };
    case "fresh": {
      // A player who just finished onboarding: level 1 everywhere, nothing in the history yet.
      const d = s.domains.map((x) => ({ ...x, level: 1, xp: 0 }));
      return { ...s, domains: d, main: mainFromDomains(d), dayStart: overallProgress(d), drachmae: 0, specialQuests: [], days: [], xpLog: [], rankHistory: [], dailyQuests: s.dailyQuests.map((q) => ({ ...q, done: false })) };
    }
    case "poor":
      return { ...s, drachmae: 90 };
    case "emptyMarket":
      return { ...s, potions: [], retired: [], inventory: {} };
    case "emptyQuests":
      return { ...s, dailyQuests: [], specialQuests: [] };
    case "overdue":
      return { ...s, specialQuests: [...s.specialQuests, { id: "s4", name: "Finish the course", domainId: "d-stu", rank: "D", status: "overdue", durationDays: 14, deadlineAt: now - 130 * MIN }] };
    case "amber":
      // 200 of 226 XP: failing today's pending dailies (137 main XP after weighting) costs XP but not the level.
      return { ...s, main: { level: 14, xp: 200 }, dayEndsAt: now + 64 * MIN };
    case "red": {
      // Every domain is exactly level 14 with 0 XP: failing anything today (110 XP at stake) drops the overall level to 13.
      const d = s.domains.map((x) => ({ ...x, level: 14, xp: 0 }));
      return { ...s, domains: d, main: mainFromDomains(d), dayStart: overallProgress(d), dayEndsAt: now + 64 * MIN };
    }
    case "cleared":
      return { ...s, dailyQuests: s.dailyQuests.map((q) => ({ ...q, done: true })) };
    case "level100": {
      const d = s.domains.map((x) => ({ ...x, level: 100, xp: 0 }));
      return { ...s, domains: d, main: mainFromDomains(d), dayStart: overallProgress(d), dailyQuests: s.dailyQuests.map((q, i) => ({ ...q, done: i % 3 === 0 })) };
    }
    case "dayEnded": {
      // Yesterday: three of four quests done, one missed. The report is waiting.
      let played: GameState = { ...s, dailyQuests: s.dailyQuests.map((q) => ({ ...q, done: false })), dayEndsAt: now - MIN };
      for (const id of ["q1", "q2", "q4"]) played = completeDaily(played, id).state;
      return endDay(played).state;
    }
  }
}

export const SCENARIOS: { id: ScenarioId; label: string }[] = [
  { id: "default", label: "Default" },
  { id: "newPlayer", label: "New player" },
  { id: "amber", label: "XP at risk (amber)" },
  { id: "red", label: "Level-down risk (red)" },
  { id: "cleared", label: "All cleared" },
  { id: "level100", label: "Level 100" },
  { id: "dayEnded", label: "Day ended (report)" },
  { id: "emptyQuests", label: "No quests" },
  { id: "overdue", label: "Special overdue" },
  { id: "poor", label: "Low balance" },
  { id: "emptyMarket", label: "No potions" },
  { id: "fresh", label: "No history" },
];
