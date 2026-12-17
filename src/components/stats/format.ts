const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const p2 = (n: number) => String(n).padStart(2, "0");

export const fmtDay = (ms: number): string => { const d = new Date(ms); return `${d.getDate()} ${MON[d.getMonth()]}`; };
export const fmtTime = (ms: number): string => {
  const d = new Date(ms);
  const h = d.getHours();
  return `${p2(h % 12 === 0 ? 12 : h % 12)}:${p2(d.getMinutes())} ${h < 12 ? "AM" : "PM"}`;
};
/** "1 Dec 2026 · 09:14 PM" */
export const fmtWhen = (ms: number): string => `${fmtDay(ms)} ${new Date(ms).getFullYear()} · ${fmtTime(ms)}`;
/** "Today 06:40 AM", "Yesterday 07:05 AM", "5 days ago 05:20 PM" */
export function fmtAgo(ms: number, now: number): string {
  const a = new Date(ms); a.setHours(0, 0, 0, 0);
  const b = new Date(now); b.setHours(0, 0, 0, 0);
  const days = Math.round((b.getTime() - a.getTime()) / 86_400_000);
  const label = days <= 0 ? "Today" : days === 1 ? "Yesterday" : `${days} days ago`;
  return `${label} ${fmtTime(ms)}`;
}
export const fmtDayLabel = (d: Date): string => `${MON[d.getMonth()]} ${d.getDate()}`;
export const signed = (n: number): string => (n > 0 ? "+" : n < 0 ? "−" : "") + Math.abs(n).toLocaleString("en-US") + " XP";
