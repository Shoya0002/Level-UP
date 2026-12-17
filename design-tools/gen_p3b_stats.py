"""Phase 3b · Round E.6 — Stats · three page compositions (A stack / B dashboard rows / C left rail + scrolling column)."""
import json, os, math
from gen_p3b_app import *
from gen_p3b_home import LUC
LUC["chev"] = '<path d="m9 18 6-6-6-6"/>'
LUC["up"] = '<path d="m5 12 7-7 7 7"/><path d="M12 19V5"/>'
LUC["down"] = '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>'

SLOGIC = """const DOM = [
  { n: 'Career', lvl: 18, xp: 14, sug: ['Add a rank D daily for deep work. Career has the most XP at stake but only two dailies.', 'You finish most Career quests before 9 AM. Keep protecting that slot.', 'A rank C special quest fits here: you completed 27 of 30 Career dailies this month.'], rq: [['Budget review', 'Today 06:40 AM', 25], ['Inbox zero', 'Today 06:15 AM', 10], ['Budget review', 'Yesterday 07:05 AM', 25], ['Inbox zero', 'Yesterday 06:30 AM', 10]], gain: 640, lost: 50 },
  { n: 'Health', lvl: 12, xp: 9, sug: ['Health is below your average level. One rank C quest a week would close the gap.', 'Your workout quest fails most often on Mondays. Try a lighter rank D quest that day.', 'Pair a Rest potion reward with a 5-day workout streak.'], rq: [['Morning workout', 'Today 07:42 AM', 40], ['Morning workout', 'Yesterday 07:20 AM', 40], ['Morning workout', 'Sat 08:10 AM', 40]], gain: 480, lost: 120 },
  { n: 'Studies', lvl: 16, xp: 18, sug: ['Studies is close to level 17. Four more completed dailies gets you there.', 'Your reading quest is steady. A special quest on a course or exam would pay well.', 'Evenings work best for you: 80% of Studies quests are done after 6 PM.'], rq: [['Read 20 pages', 'Today 08:55 PM', 25], ['Read 20 pages', 'Yesterday 09:10 PM', 25], ['Read 20 pages', 'Sat 07:40 PM', 25]], gain: 560, lost: 25 },
  { n: 'Finance', lvl: 9, xp: 6, sug: ['Finance has no daily quests this month. Add a rank E quest such as logging expenses.', 'A savings special quest would lift this domain fastest.', 'Your weekly budget review counts toward Career, not Finance. Move it if you want Finance to grow.'], rq: [['Log expenses', '3 days ago 09:00 PM', 10]], gain: 120, lost: 0 },
  { n: 'Creativity', lvl: 6, xp: 3, sug: ['Creativity is your weakest domain. One rank E quest, such as 10 minutes of sketching, is enough to start.', 'Creative quests are most often missed on weekdays. Try Saturday mornings.', 'Unlocking a special quest here would balance your radar.'], rq: [['Sketch for 10 minutes', '5 days ago 05:20 PM', 10]], gain: 80, lost: 30 }
];
const NEWD = DOM.map((d) => Object.assign({}, d, { lvl: 1, xp: 0, rq: [], gain: 0, lost: 0 }));
const LOG = [
  { t: 'Launch the side project', cat: 'Career', rank: 'B', out: 'Completed', xp: '+300 XP', dr: '+312 DR', date: '1 Dec – 14 Dec' },
  { t: 'Finish the course', cat: 'Studies', rank: 'C', out: 'Failed', xp: '−75 XP', dr: '', date: '20 Nov – 4 Dec' },
  { t: 'Run a 10K', cat: 'Health', rank: 'C', out: 'Completed', xp: '+150 XP', dr: '+171 DR', date: '1 Nov – 15 Nov' },
  { t: 'Save 1,000 Drachmae', cat: 'Finance', rank: 'D', out: 'Completed', xp: '+80 XP', dr: '+94 DR', date: '10 Oct – 10 Nov' },
  { t: 'Write a short story', cat: 'Creativity', rank: 'D', out: 'Failed', xp: '−40 XP', dr: '', date: '1 Oct – 15 Oct' }
];
const HIST = [
  { kind: 'up', from: 'D', to: 'C', title: 'Knight', when: '1 Dec 2026 · 09:14 PM' },
  { kind: 'down', from: 'D', to: 'E', title: 'Peasant', when: '19 Oct 2026 · 12:02 AM' },
  { kind: 'up', from: 'E', to: 'D', title: 'Warrior', when: '2 Oct 2026 · 07:48 AM' }
];
const P = @@P@@;
const RAD = { cx: 200, cy: 168, R: 104 };
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
class Component extends DCLogic {
  renderVals() {
    @@MJ@@
    const s = this.state || {};
    const g = (k) => (s[k] !== undefined ? s[k] : P[k]);
    const view = g('view'); const isNew = view === 'new';
    const doms = isNew ? NEWD : DOM;
    const level = isNew ? 1 : 14, xp = isNew ? 0 : 340, max = isNew ? 100 : 500;
    const lit = Math.round(xp / max * 25);
    const rankL = isNew ? 'E' : 'D';
    const N = doms.length;
    const ang = (i) => -Math.PI / 2 + i * 2 * Math.PI / N;
    const pt = (i, f) => [RAD.cx + Math.cos(ang(i)) * RAD.R * f, RAD.cy + Math.sin(ang(i)) * RAD.R * f];
    const pts = (f) => doms.map((d, i) => pt(i, typeof f === 'function' ? f(d) : f).map((v) => v.toFixed(1)).join(',')).join(' ');
    const tipI = g('tip');
        const top = Math.max(25, Math.ceil(Math.max.apply(null, doms.map((d) => d.lvl)) / 25) * 25);
    const f = (d) => Math.min(1, d.lvl / top);
    const radar = {
      rings: [0.25, 0.5, 0.75, 1].map((r) => ({ pts: pts(r) })), poly: pts(f),
      axes: doms.map((d, i) => { const [x, y] = pt(i, 1); return { x2: x.toFixed(1), y2: y.toFixed(1) }; }),
      labels: doms.map((d, i) => { const [x, y] = pt(i, 1.16); const a = Math.cos(ang(i)); return { x: x.toFixed(1), y: (y + 4).toFixed(1), t: d.n.toUpperCase(), anchor: Math.abs(a) < 0.2 ? 'middle' : a > 0 ? 'start' : 'end' }; }),
      dots: doms.map((d, i) => { const [x, y] = pt(i, f(d)); return { x: x.toFixed(1), y: y.toFixed(1), name: d.n, lvl: d.lvl, show: () => this.setState({ tip: i }), r: tipI === i ? 8 : 5 }; })
    };
    const tipPos = typeof tipI === 'number' && radar.dots[tipI] ? radar.dots[tipI] : null;
    const domRows = doms.map((d, i) => ({ name: d.n.toUpperCase(), lvl: d.lvl, xpText: d.xp + ' / 25 XP', segs: Array.from({ length: 25 }, (_, k) => ({ cls: k < d.xp ? 'on' : '' })), open: () => this.setState({ sheet: 'domain', dom: i }), ariaLabel: d.n + ', level ' + d.lvl + ', open details' }));
    // 90 day grid
    const today = new Date(2026, 11, 16);
    const start = new Date(today); start.setDate(today.getDate() - (12 * 7 + today.getDay()));
    const cells = []; const sel = g('day');
    for (let j = 0; j < 91; j++) {
      const d = new Date(start); d.setDate(start.getDate() + j);
      const future = d > today;
      const r = (j * 7 + 3) % 11; const st = isNew ? 'none' : (j < 8 ? 'none' : r < 6 ? 'ok' : r < 9 ? 'part' : 'fail');
      cells.push({ j, label: MON[d.getMonth()] + ' ' + d.getDate(), st, future, cls: future ? 'fut' : st, ring: j === Math.min(90, 12 * 7 + today.getDay()) ? 'today' : (sel === j ? 'sel' : ''),
        aria: MON[d.getMonth()] + ' ' + d.getDate() + ': ' + (st === 'ok' ? 'all quests done' : st === 'part' ? 'some quests done' : st === 'fail' ? 'quests failed' : 'no data'), open: () => this.setState({ sheet: 'day', day: j }) });
    }
    const dc = cells[typeof sel === 'number' ? sel : 0];
    const dayData = dc ? ({ ok: { c: 4, f: 0, xp: '+100 XP', pen: 'None' }, part: { c: 3, f: 1, xp: '+50 XP', pen: '−25 XP' }, fail: { c: 0, f: 4, xp: '−100 XP', pen: '−100 XP' }, none: { c: 0, f: 0, xp: '', pen: '' } })[dc.st] : null;
    const qn = [['Morning workout', 40], ['Read 20 pages', 25], ['Budget review', 25], ['Inbox zero', 10]];
    const dayRows = !dayData ? [] : dc.st === 'none' ? [] : qn.map((q, i) => { const ok = i < dayData.c; return { name: q[0], ok, bad: !ok, xp: (ok ? '+' : '−') + q[1] + ' XP' }; });
    const dm = doms[typeof g('dom') === 'number' ? g('dom') : 0];
    const series = Array.from({ length: 30 }, (_, i) => Math.max(1, Math.round(dm.lvl - (29 - i) * 0.12 - ((i * 5) % 3) * 0.2)));
    const mn = Math.min.apply(null, series), mx = Math.max.apply(null, series);
    const line = series.map((v, i) => (10 + i * (300 / 29)).toFixed(1) + ',' + (70 - (mx === mn ? 35 : (v - mn) / (mx - mn) * 56)).toFixed(1)).join(' ');
    const fo = g('fout'), fr = g('frank');
    const logRows = (isNew ? [] : LOG).filter((r) => (fo === 'All' || r.out === fo) && (fr === 'All' || r.rank === fr)).map((r) => ({ t: r.t, cat: r.cat.toUpperCase(), rank: r.rank, out: r.out, ok: r.out === 'Completed', bad: r.out === 'Failed', xp: r.xp, dr: r.dr, date: r.date }));
    const hist = isNew ? [] : HIST.map((h) => ({ up: h.kind === 'up', down: h.kind === 'down', from: h.from, to: h.to, title: h.title.toUpperCase(), when: h.when }));
    const body = { name: dm.n.toUpperCase(), lvl: dm.lvl, gain: '+' + dm.gain + ' XP', lost: '−' + dm.lost + ' XP', rq: dm.rq.map((q) => ({ name: q[0], when: q[1], xp: '+' + q[2] + ' XP' })), sug: dm.sug.map((t) => ({ t })), noRq: dm.rq.length === 0, hasRq: dm.rq.length > 0 };
    return {
      @@MV@@,
      isNew, notNew: !isNew, level, rankL, rS: rankL === 'S', rA: rankL === 'A', rB: rankL === 'B', rC: rankL === 'C', rD: rankL === 'D', rE: rankL === 'E',
      rankTitle: isNew ? 'PEASANT' : 'WARRIOR', xpText: xp + ' / ' + max, toNext: (max - xp) + ' TO LEVEL ' + (level + 1), totalXp: isNew ? '0' : '8,420', segs: Array.from({ length: 25 }, (_, i) => ({ cls: i < lit ? 'on' : '' })),
      radar, tipOpen: !!tipPos, tipX: tipPos ? (parseFloat(tipPos.x) / 4).toFixed(2) + '%' : '0', tipY: tipPos ? (parseFloat(tipPos.y) / 3.4).toFixed(2) + '%' : '0', tipTf: tipPos && parseFloat(tipPos.x) > 260 ? 'translate(calc(-100% - 12px),-130%)' : 'translate(12px,-130%)', tipText: tipPos ? tipPos.name + ' — ' + tipPos.lvl + ' / 100' : '',
      outer: 'OUTER RING = LEVEL ' + top, strongest: doms.slice().sort((a, b) => b.lvl - a.lvl)[0].n.toUpperCase(), weakest: doms.slice().sort((a, b) => a.lvl - b.lvl)[0].n.toUpperCase(),
      domRows, cells, weeks: 13, noData: isNew,
      logRows, hasLog: logRows.length > 0, noLog: logRows.length === 0, logEmptyText: isNew ? 'No special quests yet. Your integrity log fills as you complete or fail them.' : 'No quests match these filters.',
      outChips: ['All', 'Completed', 'Failed'].map((x) => ({ label: x, pressed: fo === x ? 'true' : 'false', pick: () => this.setState({ fout: x }) })),
      rankChips: ['All', 'S', 'A', 'B', 'C', 'D', 'E'].map((x) => ({ label: x, pressed: fr === x ? 'true' : 'false', pick: () => this.setState({ frank: x }) })),
      hist, hasHist: hist.length > 0, noHist: hist.length === 0, histEmpty: isNew ? 'No rank changes yet. You start as a Peasant (E).' : '',
      sheetDomain: g('sheet') === 'domain', sheetDay: g('sheet') === 'day', closeSheet: () => this.setState({ sheet: '' }),
      d: body, line, dayTitle: dc ? dc.label.toUpperCase() : '', dayHas: dc && dc.st !== 'none', dayNone: !dc || dc.st === 'none', dayRows, dayXp: dayData ? dayData.xp : '', dayPen: dayData ? dayData.pen : '', dayC: dayData ? dayData.c : 0, dayF: dayData ? dayData.f : 0,
      dayStatus: dc ? ({ ok: 'ALL QUESTS COMPLETED', part: 'PARTIAL DAY', fail: 'ALL QUESTS FAILED', none: 'NO DATA' })[dc.st] : '', dayCls: dc ? ({ ok: 'lu-badge--success', part: 'lu-badge--warning', fail: 'lu-badge--danger', none: 'lu-badge--neutral' })[dc.st] : '',
      views: [{ label: 'DEFAULT', cls: view === 'default' ? 'on' : '', pick: () => this.setState({ view: 'default', sheet: '', tip: null, day: null }) }, { label: 'NEW PLAYER', cls: isNew ? 'on' : '', pick: () => this.setState({ view: 'new', sheet: '', tip: null, day: null }) }]
    };
  }
}""".replace("@@MJ@@", MUTE_JS).replace("@@MV@@", MUTE_VALS)

def fwin(title, body, w=None, extra="", pad=0):
    st = "width:%dpx;" % w if w else ""
    return ('<section class="lu-window" style="position:relative;%sheight:auto"><div class="lu-window__in" style="height:auto"><div class="lu-window__bar"><span>[ %s ]</span><span>%s</span></div><div>%s</div></div></section>') % (st, title, extra, body)

CSS = APP_CSS + PHONE_TILE_CSS + (
 ".dm{display:flex;align-items:center;gap:20px;width:100%;min-height:68px;padding:0 20px;background:#0B234080;border:1px solid #2F8CFF47;border-left:3px solid #00D9FF;color:#EAF4FF;margin-bottom:8px;cursor:pointer;text-align:left}.dm:hover{background:#081B33;border-color:#2F8CFF}.dm:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
 ".dm .nm{width:120px;font:700 14px/1 Orbitron,sans-serif;letter-spacing:.14em}.dm .xt{width:96px;text-align:right}"
 ".gcol{display:grid;grid-auto-flow:column;grid-template-rows:repeat(7,24px);gap:4px}.gc{width:24px;height:24px;padding:0;border:0;background:transparent;cursor:pointer;position:relative}.gc i{position:absolute;inset:2px;display:block;border:1px solid #2A4263;background:#0B2340}.gc.ok i{background:#34D399;border-color:#34D399}.gc.part i{background:#FBBF24;border-color:#FBBF24}.gc.fail i{background:#FF6B6B;border-color:#FF6B6B}.gc.fut{visibility:hidden}.gc.today i{outline:2px solid #00D9FF;outline-offset:1px}.gc.sel i{outline:2px solid #EAF4FF;outline-offset:1px}.gc:focus-visible{outline:2px solid #00D9FF;outline-offset:1px}"
 ".lg{display:flex;align-items:center;gap:8px;font:500 12px/16px 'Space Grotesk',sans-serif;letter-spacing:.1em;color:#8FB4DB}.lg i{display:inline-block;width:14px;height:14px;border:1px solid #2A4263}.lg .ok{background:#34D399;border-color:#34D399}.lg .part{background:#FBBF24;border-color:#FBBF24}.lg .fail{background:#FF6B6B;border-color:#FF6B6B}"
 ".lr{display:grid;grid-template-columns:32px 1fr 110px 110px;column-gap:16px;align-items:center;min-height:60px;padding:0 4px;border-bottom:1px solid #1B3556}.lr .t{font:600 15px/22px 'Space Grotesk',sans-serif;letter-spacing:.08em;text-transform:uppercase}.lr .m{font:500 12px/16px 'Space Grotesk',sans-serif;letter-spacing:.1em;color:#8FB4DB;margin-top:2px}"
 ".hr{display:flex;align-items:center;gap:14px;min-height:64px;border-bottom:1px solid #1B3556}.hr:last-child{border-bottom:0}"
 ".none{padding:20px;border:1px dashed #2A4263;color:#8FB4DB;font:500 13px/18px 'Space Grotesk',sans-serif;letter-spacing:.1em;text-transform:uppercase}"
 ".fx{display:flex;justify-content:space-between;align-items:baseline;height:44px;border-bottom:1px solid #1B3556}.fx b{font:700 16px/1 Orbitron,sans-serif;letter-spacing:.06em}"
 ".sug{display:flex;gap:12px;padding:12px 14px;border:1px solid #2F8CFF47;background:#0B234080;margin-bottom:8px;font:400 14px/20px 'Space Grotesk',sans-serif;color:#C5DAF0}.sug svg{flex:none;color:#00D9FF;margin-top:2px}"
 ".scr{position:absolute;left:0;right:0;top:72px;bottom:0;overflow-y:auto;padding:24px 80px 96px}.scr::-webkit-scrollbar{width:10px}.scr::-webkit-scrollbar-thumb{background:#2A4263}"
 ".rt{position:absolute;padding:6px 10px;background:#0B2340;border:1px solid #00D9FF;font:600 12px/16px 'Space Grotesk',sans-serif;letter-spacing:.08em;color:#EAF4FF;white-space:nowrap;pointer-events:none}")

def rank_if(prefix, size):
    return "".join('<sc-if value="{{%s.r%s}}" hint-placeholder-val="{{ %s }}">%s</sc-if>' % (prefix, r, "true" if r == "D" else "false", rk(r, size)) for r in "SABCDE") if prefix else \
           "".join('<sc-if value="{{r%s}}" hint-placeholder-val="{{ %s }}">%s</sc-if>' % (r, "true" if r == "D" else "false", rk(r, size)) for r in "SABCDE")

def master(compact=False, phone=False):
    if phone:
        return fwin("MASTER XP", T('<div style="padding:16px"><div style="display:flex;align-items:center;gap:16px">@@rk@@<div><div class="cap">LEVEL</div><div style="font:900 36px/1 Orbitron,sans-serif;margin-top:6px;text-shadow:0 0 24px rgba(0,217,255,.4)">{{level}}</div></div><div style="flex:1;text-align:right"><div class="cap">{{rankTitle}}</div><div class="cap" style="margin-top:6px">TOTAL XP <b style="color:#EAF4FF;font-weight:600">{{totalXp}}</b></div></div></div><div class="lu-xp" style="margin-top:14px" role="img" aria-label="XP {{xpText}}"><sc-for list="{{segs}}" as="s" hint-placeholder-count="25"><i class="{{s.cls}}"></i></sc-for></div><div class="lu-xp__meta"><span><b>{{xpText}}</b> XP</span><span>{{toNext}}</span></div></div>', rk=rank_if("", 48)), '')
    return fwin("MASTER XP", T('<div style="padding:24px 28px;display:flex;align-items:center;gap:@@gap@@px">@@rk@@<div><div class="cap">LEVEL</div><div style="font:900 @@fs@@px/1 Orbitron,sans-serif;margin-top:8px;text-shadow:0 0 28px rgba(0,217,255,.4)">{{level}}</div></div>'
        '<div style="flex:1;min-width:0"><div class="cap" style="display:flex;justify-content:space-between;margin-bottom:10px"><span style="display:flex;align-items:center;gap:8px">@@t@@<b style="color:#EAF4FF;font-weight:600">{{rankTitle}}</b></span><span>TOTAL XP <b style="color:#EAF4FF;font-weight:600">{{totalXp}}</b></span></div>'
        '<div class="lu-xp" role="img" aria-label="XP {{xpText}}"><sc-for list="{{segs}}" as="s" hint-placeholder-count="25"><i class="{{s.cls}}"></i></sc-for></div>'
        '<div class="lu-xp__meta"><span><b>{{xpText}}</b> XP</span><span>{{toNext}}</span></div></div></div>', rk=rank_if("", 64 if not compact else 56), gap="24" if not compact else "16", fs="44" if not compact else "34", t=""), '')

def radar_block(w=None):
    svgx = ('<div style="position:relative;width:100%;max-width:400px;aspect-ratio:400/340;margin:0 auto"><svg viewBox="0 0 400 340" width="100%" height="100%" role="img" aria-label="Domain radar chart">'
            '<sc-for list="{{radar.rings}}" as="r" hint-placeholder-count="4"><polygon points="{{r.pts}}" fill="none" stroke="#1B3556" stroke-width="1"/></sc-for>'
            '<sc-for list="{{radar.axes}}" as="a" hint-placeholder-count="5"><line x1="200" y1="168" x2="{{a.x2}}" y2="{{a.y2}}" stroke="#1B3556"/></sc-for>'
            '<polygon points="{{radar.poly}}" fill="rgba(0,217,255,.16)" stroke="#00D9FF" stroke-width="2" style="filter:drop-shadow(0 0 8px rgba(0,217,255,.45))"/>'
            '<sc-for list="{{radar.labels}}" as="l" hint-placeholder-count="5"><text x="{{l.x}}" y="{{l.y}}" text-anchor="{{l.anchor}}" style="font:600 11px \'Space Grotesk\',sans-serif;letter-spacing:.12em;fill:#C5DAF0">{{l.t}}</text></sc-for>'
            '<sc-for list="{{radar.dots}}" as="d" hint-placeholder-count="5"><circle cx="{{d.x}}" cy="{{d.y}}" r="{{d.r}}" fill="#00D9FF" stroke="#020817" stroke-width="2"/><circle cx="{{d.x}}" cy="{{d.y}}" r="20" fill="transparent" tabindex="0" role="button" aria-label="{{d.name}} level {{d.lvl}} of 100" onClick="{{d.show}}" style="cursor:pointer"/></sc-for></svg>'
            '<sc-if value="{{tipOpen}}" hint-placeholder-val="{{ false }}"><div class="rt" style="left:{{tipX}};top:{{tipY}};transform:{{tipTf}}">{{tipText}}</div></sc-if></div>')
    return svgx

RADAR_NOTE = ('<div class="cap" style="text-align:center;letter-spacing:.14em;margin-top:4px">{{outer}} · TAP A POINT FOR ITS LEVEL</div>'
              '<sc-if value="{{notNew}}" hint-placeholder-val="{{ true }}"><div style="display:flex;justify-content:center;gap:28px;margin-top:14px" class="cap"><span>STRONGEST <b style="color:#EAF4FF;font-weight:600">{{strongest}}</b></span><span>WEAKEST <b style="color:#FBBF24;font-weight:600">{{weakest}}</b></span></div></sc-if>'
              '<sc-if value="{{isNew}}" hint-placeholder-val="{{ false }}"><div class="cap" style="text-align:center;margin-top:14px;letter-spacing:.14em">NO DATA YET. COMPLETE QUESTS TO GROW YOUR DOMAINS.</div></sc-if>')

def radar(w=None):
    return fwin("DOMAIN RADAR", '<div style="padding:20px 24px 24px">' + radar_block() + RADAR_NOTE + '</div>', w)

def domains(w=None):
    rows = ('<sc-for list="{{domRows}}" as="d" hint-placeholder-count="5"><button class="dm" onClick="{{d.open}}" aria-label="{{d.ariaLabel}}"><span class="nm">{{d.name}}</span><span class="cap">LEVEL {{d.lvl}}</span>'
            '<div class="lu-xp lu-xp--sm" style="flex:1" role="img" aria-label="Domain XP"><sc-for list="{{d.segs}}" as="s" hint-placeholder-count="25"><i class="{{s.cls}}"></i></sc-for></div><span class="cap xt">{{d.xpText}}</span><span style="color:#8FB4DB;display:flex">' + lic("chev", 20) + '</span></button></sc-for>')
    return fwin("DOMAIN LEVELS", '<div style="padding:20px 24px 12px">' + rows + '<div class="cap" style="letter-spacing:.14em;padding-bottom:8px">TAP A DOMAIN FOR ITS DETAILS</div></div>', w)

def gridblock(w=None):
    legend = '<div class="lg" style="margin-top:14px;gap:18px"><span><i style="display:inline-block;width:14px;height:14px;border:1px solid #2A4263"></i> NO DATA</span><span class="lg"><i class="fail"></i> FAILED</span><span class="lg"><i class="part"></i> PARTIAL</span><span class="lg"><i class="ok"></i> ALL DONE</span></div>'
    body = ('<div style="padding:20px 24px 20px"><div style="display:flex;gap:12px"><div style="display:grid;grid-template-rows:repeat(7,24px);gap:4px;font:500 11px/24px \'Space Grotesk\',sans-serif;letter-spacing:.1em;color:#8FB4DB"><span></span><span>MON</span><span></span><span>WED</span><span></span><span>FRI</span><span></span></div>'
            '<div class="gcol"><sc-for list="{{cells}}" as="c" hint-placeholder-count="91"><button class="gc {{c.cls}} {{c.ring}}" aria-label="{{c.aria}}" onClick="{{c.open}}"><i></i></button></sc-for></div></div>'
            '<sc-if value="{{noData}}" hint-placeholder-val="{{ false }}"><div class="cap" style="margin-top:12px;letter-spacing:.14em">NO DATA YET. EACH DAY YOU COMPLETE QUESTS FILLS A SQUARE.</div></sc-if>' + legend + '</div>')
    return fwin("CONSISTENCY · LAST 90 DAYS", body, w)

def logblock(w=None):
    chips = lambda lst: '<div class="lu-chips"><sc-for list="{{%s}}" as="c" hint-placeholder-count="7"><button class="lu-chip" style="height:36px;min-width:36px;padding:0 12px" aria-pressed="{{c.pressed}}" onClick="{{c.pick}}">{{c.label}}</button></sc-for></div>' % lst
    rows = ('<sc-for list="{{logRows}}" as="r" hint-placeholder-count="5"><div class="lr"><span class="lu-quest__rk" style="border-color:#B794F6;color:#B794F6">{{r.rank}}</span><div style="min-width:0"><div class="t">{{r.t}}</div><div class="m">{{r.cat}}  ·  {{r.date}}</div></div>'
            '<span><sc-if value="{{r.ok}}" hint-placeholder-val="{{ true }}"><span class="lu-badge lu-badge--success">Completed</span></sc-if><sc-if value="{{r.bad}}" hint-placeholder-val="{{ false }}"><span class="lu-badge lu-badge--danger">Failed</span></sc-if></span>'
            '<div style="text-align:right;font:700 14px/1.3 Orbitron,sans-serif"><div style="color:{{r.ok}}">{{r.xp}}</div><div class="m" style="font-family:\'Space Grotesk\'">{{r.dr}}</div></div></div></sc-for>')
    rows = rows.replace('<div style="color:{{r.ok}}">{{r.xp}}</div>', '<div>{{r.xp}}</div>')
    body = ('<div style="padding:18px 24px 20px"><div style="display:flex;gap:20px;flex-wrap:wrap;align-items:center;margin-bottom:14px"><div style="display:flex;align-items:center;gap:10px"><span class="cap">OUTCOME</span>' + chips("outChips") + '</div><div style="display:flex;align-items:center;gap:10px"><span class="cap">RANK</span>' + chips("rankChips") + '</div></div>'
            '<sc-if value="{{hasLog}}" hint-placeholder-val="{{ true }}">' + rows + '<div class="cap" style="margin-top:14px;letter-spacing:.14em">THE LOG IS PERMANENT. ENTRIES CAN NOT BE DELETED.</div></sc-if><sc-if value="{{noLog}}" hint-placeholder-val="{{ false }}"><div class="none">{{logEmptyText}}</div></sc-if></div>')
    return fwin("SPECIAL QUEST LOG", body, w)

def histblock(w=None):
    rows = ('<sc-for list="{{hist}}" as="h" hint-placeholder-count="3"><div class="hr"><span style="display:flex;align-items:center;gap:6px"><sc-if value="{{h.up}}" hint-placeholder-val="{{ true }}"><span class="lu-badge lu-badge--success">' + lic("up", 12, 2.5) + ' Promoted</span></sc-if><sc-if value="{{h.down}}" hint-placeholder-val="{{ false }}"><span class="lu-badge lu-badge--danger">' + lic("down", 12, 2.5) + ' Demoted</span></sc-if></span>'
            '<span style="font:700 14px/1 Orbitron,sans-serif;letter-spacing:.1em">{{h.from}} → {{h.to}}</span><span class="cap" style="flex:1;color:#EAF4FF">{{h.title}}</span><span class="cap">{{h.when}}</span></div></sc-for>')
    return fwin("RANK HISTORY", '<div style="padding:12px 24px 18px"><sc-if value="{{hasHist}}" hint-placeholder-val="{{ true }}">' + rows + '</sc-if><sc-if value="{{noHist}}" hint-placeholder-val="{{ false }}"><div class="none" style="margin-top:8px">{{histEmpty}}</div></sc-if></div>', w)

DOMAIN_SHEET = ('<sc-if value="{{sheetDomain}}" hint-placeholder-val="{{ false }}"><div class="lu-scrim" onClick="{{closeSheet}}"></div><aside class="lu-sheet" role="dialog" aria-modal="true" aria-labelledby="dh"><div class="lu-sheet__head"><span id="dh">{{d.name}}</span><button class="lu-icobtn" aria-label="Close" onClick="{{closeSheet}}">' + lic("x", 22) + '</button></div>'
    '<div class="lu-sheet__body"><div style="display:flex;justify-content:space-between;align-items:baseline"><span class="cap">DOMAIN LEVEL</span><span style="font:900 40px/1 Orbitron,sans-serif">{{d.lvl}}</span></div>'
    '<div class="cap" style="margin-top:22px">LEVEL OVER THE LAST 30 DAYS</div><svg viewBox="0 0 320 80" width="100%" height="80" style="margin-top:8px" role="img" aria-label="Level progression over 30 days"><line x1="10" y1="72" x2="310" y2="72" stroke="#1B3556"/><polyline points="{{line}}" fill="none" stroke="#00D9FF" stroke-width="2" stroke-linejoin="round"/></svg>'
    '<div style="margin-top:12px;border-top:1px solid #1B3556"><div class="fx"><span class="cap">XP GAINED · 30 DAYS</span><b style="color:#34D399">{{d.gain}}</b></div><div class="fx"><span class="cap">XP LOST · 30 DAYS</span><b style="color:#FF6B6B">{{d.lost}}</b></div></div>'
    '<div class="cap" style="margin-top:22px">QUESTS COMPLETED</div><div style="margin-top:8px"><sc-if value="{{d.hasRq}}" hint-placeholder-val="{{ true }}"><sc-for list="{{d.rq}}" as="q" hint-placeholder-count="4"><div class="fx" style="height:52px"><div><div style="font:600 14px/20px \'Space Grotesk\',sans-serif;letter-spacing:.08em;text-transform:uppercase">{{q.name}}</div><div class="cap" style="letter-spacing:.08em">{{q.when}}</div></div><b style="font-size:14px;color:#34D399">{{q.xp}}</b></div></sc-for></sc-if><sc-if value="{{d.noRq}}" hint-placeholder-val="{{ false }}"><div class="none">No quests completed in this domain yet.</div></sc-if></div>'
    '<div class="cap" style="margin-top:22px">SYSTEM SUGGESTS</div><div style="margin-top:8px"><sc-for list="{{d.sug}}" as="s" hint-placeholder-count="3"><div class="sug">' + lic("up", 18) + '<span>{{s.t}}</span></div></sc-for></div></div></aside></sc-if>')
DAY_SHEET = ('<sc-if value="{{sheetDay}}" hint-placeholder-val="{{ false }}"><div class="lu-scrim" onClick="{{closeSheet}}"></div><aside class="lu-sheet" role="dialog" aria-modal="true" aria-labelledby="yh"><div class="lu-sheet__head"><span id="yh">{{dayTitle}}</span><button class="lu-icobtn" aria-label="Close" onClick="{{closeSheet}}">' + lic("x", 22) + '</button></div>'
    '<div class="lu-sheet__body"><span class="lu-badge {{dayCls}}">{{dayStatus}}</span>'
    '<sc-if value="{{dayHas}}" hint-placeholder-val="{{ true }}"><div style="margin-top:20px;border-top:1px solid #1B3556"><div class="fx"><span class="cap">COMPLETED</span><b>{{dayC}}</b></div><div class="fx"><span class="cap">FAILED</span><b>{{dayF}}</b></div><div class="fx"><span class="cap">XP CHANGE</span><b>{{dayXp}}</b></div><div class="fx"><span class="cap">PENALTIES</span><b style="color:#FF6B6B">{{dayPen}}</b></div></div>'
    '<div class="cap" style="margin-top:22px">DAILY QUESTS</div><div style="margin-top:8px"><sc-for list="{{dayRows}}" as="q" hint-placeholder-count="4"><div class="fx" style="height:48px"><span style="font:600 14px/20px \'Space Grotesk\',sans-serif;letter-spacing:.08em;text-transform:uppercase">{{q.name}}</span><b style="font-size:14px">{{q.xp}}</b></div></sc-for></div>'
    '<p class="cap" style="margin-top:18px;letter-spacing:.14em">READ ONLY. THIS DAY CAN NOT BE CHANGED.</p></sc-if>'
    '<sc-if value="{{dayNone}}" hint-placeholder-val="{{ false }}"><p style="margin:20px 0 0;font:400 15px/22px \'Space Grotesk\',sans-serif;color:#C5DAF0">No quests were assigned on this day, so there is nothing to show.</p></sc-if></div></aside></sc-if>')

def page(layout, cid, ttl, strip_on=True, view="default", sheet="", dom=0, day=None, tip=None):
    P = json.dumps({"view": view, "sheet": sheet, "dom": dom, "day": day, "tip": tip, "fout": "All", "frank": "All"})
    if layout == "A":
        inner = '<div class="scr"><div style="display:flex;flex-direction:column;gap:20px;max-width:1280px">' + master() + radar(None) + domains(None) + gridblock(None) + logblock(None) + histblock(None) + '</div></div>'
    elif layout == "B":
        inner = ('<div class="scr"><div style="display:flex;flex-direction:column;gap:20px;max-width:1280px">' + master() +
                 '<div style="display:flex;gap:20px;align-items:flex-start"><div style="width:480px;flex:none">' + radar() + '</div><div style="flex:1;min-width:0">' + domains() + '</div></div>' +
                 gridblock() + '<div style="display:flex;gap:20px;align-items:flex-start"><div style="flex:1;min-width:0">' + logblock() + '</div><div style="width:440px;flex:none">' + histblock() + '</div></div></div></div>')
    else:
        inner = ('<div style="position:absolute;left:80px;top:96px;width:480px;display:flex;flex-direction:column;gap:20px">' + master(True).replace("padding:24px 28px", "padding:20px 20px") + radar() + '</div>'
                 '<div class="scr" style="left:600px;padding:24px 80px 96px 0"><div style="display:flex;flex-direction:column;gap:20px">' + domains() + gridblock() + logblock() + histblock() + '</div></div>')
    sheets = '<div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:none"><div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:auto">' + DOMAIN_SHEET + DAY_SHEET + '</div></div>'
    strip_html = strip("views", "PREVIEW STATE (CANVAS ONLY)", 2) if strip_on else ""
    return doc(ttl, 1440, 900, CSS, page_shell(inner + sheets + strip_html, cid, top=topbar("stats")), SLOGIC.replace("@@P@@", P))

VARS = [("R-E7-Stack.dc.html", "A", "A · Single column", "Stats · Single column"), ("R-E7-Rows.dc.html", "B", "B · Dashboard rows", "Stats · Dashboard rows"), ("R-E7-Rail.dc.html", "C", "C · Left rail", "Stats · Left rail")]

def build():
    f = {}
    for i, (fn, lay, _, ttl) in enumerate(VARS):
        f[fn] = page(lay, "hx-e7%d" % i, ttl)
    return f

if __name__ == "__main__":
    for n, t in build().items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
