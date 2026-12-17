"""Phase 3b · Round B — Home · three variations of the picked direction (B · Window). Run: python gen_p3b_homeB.py"""
import json, os
from gen_r5 import *
from gen_p3b_home import lic, rank, avatar, topbar, COMMON_CSS, WIN, HOLDBTN as _H0

def T(s, **kw):
    for k, v in kw.items(): s = s.replace("@@%s@@" % k, v)
    return s

EXTRA_CSS = (
 ".sg.ga{background:rgba(251,191,36,.3);border-color:#FBBF24}.sg.gr{background:rgba(255,107,107,.3);border-color:#FF6B6B}"
 ".hold.pri{background:#00D9FF;color:#020817;border-color:#00D9FF}.hold.pri .hf{background:rgba(2,8,23,.32)}.hold.pri:hover{background:#19BFFF}"
 ".pv{height:32px;padding:0 12px;background:transparent;border:1px solid #2A4263;color:#8FB4DB;font:500 12px/1 'Space Grotesk',sans-serif;letter-spacing:.12em;cursor:pointer}.pv.on{border-color:#00D9FF;color:#00D9FF}.pv:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
 ".bn{display:flex;align-items:center;gap:10px;padding:12px 16px;margin-bottom:16px;font:600 13px/18px 'Space Grotesk',sans-serif;letter-spacing:.14em;border:1px solid}"
 ".bn.a{color:#FBBF24;border-color:#FBBF24;background:rgba(251,191,36,.08)}.bn.r{color:#FF6B6B;border-color:#FF6B6B;background:rgba(255,107,107,.08)}"
 ".tm.a{color:#FBBF24}.tm.r{color:#FF6B6B}"
 "@keyframes scan{0%{transform:translateY(0);opacity:0}8%{opacity:.5}92%{opacity:.5}100%{transform:translateY(640px);opacity:0}}.scan{position:absolute;left:0;right:0;top:44px;height:2px;background:linear-gradient(90deg,rgba(0,217,255,0),#00D9FF,rgba(0,217,255,0));animation:scan 7s linear infinite;pointer-events:none}"
 "@media (prefers-reduced-motion:reduce){.scan{display:none}}"
)

LOGIC = """const MAX0 = 500;
const QS = [
  { id: '1', name: 'Morning workout', rank: 'C', xp: 40 },
  { id: '2', name: 'Read 20 pages', rank: 'D', xp: 25 },
  { id: '3', name: 'Budget review', rank: 'D', xp: 25 },
  { id: '4', name: 'Inbox zero', rank: 'E', xp: 10 }
];
const V = {
  default: { label: 'DEFAULT', level: 14, rank: 'D', title: 'WARRIOR', xp: 340, max: 500, done: { '4': 1 }, time: '6H 12M', near: false },
  first:   { label: 'FIRST TIME', level: 1, rank: 'E', title: 'PEASANT', xp: 0, max: 100, none: true, time: '', near: false },
  cleared: { label: 'ALL CLEARED', level: 14, rank: 'D', title: 'WARRIOR', xp: 500, max: 500, done: { '1': 1, '2': 1, '3': 1, '4': 1 }, time: '6H 12M', near: false },
  amber:   { label: 'XP AT RISK', level: 14, rank: 'D', title: 'WARRIOR', xp: 340, max: 500, done: { '4': 1 }, time: '1H 04M', near: true },
  red:     { label: 'LEVEL DOWN RISK', level: 14, rank: 'D', title: 'WARRIOR', xp: 40, max: 500, done: { '4': 1 }, time: '1H 04M', near: true },
  maxed:   { label: 'LEVEL 100', level: 100, rank: 'S', title: 'SHADOW MONARCH', xp: 1, max: 1, done: { '1': 1, '4': 1 }, time: '6H 12M', near: false, maxed: true }
};
class Component extends DCLogic {
  renderVals() {
    %s
    const s = this.state || {};
    const view = s.view || '@@VIEW@@';
    const v = V[view];
    const extra = s.extra || {};
    const hold = s.hold || '';
    const start = (id) => {
      this.setState({ hold: id });
      clearTimeout(this._t);
      this._t = setTimeout(() => {
        const e = Object.assign({}, (this.state && this.state.extra) || {}); e[id] = 1;
        this.setState({ extra: e, hold: '' });
      }, 1200);
    };
    const stop = () => { clearTimeout(this._t); if (this.state && this.state.hold) this.setState({ hold: '' }); };
    const done = Object.assign({}, v.done || {}, extra);
    const list = v.none ? [] : QS;
    let xp = v.xp; list.forEach((q) => { if (extra[q.id] && !(v.done || {})[q.id]) xp += q.xp; });
    xp = Math.min(xp, v.max);
    const pend = list.filter((q) => !done[q.id]);
    const risk = pend.reduce((a, q) => a + q.xp, 0);
    const down = !v.maxed && v.near && pend.length > 0 && risk > xp;
    const amber = !v.maxed && v.near && pend.length > 0 && !down;
    const lit = Math.round(xp / v.max * 25);
    const rs = (down || amber) ? Math.max(1, Math.min(lit, Math.round(Math.min(risk, xp) / v.max * 25))) : 0;
    const tone = down ? 'r' : amber ? 'a' : '';
    const nextId = pend.length ? pend[0].id : '';
    return {
      %s,
      level: v.level, rankL: v.rank, title: v.title, xp, max: v.max, toNext: v.max - xp, nextLevel: v.level + 1, lowerLevel: v.level - 1,
      maxed: !!v.maxed, notMaxed: !v.maxed, none: !!v.none, hasQuests: !v.none,
      segs: Array.from({ length: 25 }, (_, i) => ({ cls: i < lit ? (i >= lit - rs && rs ? (down ? 'gr' : 'ga') : 'on') : '' })),
      showAmber: amber, showRed: down, tone, riskXp: risk,
      cleared: !v.none && pend.length === 0, active: !v.none && pend.length > 0,
      timeLabel: pend.length ? v.time + ' LEFT  ·  ' + pend.length + ' REMAINING' : 'DAILY QUESTS CLEARED',
      timeCls: tone,
      quests: list.map((q) => ({
        name: q.name, rank: q.rank, xpLabel: '+' + q.xp + ' XP',
        isDone: !!done[q.id], pending: !done[q.id], nameCls: done[q.id] ? 'd' : '', holdCls: hold === q.id ? 'on' : '', nextCls: nextId === q.id ? 'pri' : '',
        down: () => start(q.id), up: stop,
        kdown: (e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); start(q.id); } }
      })),
      views: Object.keys(V).map((k) => ({ label: V[k].label, cls: k === view ? 'on' : '', pick: () => { clearTimeout(this._t); this.setState({ view: k, extra: {}, hold: '' }); } }))
    };
  }
}""" % (MUTE_JS, MUTE_VALS)

HOLD = ('<sc-if value="{{q.pending}}" hint-placeholder-val="{{ true }}"><button class="hold {{q.holdCls}} {{q.nextCls}}" aria-label="Hold to complete {{q.name}}" onPointerDown="{{q.down}}" onPointerUp="{{q.up}}" onPointerLeave="{{q.up}}" onKeyDown="{{q.kdown}}" onKeyUp="{{q.up}}">'
        '<span class="hf"></span><span class="ht">HOLD TO COMPLETE</span></button></sc-if>'
        '<sc-if value="{{q.isDone}}" hint-placeholder-val="{{ false }}"><span class="done">' + lic("check", 18, 2.25) + ' COMPLETE</span></sc-if>')
BAR = lambda h, extra="": '<div role="img" aria-label="XP {{xp}} of {{max}}" style="display:flex;gap:3px;height:%dpx;%s"><sc-for list="{{segs}}" as="s" hint-placeholder-count="25"><i class="sg {{s.cls}}"></i></sc-for></div>' % (h, extra)
BANNER = ('<sc-if value="{{showAmber}}" hint-placeholder-val="{{ false }}"><div class="bn a" role="status">' + svg("alert", 18) + '<span>XP AT RISK  ·  UP TO −{{riskXp}} XP IF TODAY IS FAILED</span></div></sc-if>'
          '<sc-if value="{{showRed}}" hint-placeholder-val="{{ false }}"><div class="bn r" role="alert">' + svg("alert", 18) + '<span>LEVEL DOWN RISK  ·  −{{riskXp}} XP  ·  LEVEL {{lowerLevel}}</span></div></sc-if>')
EMPTY = lambda pad: ('<sc-if value="{{none}}" hint-placeholder-val="{{ false }}"><div style="padding:%s;display:flex;flex-direction:column;align-items:center;text-align:center;gap:16px">'
    '<span style="color:#4676AB">' + lic("quests", 44, 1.25) + '</span>'
    '<h3 style="margin:0;font:700 20px/1.3 Orbitron,sans-serif;letter-spacing:.12em">NO DAILY QUESTS YET</h3>'
    '<p style="margin:0;max-width:420px;font:400 15px/22px \'Space Grotesk\',sans-serif;color:#8FB4DB">Daily quests are the habits you repeat every day. Create your first one to start earning XP.</p>'
    '<button class="lu-btn" style="margin-top:8px">New daily quest</button></div></sc-if>') % pad
PVSW = ('<div style="position:absolute;left:0;right:0;bottom:14px;display:flex;justify-content:center;align-items:center;gap:8px"><span class="cap" style="margin-right:6px">PREVIEW STATE (CANVAS ONLY)</span>'
        '<sc-for list="{{views}}" as="v" hint-placeholder-count="6"><button class="pv {{v.cls}}" onClick="{{v.pick}}">{{v.label}}</button></sc-for></div>')
TIME = '<span class="cap tm {{timeCls}}" style="display:flex;align-items:center;gap:8px">' + lic("clock", 16) + '{{timeLabel}}</span>'
LVLTXT = ('<sc-if value="{{notMaxed}}" hint-placeholder-val="{{ true }}"><span>{{toNext}} TO LEVEL {{nextLevel}}</span></sc-if><sc-if value="{{maxed}}" hint-placeholder-val="{{ false }}"><span style="color:#00D9FF">MAX LEVEL</span></sc-if>')

def shell(inner, cid, view):
    sc = '<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:rgba(2,8,23,.55);pointer-events:none"></div>'
    return ('<div style="position:relative;width:1440px;height:900px;overflow:hidden;background:#020817;font-family:\'Space Grotesk\',system-ui,sans-serif;color:#EAF4FF">%s%s%s%s%s%s</div>'
            % (hex_import(cid, 1440, 900, 'ox="0.5" oy="0.4"'), sc, topbar(), inner, PVSW, MUTE_BTN(40, 12)))

# ---------------------------------------------------------------- A · Hierarchy: Complete leads
def var_a(view):
    css = BASE_CSS + COMMON_CSS + EXTRA_CSS + (".qrow{display:flex;align-items:center;gap:20px;height:88px;padding:0 24px;background:rgba(11,35,64,.6);border:1px solid #2F8CFF47;margin-bottom:12px}"
          ".qn{font-size:20px!important;line-height:28px}.qx{font-size:20px!important}.hold{width:232px;height:56px;font-size:13px}.done{width:232px;height:56px}")
    player = T('<div style="padding:28px 24px;display:flex;flex-direction:column;align-items:center;text-align:center">@@av@@'
      '<h1 style="margin:16px 0 0;font:700 28px/1.1 Orbitron,sans-serif;letter-spacing:.1em">SUNG</h1>'
      '<div style="display:flex;align-items:center;gap:10px;margin-top:10px">@@rk@@<span style="font:600 13px/1 \'Space Grotesk\',sans-serif;letter-spacing:.18em;color:#8FB4DB">{{title}}</span></div>'
      '<div style="margin-top:22px;font:700 40px/1 Orbitron,sans-serif"><span class="cap" style="display:block;margin-bottom:6px">LEVEL</span>{{level}}</div>'
      '<div style="width:100%;margin-top:24px"><div style="display:flex;justify-content:space-between;margin-bottom:8px" class="cap"><span>{{xp}} / {{max}} XP</span></div>@@bar@@<div class="cap" style="margin-top:10px;text-align:right">@@lv@@</div></div></div>',
      av=avatar(96), rk=rank("{{rankL}}", 28), bar=BAR(12), lv=LVLTXT).replace('rank("{{rankL}}"', '')
    quests = T('<div style="padding:24px 28px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px"><span style="font:700 20px/1 Orbitron,sans-serif;letter-spacing:.14em">TODAY</span>@@time@@</div>@@bn@@'
      '<sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="qrow"><span class="rk">{{q.rank}}</span><span class="qn {{q.nameCls}}">{{q.name}}</span><span class="qx {{q.nameCls}}">{{q.xpLabel}}</span>@@h@@</div></sc-for></sc-if>@@em@@</div>',
      time=TIME, bn=BANNER, h=HOLD, em=EMPTY("40px 0"))
    inner = '<div class="fu">%s</div><div class="fu" style="animation-delay:.15s">%s</div>' % (WIN(80, 128, 340, 680, "PLAYER", player), WIN(460, 128, 900, 680, "DAILY QUESTS", quests))
    return css, shell(inner, "hx-hv1", view)

# ---------------------------------------------------------------- B · Signature: System status window
def var_b(view):
    css = BASE_CSS + COMMON_CSS + EXTRA_CSS + (".qrow{display:flex;align-items:center;gap:16px;height:76px;padding:0 20px;background:rgba(11,35,64,.5);border:1px solid #2F8CFF47;border-left:3px solid #00D9FF;margin-bottom:12px}"
          ".qrow.x{border-left-color:#2A4263}.st{display:flex;justify-content:space-between;align-items:baseline;height:48px;border-bottom:1px solid #1B3556}.st:last-of-type{border-bottom:0}"
          ".st b{font:700 18px/1 Orbitron,sans-serif;letter-spacing:.08em;color:#EAF4FF}.ex{position:absolute;font:700 13px/1 Orbitron,sans-serif;color:#00D9FF}")
    player = T('<div style="padding:28px 28px;display:flex;flex-direction:column;position:relative"><div style="display:flex;align-items:center;gap:20px">@@av@@<div><div class="cap">NAME</div><h1 style="margin:8px 0 0;font:700 30px/1 Orbitron,sans-serif;letter-spacing:.1em">SUNG</h1></div></div>'
      '<div style="margin-top:28px;border-top:1px solid #1B3556"><div class="st"><span class="cap" style="line-height:48px">RANK</span><span style="display:flex;align-items:center;gap:10px">@@rk@@<b style="font-size:15px">{{title}}</b></span></div>'
      '<div class="st"><span class="cap" style="line-height:48px">LEVEL</span><b style="line-height:48px;font-size:26px;text-shadow:0 0 24px rgba(0,217,255,.4)">{{level}}</b></div>'
      '<div class="st"><span class="cap" style="line-height:48px">XP</span><b style="line-height:48px">{{xp}} / {{max}}</b></div></div>'
      '<div style="margin-top:24px">@@bar@@<div class="cap" style="margin-top:10px;text-align:right">@@lv@@</div></div></div>', av=avatar(88), rk=rank("{{rankL}}", 30, True), bar=BAR(14), lv=LVLTXT)
    quests = T('<div class="scan"></div><div style="padding:24px 28px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px"><span style="font:700 14px/1 Orbitron,sans-serif;letter-spacing:.2em;color:#EAF4FF">[ ! ]  DAILY QUESTS HAVE ARRIVED</span>@@time@@</div>@@bn@@'
      '<sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="qrow {{q.nameCls}}"><span class="rk">{{q.rank}}</span><span class="qn {{q.nameCls}}">{{q.name}}</span><span class="qx {{q.nameCls}}">{{q.xpLabel}}</span>@@h@@</div></sc-for></sc-if>@@em@@'
      '<div class="cap" style="margin-top:8px;letter-spacing:.14em">FAILURE TO COMPLETE WILL APPLY A PENALTY AT DAY END.</div></div>', time=TIME, bn=BANNER, h=HOLD, em=EMPTY("32px 0"))
    inner = '<div class="fu">%s</div><div class="fu" style="animation-delay:.15s">%s</div>' % (WIN(80, 128, 400, 680, "PLAYER STATUS", player), WIN(520, 128, 840, 680, "SYSTEM  ·  DAILY QUESTS", quests))
    return css, shell(inner, "hx-hv2", view)

# ---------------------------------------------------------------- C · Craft: ruled table, tight rhythm
def var_c(view):
    css = BASE_CSS + COMMON_CSS + EXTRA_CSS + (".trow{display:grid;grid-template-columns:32px 1fr 96px 208px;align-items:center;column-gap:20px;height:72px;padding:0 4px;border-bottom:1px solid #1B3556}"
          ".th{display:grid;grid-template-columns:32px 1fr 96px 208px;column-gap:20px;height:32px;align-items:center;padding:0 4px;border-bottom:1px solid #2F8CFF47}.th span:nth-child(3){text-align:right}"
          ".qx{width:auto!important}.sg:nth-child(5n){margin-right:5px}")
    player = T('<div style="padding:24px"><div style="display:flex;align-items:center;gap:16px;padding-bottom:24px;border-bottom:1px solid #1B3556">@@av@@<div style="flex:1;min-width:0"><h1 style="margin:0;font:700 26px/1 Orbitron,sans-serif;letter-spacing:.1em">SUNG</h1>'
      '<div style="display:flex;align-items:center;gap:8px;margin-top:10px">@@rk@@<span style="font:600 12px/1 \'Space Grotesk\',sans-serif;letter-spacing:.18em;color:#8FB4DB">{{title}}</span></div></div></div>'
      '<div style="padding:24px 0;display:flex;align-items:baseline;justify-content:space-between"><span class="cap">LEVEL</span><span style="font:900 56px/1 Orbitron,sans-serif;text-shadow:0 0 36px rgba(0,217,255,.4)">{{level}}</span></div>'
      '<div style="display:flex;justify-content:space-between;margin-bottom:8px" class="cap"><span>XP</span><span><b style="color:#EAF4FF;font-weight:600">{{xp}}</b> / {{max}}</span></div>@@bar@@<div class="cap" style="margin-top:10px;text-align:right">@@lv@@</div></div>',
      av=avatar(64), rk=rank("{{rankL}}", 24), bar=BAR(12), lv=LVLTXT)
    quests = T('<div style="padding:24px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px"><span style="font:700 16px/1 Orbitron,sans-serif;letter-spacing:.16em">TODAY</span>@@time@@</div>@@bn@@'
      '<sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><div class="th cap"><span>RANK</span><span>QUEST</span><span>REWARD</span><span></span></div>'
      '<sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="trow"><span class="rk">{{q.rank}}</span><span class="qn {{q.nameCls}}">{{q.name}}</span><span class="qx {{q.nameCls}}" style="text-align:right">{{q.xpLabel}}</span>@@h@@</div></sc-for></sc-if>@@em@@</div>',
      time=TIME, bn=BANNER, h=HOLD, em=EMPTY("40px 0"))
    inner = '<div class="fu">%s</div><div class="fu" style="animation-delay:.15s">%s</div>' % (WIN(80, 128, 380, 680, "PLAYER", player), WIN(500, 128, 860, 680, "DAILY QUESTS", quests))
    return css, shell(inner, "hx-hv3", view)

BUILD = [("R-B-Hierarchy.dc.html", var_a, "A · Hierarchy", "Home · Hierarchy"),
         ("R-B-Signature.dc.html", var_b, "B · Signature", "Home · Signature"),
         ("R-B-Craft.dc.html", var_c, "C · Craft", "Home · Craft")]

def build():
    files = {}
    for fn, f, _, ttl in BUILD:
        css, body = f("default")
        files[fn] = doc(ttl, 1440, 900, css, body, T(LOGIC, VIEW="default"))
    return files

if __name__ == "__main__":
    files = build()
    for n, t in files.items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
    cp = os.path.join(OUT, "canvas.json")
    cv = json.load(open(cp, encoding="utf-8"))
    Y = 15300
    # Round A: mark the pick
    cv["boards"]["R-A-Window.dc.html"]["title"] = "B · Window · picked"
    for i, (fn, _, t, _) in enumerate(BUILD):
        cv["boards"][fn] = {"x": 1520 * i, "y": Y, "w": 1440, "h": 900, "title": t + " (try it: states at the bottom, hold a quest)", "is_interactive": True}
        if fn not in cv["order"]: cv["order"].insert(cv["order"].index("HexBg.dc.html"), fn)
    cv["boards"]["HexBg.dc.html"]["y"] = Y + 1280
    cv["notes"]["sh"]["y"] = Y + 1280 - 260
    cv["notes"]["rB"] = {"x": 0, "y": Y - 260, "text": "Round B · Home · variations of Window", "kind": "title1", "maxW": 4400}
    json.dump(cv, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
    print(len(cv["boards"]), "boards")
