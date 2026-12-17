"""Phase 3b · Round E.2 — Quests: Daily · three variations of the list (table / grouped by domain / list + detail)."""
import json, os
from gen_p3b_app import *

LOGIC = """const BASE = [
  { id: '1', name: 'Morning workout', rank: 'C', cat: 'Health', xp: 40, dr: 20 },
  { id: '2', name: 'Read 20 pages', rank: 'D', cat: 'Studies', xp: 25, dr: 12 },
  { id: '3', name: 'Budget review', rank: 'D', cat: 'Career', xp: 25, dr: 12 },
  { id: '4', name: 'Inbox zero', rank: 'E', cat: 'Career', xp: 10, dr: 5 }
];
const NEWQ = { id: '5', name: 'Meditate 10 minutes', rank: 'E', cat: 'Health', xp: 10, dr: 5, tomorrow: true };
const DOM = { Career: 12, Health: 9, Studies: 7 };
const V = {
  default: { label: 'DEFAULT', done: { '4': 1 } },
  new:     { label: 'NEW QUEST ADDED', done: { '4': 1 }, extra: true },
  cleared: { label: 'ALL DONE', done: { '1': 1, '2': 1, '3': 1, '4': 1 } },
  empty:   { label: 'EMPTY', none: true }
};
class Component extends DCLogic {
  renderVals() {
    %s
    const s = this.state || {};
    const view = s.view || 'default';
    const v = V[view];
    const extra = s.extra || {};
    const hold = s.hold || '';
    const start = (id) => {
      this.setState({ hold: id, shake: '' });
      clearTimeout(this._t);
      this._t = setTimeout(() => {
        const q = BASE.find((x) => x.id === id);
        const e = Object.assign({}, (this.state && this.state.extra) || {}); e[id] = 1;
        this.setState({ extra: e, hold: '', live: q.name + ' complete, plus ' + q.xp + ' XP and ' + q.dr + ' Drachmae' });
      }, 1200);
    };
    const stop = () => {
      clearTimeout(this._t);
      const h = this.state && this.state.hold;
      if (h) { this.setState({ hold: '', shake: h }); clearTimeout(this._u); this._u = setTimeout(() => this.setState({ shake: '' }), 400); }
    };
    const list0 = v.none ? [] : BASE.concat(v.extra ? [NEWQ] : []);
    const done = Object.assign({}, v.done || {}, extra);
    const pend = list0.filter((q) => !done[q.id] && !q.tomorrow);
    const nextId = pend.length ? pend[0].id : '';
    const selId = s.sel || nextId || (list0[0] ? list0[0].id : '');
    const mk = (q) => ({
      id: q.id, name: q.name, rank: q.rank, cat: q.cat.toUpperCase(),
      xpLabel: '+' + q.xp + ' XP', lossLabel: q.tomorrow ? 'NOT AT STAKE YET' : '−' + q.xp + ' XP IF FAILED', drLabel: '+' + q.dr, dr: q.dr,
      isDone: !!done[q.id], pending: !done[q.id] && !q.tomorrow, tomorrow: !!q.tomorrow,
      statusLabel: done[q.id] ? 'Complete' : q.tomorrow ? 'Starts tomorrow' : 'Pending',
      statusCls: done[q.id] ? 'lu-badge--success' : q.tomorrow ? 'lu-badge--warning' : 'lu-badge--neutral',
      nameCls: done[q.id] ? 'd' : '', holdCls: hold === q.id ? 'is-holding' : (s.shake === q.id ? 'is-denied' : ''), p: hold === q.id ? '100%%' : '0%%',
      nextCls: nextId === q.id ? 'is-next' : '', holdText: hold === q.id ? 'KEEP HOLDING…' : 'HOLD TO COMPLETE',
      selCls: selId === q.id ? 'sel' : '', select: () => this.setState({ sel: q.id }),
      down: () => start(q.id), up: stop, noMenu: (e) => e.preventDefault(),
      kdown: (e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); start(q.id); } }
    });
    const quests = list0.map(mk);
    const groups = Object.keys(DOM).map((c) => ({ cat: c.toUpperCase(), level: DOM[c], quests: quests.filter((q) => q.cat === c.toUpperCase()) })).filter((g) => g.quests.length);
    const sel = quests.find((q) => q.id === selId);
    const left = pend.length;
    return {
      %s,
      quests, groups, none: !!v.none, hasQuests: !v.none,
      countLabel: v.none ? 'NO QUESTS' : left + ' PENDING  ·  ' + quests.filter((q) => q.isDone).length + ' DONE',
      timeLabel: left ? '6H 12M LEFT' : 'RESETS IN 6H 12M',
      hasSel: !!sel, sel: sel || {}, selText: !sel ? '' : sel.isDone ? 'Completed today. The reward has been added to your XP and Drachmae.' : sel.tomorrow ? 'Starts tomorrow at 12:00 AM. It can not be completed today and nothing is at stake yet.' : 'Hold the button for 1.2 seconds to complete it. If the day ends first, the XP shown is deducted.',
      live: s.live || '',
      views: Object.keys(V).map((k) => ({ label: V[k].label, cls: k === view ? 'on' : '', pick: () => { clearTimeout(this._t); this.setState({ view: k, extra: {}, hold: '', live: '', sel: '' }); } }))
    };
  }
}""" % (MUTE_JS, MUTE_VALS)

HOLD = ('<sc-if value="{{q.pending}}" hint-placeholder-val="{{ true }}"><button class="lu-hold {{q.holdCls}} {{q.nextCls}}" style="--p:{{q.p}}" aria-label="Hold to complete {{q.name}}" onPointerDown="{{q.down}}" onPointerUp="{{q.up}}" onPointerLeave="{{q.up}}" onContextMenu="{{q.noMenu}}" onKeyDown="{{q.kdown}}" onKeyUp="{{q.up}}">'
        '<span class="lu-hold__fill"></span><span class="lu-hold__label">{{q.holdText}}</span></button></sc-if>')
BADGE = '<span class="lu-badge {{q.statusCls}}">{{q.statusLabel}}</span>'
EMPTY = ('<sc-if value="{{none}}" hint-placeholder-val="{{ false }}"><div class="lu-empty" style="padding:72px 24px">' + lic("quests", 44, 1.25) + '<h3>No daily quests yet</h3><p>Daily quests are the habits you repeat every day. Create your first one to start earning XP. It starts tomorrow.</p><button class="lu-btn">New daily quest</button></div></sc-if>')
LIVE = '<div class="sr" role="status" aria-live="polite">{{live}}</div>'
FOOT = '<div class="cap" style="margin-top:16px;letter-spacing:.14em">DAILY QUESTS CAN NOT BE PAUSED OR DELETED. NEW QUESTS START TOMORROW.</div>'
SUBROW = ('<div style="position:absolute;left:80px;right:80px;top:92px;display:flex;align-items:center;justify-content:space-between"><div style="display:flex;align-items:center;gap:32px">'
          '<div class="lu-sub" role="tablist"><button role="tab" aria-selected="true">Daily</button><button role="tab" aria-selected="false">Special</button></div>'
          '<span class="cap">{{countLabel}}</span></div><div style="display:flex;align-items:center;gap:24px"><span class="cap" style="display:flex;align-items:center;gap:8px">' + lic("clock", 16) + '{{timeLabel}}</span><button class="lu-btn lu-btn--sm lu-btn--secondary">New daily quest</button></div></div>')
CSS = APP_CSS + (
 ".qn{font:600 17px/24px 'Space Grotesk',sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#EAF4FF;min-width:0;overflow:hidden;text-overflow:ellipsis}.qn.d{color:#8FB4DB;text-decoration:line-through;text-decoration-color:#4676AB}"
 ".xv{font:700 15px/1 Orbitron,sans-serif;letter-spacing:.06em;color:#EAF4FF;font-variant-numeric:tabular-nums}.xl{margin-top:6px;font:500 12px/1 'Space Grotesk',sans-serif;letter-spacing:.1em;color:#FF8E8E}"
 ".tr{display:grid;grid-template-columns:32px minmax(220px,1fr) 100px 130px 84px 150px 208px;column-gap:16px;align-items:center;padding:0 24px}.tr.b{height:72px;border-bottom:1px solid #1B3556}.tr.h{height:40px;border-bottom:1px solid #2F8CFF47}"
 ".dr{display:flex;align-items:center;gap:6px;font:700 15px/1 Orbitron,sans-serif;color:#EAF4FF}.dr svg{color:#00D9FF}"
 ".gr{display:flex;align-items:center;gap:20px;height:52px;margin-top:12px}.gr:first-child{margin-top:0}.mb{width:140px;height:6px;background:#0B2340}.mb i{display:block;height:100%;background:#00D9FF}"
 ".qr{display:flex;align-items:center;gap:16px;min-height:68px;padding:0 20px;background:#0B234080;border:1px solid #2F8CFF47;border-left:3px solid #00D9FF;margin-bottom:8px}.qr.sel{background:#00D9FF24;border-color:#00D9FF}"
 ".qr .meta{margin-top:4px;font:500 12px/16px 'Space Grotesk',sans-serif;letter-spacing:.1em;color:#8FB4DB}"
 ".fx{display:flex;justify-content:space-between;align-items:baseline;height:48px;border-bottom:1px solid #1B3556}.fx:last-child{border-bottom:0}.fx b{font:700 17px/1 Orbitron,sans-serif;letter-spacing:.06em;font-variant-numeric:tabular-nums}"
 ".lu-hold{width:200px}.lu-hold.is-denied{animation:lu-shake .3s ease-in-out}")

def table():
    body = T('<div class="tr h cap"><span></span><span>QUEST</span><span>DOMAIN</span><span>XP AT STAKE</span><span>DRACHMAE</span><span>STATUS</span><span></span></div>'
             '<sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="tr b"><span class="lu-quest__rk">{{q.rank}}</span><span class="qn {{q.nameCls}}">{{q.name}}</span><span class="cap">{{q.cat}}</span>'
             '<div><div class="xv">{{q.xpLabel}}</div><div class="xl">{{q.lossLabel}}</div></div><span class="dr">@@coin@@{{q.drLabel}}</span>@@badge@@<div style="display:flex;justify-content:flex-end">@@hold@@</div></div></sc-for>@@foot@@</sc-if>@@empty@@',
             coin=lic("coins", 16), badge=BADGE, hold=HOLD, foot='<div style="padding:16px 24px 0">' + FOOT + '</div>', empty=EMPTY)
    return window(80, 160, 1280, 650, "DAILY QUESTS", body)

def grouped():
    body = T('<div style="padding:24px"><sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{groups}}" as="g" hint-placeholder-count="3"><div><div class="gr"><span style="font:700 14px/1 Orbitron,sans-serif;letter-spacing:.18em;color:#00D9FF">{{g.cat}}</span><span class="cap">LEVEL {{g.level}}</span><span class="mb"><i style="width:{{g.level}}%"></i></span></div>'
             '<sc-for list="{{g.quests}}" as="q" hint-placeholder-count="2"><div class="qr"><span class="lu-quest__rk">{{q.rank}}</span><div style="flex:1;min-width:0"><div class="qn {{q.nameCls}}">{{q.name}}</div><div class="meta">{{q.lossLabel}}  ·  +{{q.dr}} DRACHMAE</div></div>'
             '<span class="xv" style="width:84px;text-align:right">{{q.xpLabel}}</span>@@badge@@@@hold@@</div></sc-for></div></sc-for>@@foot@@</sc-if>@@empty@@</div>',
             badge=BADGE.replace('class="lu-badge', 'style="width:132px;justify-content:center" class="lu-badge'), hold=HOLD, foot=FOOT, empty=EMPTY)
    return window(80, 160, 1280, 650, "DAILY QUESTS · BY DOMAIN", body)

def split():
    left = T('<div style="padding:20px"><sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="qr {{q.selCls}}" onClick="{{q.select}}"><span class="lu-quest__rk">{{q.rank}}</span><div style="flex:1;min-width:0"><div class="qn {{q.nameCls}}" style="font-size:16px">{{q.name}}</div><div class="meta">{{q.cat}}  ·  {{q.statusLabel}}</div></div>'
             '<span class="xv" style="width:76px;text-align:right">{{q.xpLabel}}</span>@@hold@@</div></sc-for>@@foot@@</sc-if>@@empty@@</div>', hold=HOLD.replace("width:200px", ""), foot=FOOT, empty=EMPTY)
    detail = T('<sc-if value="{{hasSel}}" hint-placeholder-val="{{ true }}"><div style="padding:28px 28px">'
               '<div style="display:flex;align-items:center;gap:16px">@@rk@@<div style="min-width:0"><div class="cap">{{sel.cat}}</div><h2 style="margin:6px 0 0;font:700 22px/1.2 Orbitron,sans-serif;letter-spacing:.08em;text-transform:uppercase">{{sel.name}}</h2></div></div>'
               '<div style="margin-top:8px"><span class="lu-badge {{sel.statusCls}}" style="margin-top:12px">{{sel.statusLabel}}</span></div>'
               '<div style="margin-top:20px;border-top:1px solid #1B3556"><div class="fx"><span class="cap">REWARD</span><b>{{sel.xpLabel}}</b></div><div class="fx"><span class="cap">DRACHMAE</span><b>{{sel.drLabel}}</b></div>'
               '<div class="fx"><span class="cap">IF FAILED</span><b style="color:#FF6B6B">{{sel.lossLabel}}</b></div><div class="fx"><span class="cap">DEADLINE</span><b style="font-size:14px">DAY END · 12:00 AM</b></div></div>'
               '<p style="margin:20px 0 0;font:400 15px/22px \'Space Grotesk\',sans-serif;color:#C5DAF0">{{selText}}</p></div></sc-if>', rk=rk("D", 56))
    return window(80, 160, 760, 650, "DAILY QUESTS", left) + window(880, 160, 480, 650, "QUEST DETAIL", detail)

VARS = [("R-E2-Table.dc.html", table, "A · Table", "Quests: Daily · Table"), ("R-E2-Domains.dc.html", grouped, "B · By domain", "Quests: Daily · By domain"), ("R-E2-Split.dc.html", split, "C · List + detail", "Quests: Daily · List and detail")]

def build():
    files = {}
    for i, (fn, f, _, ttl) in enumerate(VARS):
        inner = SUBROW + '<div class="fu">%s</div>' % f() + LIVE + strip("views", "PREVIEW STATE (CANVAS ONLY)", 4)
        files[fn] = doc(ttl, 1440, 900, CSS, page_shell(inner, "hx-e2%d" % i, top=topbar("quests")), LOGIC)
    return files

if __name__ == "__main__":
    for n, t in build().items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
