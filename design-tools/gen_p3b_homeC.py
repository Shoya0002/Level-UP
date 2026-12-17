"""Phase 3b · Round C — Home · B Signature with critique fixes 1-7 and 9 (desktop, phone, reduced motion, phone states)."""
import json, os
from gen_r5 import *
from gen_p3b_home import lic, rank, avatar, topbar, COMMON_CSS, WIN, LOGO
from gen_p3b_homeB import T, EXTRA_CSS, BAR, BANNER, EMPTY, PVSW, LVLTXT

FIX_CSS = (
 ".lu-hold,.done{-webkit-touch-callout:none;-webkit-user-select:none;user-select:none}"
 "@keyframes shk{0%,100%{transform:translateX(0)}25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}.shk{animation:shk .3s ease-in-out}"
 ".scan.paused{animation-play-state:paused}"
 ".sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}"
 ".lu-quest{margin-bottom:12px}.st{display:flex;justify-content:space-between;align-items:baseline;height:48px;border-bottom:1px solid #1B3556}.st:last-of-type{border-bottom:0}.st b{font:700 18px/1 Orbitron,sans-serif;letter-spacing:.08em;color:#EAF4FF}"
 "@media (prefers-reduced-motion:reduce){.lu-hold.is-holding .lu-hold__fill{transition:width 1.2s steps(6,end)!important}.shk{animation:none}}"
)
PHONE_CSS = (".lu-quest.p{flex-direction:column;align-items:stretch;height:auto;min-height:0;gap:10px;padding:12px 14px;margin-bottom:8px}.lu-quest.p .lu-hold,.lu-quest.p .done{width:100%;height:44px}"
 ".lu-quest.p .lu-quest__name{font-size:15px;line-height:22px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.lu-quest.p .lu-quest__xp{width:auto;font-size:15px}.lu-quest.p .l1{display:flex;align-items:center;gap:12px}"
 ".ptile{display:flex;align-items:center;justify-content:center;flex:1;height:48px;border-radius:8px;border:1px solid transparent;color:#8FB4DB;text-decoration:none}.ptile.on{color:#00D9FF;background:rgba(0,217,255,.12);border-color:#00D9FF}.ptile:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}")
REDUCED_CSS = ".lu-hold.is-holding .lu-hold__fill{transition:width 1.2s steps(6,end)!important}.shk{animation:none!important}.scan{display:none}.fu,.dot{animation:none!important}"

LOGIC = """const QS = [
  { id: '1', name: 'Morning workout', rank: 'C', xp: 40 },
  { id: '2', name: 'Read 20 pages', rank: 'D', xp: 25 },
  { id: '3', name: 'Budget review', rank: 'D', xp: 25 },
  { id: '4', name: 'Inbox zero', rank: 'E', xp: 10 }
];
const V = {
  default: { label: 'DEFAULT', level: 14, rank: 'D', title: 'WARRIOR', xp: 340, max: 500, done: { '4': 1 }, time: '6H 12M', near: false },
  first:   { label: 'FIRST TIME', level: 1, rank: 'E', title: 'PEASANT', xp: 0, max: 100, none: true, time: '6H 12M', near: false },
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
      this.setState({ hold: id, shake: '' });
      clearTimeout(this._t);
      this._t = setTimeout(() => {
        const q = QS.find((x) => x.id === id);
        const e = Object.assign({}, (this.state && this.state.extra) || {}); e[id] = 1;
        this.setState({ extra: e, hold: '', live: q.name + ' complete, plus ' + q.xp + ' XP' });
      }, 1200);
    };
    const stop = () => {
      clearTimeout(this._t);
      const h = this.state && this.state.hold;
      if (h) { this.setState({ hold: '', shake: h }); clearTimeout(this._u); this._u = setTimeout(() => this.setState({ shake: '' }), 400); }
    };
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
    const cleared = !v.none && pend.length === 0;
    return {
      %s,
      level: v.level, rankL: v.rank, title: v.title, xp, max: v.max, toNext: v.max - xp, nextLevel: v.level + 1, lowerLevel: v.level - 1,
      xpText: v.maxed ? 'MAX' : xp + ' / ' + v.max,
      maxed: !!v.maxed, notMaxed: !v.maxed, none: !!v.none, hasQuests: !v.none,
      segs: Array.from({ length: 25 }, (_, i) => ({ cls: i < lit ? (i >= lit - rs && rs ? (down ? 'gr' : 'ga') : 'on') : '' })),
      showAmber: amber, showRed: down, tone, riskXp: risk,
      cleared, active: pend.length > 0, showPenalty: pend.length > 0,
      head: v.none ? '[ ! ]  NO DAILY QUESTS YET' : cleared ? '[ OK ]  DAILY QUESTS CLEARED' : '[ ! ]  DAILY QUESTS HAVE ARRIVED',
      timeLabel: v.none ? '' : cleared ? 'RESETS IN ' + v.time : v.time + ' LEFT  ·  ' + pend.length + ' REMAINING',
      timeCls: tone, scanCls: hold ? 'paused' : '', live: s.live || '',
      quests: list.map((q) => ({
        name: q.name, rank: q.rank, xpLabel: '+' + q.xp + ' XP',
        isDone: !!done[q.id], pending: !done[q.id], rowCls: done[q.id] ? 'is-done' : '', holdCls: hold === q.id ? 'is-holding' : '', nextCls: nextId === q.id ? 'is-next' : '', p: hold === q.id ? '100%%' : '0%%',
        holdText: hold === q.id ? 'KEEP HOLDING…' : 'HOLD TO COMPLETE', shake: (s.shake === q.id) ? 'shk' : '',
        down: () => start(q.id), up: stop, noMenu: (e) => e.preventDefault(),
        kdown: (e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); start(q.id); } }
      })),
      views: Object.keys(V).map((k) => ({ label: V[k].label, cls: k === view ? 'on' : '', pick: () => { clearTimeout(this._t); this.setState({ view: k, extra: {}, hold: '', live: '' }); } }))
    };
  }
}""" % (MUTE_JS, MUTE_VALS)

HOLD = ('<sc-if value="{{q.pending}}" hint-placeholder-val="{{ true }}"><button class="lu-hold {{q.holdCls}} {{q.nextCls}}" style="--p:{{q.p}}" aria-label="Hold to complete {{q.name}}" onPointerDown="{{q.down}}" onPointerUp="{{q.up}}" onPointerLeave="{{q.up}}" onContextMenu="{{q.noMenu}}" onKeyDown="{{q.kdown}}" onKeyUp="{{q.up}}">'
        '<span class="lu-hold__fill"></span><span class="lu-hold__label">{{q.holdText}}</span></button></sc-if>'
        '<sc-if value="{{q.isDone}}" hint-placeholder-val="{{ false }}"><span class="done">' + lic("check", 18, 2.25) + ' COMPLETE</span></sc-if>')
TIME = '<span class="cap tm {{timeCls}}" style="display:flex;align-items:center;gap:8px">' + lic("clock", 16) + '{{timeLabel}}</span>'
LIVE = '<div class="sr" role="status" aria-live="polite">{{live}}</div>'
PENALTY = '<sc-if value="{{showPenalty}}" hint-placeholder-val="{{ true }}"><div class="cap" style="margin-top:8px;letter-spacing:.14em">FAILURE TO COMPLETE WILL APPLY A PENALTY AT DAY END.</div></sc-if>'

def phone_bar():
    tiles = ""
    for k, lab in [("market", "Market"), ("stats", "Stats"), ("home", "Home"), ("quests", "Quests"), ("profile", "Profile")]:
        on = k == "home"
        tiles += '<a class="ptile%s" href="#" aria-label="%s"%s>%s</a>' % (" on" if on else "", lab, ' aria-current="page"' if on else "", lic(k, 24))
    return ('<header style="position:absolute;left:0;top:0;width:390px;height:104px;background:rgba(2,8,23,.86);border-bottom:1px solid #2F8CFF47">'
            '<div style="position:absolute;left:16px;top:8px">%s</div>'
            '<div style="position:absolute;right:68px;top:0;height:48px;display:flex;align-items:center;gap:8px;color:#EAF4FF" aria-label="Drachmae balance"><span style="color:#00D9FF;display:flex">%s</span><span style="font:700 16px/1 Orbitron,sans-serif;font-variant-numeric:tabular-nums">1,240</span></div>'
            '<nav aria-label="Main" style="position:absolute;left:8px;right:8px;top:48px;display:flex;gap:6px">%s</nav></header>') % (LOGO.replace('width="40" height="40"', 'width="32" height="32"'), lic("coins", 20), tiles)

def home(phone, view, strip, reduced, cid, ttl):
    W, H = (390, 844) if phone else (1440, 900)
    css = BASE_CSS + COMMON_CSS + EXTRA_CSS + FIX_CSS + (PHONE_CSS if phone else "") + (REDUCED_CSS if reduced else "")
    if phone:
        player = T('<div style="padding:16px;position:relative"><div style="display:flex;align-items:center;gap:14px">@@av@@<div style="flex:1;min-width:0"><h1 style="margin:0;font:700 22px/1 Orbitron,sans-serif;letter-spacing:.1em">SUNG</h1>'
          '<div style="display:flex;align-items:center;gap:8px;margin-top:8px">@@rk@@<span style="font:600 12px/1 \'Space Grotesk\',sans-serif;letter-spacing:.14em;color:#8FB4DB">{{title}}</span></div></div>'
          '<div style="text-align:right"><div class="cap">LEVEL</div><div style="font:900 32px/1 Orbitron,sans-serif;margin-top:6px;text-shadow:0 0 24px rgba(0,217,255,.4)">{{level}}</div></div></div>'
          '<div style="margin-top:14px">@@bar@@<div style="display:flex;justify-content:space-between;margin-top:8px" class="cap"><span>{{xpText}}</span>@@lv@@</div></div></div>',
          av=avatar(56), rk=rank("{{rankL}}", 22, True), bar=BAR(10), lv=LVLTXT)
        quests = ('<div style="position:absolute;left:0;right:0;top:44px;bottom:0;overflow-y:auto;padding:14px">'
          '<div class="scan" style="display:none"></div><div style="display:flex;flex-direction:column;gap:6px;margin-bottom:12px"><span style="font:700 12px/1.3 Orbitron,sans-serif;letter-spacing:.16em">{{head}}</span>' + TIME + '</div>' + BANNER +
          '<sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="lu-quest p {{q.rowCls}} {{q.shake}}"><div class="l1"><span class="lu-quest__rk">{{q.rank}}</span><span class="lu-quest__name">{{q.name}}</span><span class="lu-quest__xp">{{q.xpLabel}}</span></div>' + HOLD + '</div></sc-for></sc-if>' + EMPTY("16px 0") + '</div>')
        inner = (WIN(16, 116, 358, 168, "PLAYER STATUS", player) + WIN(16, 296, 358, 536, "SYSTEM  ·  DAILY QUESTS", quests))
        top = phone_bar(); mute = MUTE_BTN(8, 0)
        sc = '<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:rgba(2,8,23,.6);pointer-events:none"></div>'
    else:
        player = T('<div style="padding:28px 28px;display:flex;flex-direction:column;position:relative"><div style="display:flex;align-items:center;gap:20px">@@av@@<div><div class="cap">NAME</div><h1 style="margin:8px 0 0;font:700 30px/1 Orbitron,sans-serif;letter-spacing:.1em">SUNG</h1></div></div>'
          '<div style="margin-top:28px;border-top:1px solid #1B3556"><div class="st"><span class="cap" style="line-height:48px">RANK</span><span style="display:flex;align-items:center;gap:10px">@@rk@@<b style="font-size:15px">{{title}}</b></span></div>'
          '<div class="st"><span class="cap" style="line-height:48px">LEVEL</span><b style="line-height:48px;font-size:26px;text-shadow:0 0 24px rgba(0,217,255,.4)">{{level}}</b></div>'
          '<div class="st"><span class="cap" style="line-height:48px">XP</span><b style="line-height:48px">{{xpText}}</b></div></div>'
          '<div style="margin-top:24px">@@bar@@<div class="cap" style="margin-top:10px;text-align:right">@@lv@@</div></div></div>', av=avatar(88), rk=rank("{{rankL}}", 30, True), bar=BAR(14), lv=LVLTXT)
        quests = ('<div class="scan {{scanCls}}"></div><div style="padding:24px 28px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px"><span style="font:700 14px/1 Orbitron,sans-serif;letter-spacing:.2em;color:#EAF4FF">{{head}}</span>' + TIME + '</div>' + BANNER +
          '<sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="lu-quest {{q.rowCls}} {{q.shake}}"><span class="lu-quest__rk">{{q.rank}}</span><span class="lu-quest__name">{{q.name}}</span><span class="lu-quest__xp">{{q.xpLabel}}</span>' + HOLD + '</div></sc-for></sc-if>' + EMPTY("32px 0") + PENALTY + '</div>')
        inner = '<div class="fu">%s</div><div class="fu" style="animation-delay:.15s">%s</div>' % (WIN(80, 128, 400, 680, "PLAYER STATUS", player), WIN(520, 128, 840, 680, "SYSTEM  ·  DAILY QUESTS", quests))
        top = topbar(); mute = MUTE_BTN(40, 12)
        sc = '<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:rgba(2,8,23,.55);pointer-events:none"></div>'
    hexa = 'still="1" ox="0.5" oy="0.4"' if reduced else 'ox="0.5" oy="0.4"'
    body = ('<div style="position:relative;width:%dpx;height:%dpx;overflow:hidden;background:#020817;font-family:\'Space Grotesk\',system-ui,sans-serif;color:#EAF4FF">%s%s%s%s%s%s%s</div>'
            % (W, H, hex_import(cid, W, H, hexa), sc, top, inner, LIVE, PVSW if strip else "", mute))
    return doc(ttl, W, H, css, body, T(LOGIC, VIEW=view))

BOARDS = []  # (file, x, y, w, h, title, interactive)
def build():
    files, B = {}, []
    files["R-C-Desktop.dc.html"] = home(False, "default", True, False, "hx-c1", "Home · Desktop (fixed)")
    files["R-C-Phone.dc.html"] = home(True, "default", False, False, "hx-c2", "Home · Phone 390")
    files["R-C-Reduced.dc.html"] = home(False, "default", True, True, "hx-c3", "Home · Reduced motion")
    B += [("R-C-Desktop.dc.html", 0, 1440, 900, "Home · Desktop (fixed, try it)", True), ("R-C-Phone.dc.html", 1520, 390, 844, "Home · Phone 390 (try it)", True),
          ("R-C-Reduced.dc.html", 1990, 1440, 900, "Home · Reduced motion (try it)", True)]
    for i, (k, t) in enumerate([("first", "First time"), ("cleared", "All cleared"), ("amber", "XP at risk"), ("red", "Level down risk"), ("maxed", "Level 100")]):
        fn = "R-C-P-%s.dc.html" % k.capitalize()
        files[fn] = home(True, k, False, False, "hx-c%d" % (4 + i), "Home · Phone · " + t)
        B.append((fn, 470 * i, 390, 844, "Phone · " + t, False))
    return files, B

if __name__ == "__main__":
    files, B = build()
    for n, t in files.items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
    cp = os.path.join(OUT, "canvas.json")
    cv = json.load(open(cp, encoding="utf-8"))
    Y1, Y2 = 16580, 17860   # C row 1 (desktop, phone, reduced) and row 2 (phone states); shared background moves below
    cv["boards"]["R-B-Signature.dc.html"]["title"] = "B · Signature · picked (try it: states at the bottom, hold a quest)"
    for i, (fn, x, w, h, t, inter) in enumerate(B):
        y = Y1 if i < 3 else Y2
        cv["boards"][fn] = {"x": x, "y": y, "w": w, "h": h, "title": t}
        if inter: cv["boards"][fn]["is_interactive"] = True
        if fn not in cv["order"]: cv["order"].insert(cv["order"].index("HexBg.dc.html"), fn)
    cv["boards"]["HexBg.dc.html"]["y"] = Y2 + 1280
    cv["notes"]["sh"]["y"] = Y2 + 1280 - 260
    cv["notes"]["rC"] = {"x": 0, "y": Y1 - 260, "text": "Round C · Home · fixes applied (desktop, phone, reduced motion)", "kind": "title1", "maxW": 3430, "w": 240}
    cv["notes"]["rCs"] = {"x": 0, "y": Y2 - 260, "text": "Round C · Home · phone states", "kind": "title1", "maxW": 2300, "w": 240}
    cv["noteOrder"] = [k for k in cv.get("noteOrder", []) if k not in ("rC", "rCs")] + ["rC", "rCs"]
    json.dump(cv, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(len(cv["boards"]), "boards")
