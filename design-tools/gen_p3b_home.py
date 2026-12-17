"""Phase 3b · Round A — Home directions (desktop 1440x900). Run: python gen_p3b_home.py"""
import json, os
from gen_r5 import *

LUC = {
 "home": '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
 "market": '<path d="m2 7 4.41-4.41A2 2 0 0 1 7.83 2h8.34a2 2 0 0 1 1.42.59L22 7"/><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M15 22v-4a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v4"/><path d="M2 7h20"/>',
 "stats": '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
 "quests": '<path d="M15 12h-5"/><path d="M15 8h-5"/><path d="M19 17V5a2 2 0 0 0-2-2H4"/><path d="M8 21h12a2 2 0 0 0 2-2v-1a1 1 0 0 0-1-1H11a1 1 0 0 0-1 1v1a2 2 0 1 1-4 0V5a2 2 0 1 0-4 0v2a1 1 0 0 0 1 1h3"/>',
 "profile": '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
 "coins": '<circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="m16.71 13.88.7.71-2.82 2.82"/>',
 "check": '<path d="M20 6 9 17l-5-5"/>',
 "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
 "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
}
def lic(n, s=22, sw=1.75):
    return '<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % (s, s, sw, LUC[n])

def rank(letter, s=28, glow=False):
    f = "filter:drop-shadow(0 0 10px rgba(0,217,255,.55));" if glow else ""
    return ('<svg width="%d" height="%d" viewBox="0 0 24 24" style="flex:none;%s" role="img" aria-label="Rank %s"><polygon points="12,1.5 21.5,7 21.5,17 12,22.5 2.5,17 2.5,7" fill="#0B2340" stroke="#00D9FF" stroke-width="1.4"/>'
            '<text x="12" y="16" text-anchor="middle" font-family="Orbitron,sans-serif" font-weight="700" font-size="11" fill="#EAF4FF">%s</text></svg>') % (s, s, f, letter, letter)

def avatar(s):
    return ('<svg width="%d" height="%d" viewBox="0 0 24 24" style="flex:none" role="img" aria-label="Player avatar"><polygon points="12,1 22,6.5 22,17.5 12,23 2,17.5 2,6.5" fill="#0B2340" stroke="#2F8CFF" stroke-width=".8"/>'
            '<g transform="translate(6 5.5) scale(.5)" fill="none" stroke="#8FB4DB" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">%s</g></svg>') % (s, s, LUC["profile"])

LOGO = ('<svg width="40" height="40" viewBox="0 0 24 24" aria-label="Level Up" role="img"><polygon points="12,1.5 21.5,7 21.5,17 12,22.5 2.5,17 2.5,7" fill="none" stroke="#00D9FF" stroke-width="1.4"/>'
        '<path d="M8 13.5l4-4 4 4M8 17l4-4 4 4" fill="none" stroke="#EAF4FF" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

def topbar(active="home"):
    tiles = ""
    for k, lab in [("market", "MARKET"), ("stats", "STATS"), ("home", "HOME"), ("quests", "QUESTS"), ("profile", "PROFILE")]:
        on = k == active
        tiles += ('<a class="tile%s" href="#" aria-label="%s"%s>%s<span>%s</span></a>' % (" on" if on else "", lab.title(), ' aria-current="page"' if on else "", lic(k), lab))
    return ('<header style="position:absolute;left:0;top:0;width:1440px;height:72px;background:rgba(2,8,23,.82);border-bottom:1px solid #2F8CFF47">'
            '<div style="position:absolute;left:40px;top:16px">%s</div>'
            '<nav aria-label="Main" style="position:absolute;left:464px;top:8px;display:flex;gap:8px">%s</nav>'
            '<div style="position:absolute;right:112px;top:0;height:72px;display:flex;align-items:center;gap:10px;color:#EAF4FF" aria-label="Drachmae balance">'
            '<span style="color:#00D9FF;display:flex">%s</span><span style="font:700 18px/1 Orbitron,sans-serif;letter-spacing:.06em;font-variant-numeric:tabular-nums">1,240</span>'
            '<span style="font:500 12px/1 \'Space Grotesk\',sans-serif;letter-spacing:.14em;color:#8FB4DB">DRACHMAE</span></div>'
            '</header>') % (LOGO, tiles, lic("coins", 22))

COMMON_CSS = (
 ".tile{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;width:96px;height:56px;border-radius:8px;border:1px solid transparent;color:#8FB4DB;text-decoration:none;transition:color 200ms,background 200ms}"
 ".tile span{font:500 12px/1 'Space Grotesk',sans-serif;letter-spacing:.14em}.tile:hover{color:#EAF4FF;background:rgba(47,140,255,.1)}"
 ".tile.on{color:#00D9FF;background:rgba(0,217,255,.12);border-color:#00D9FF}.tile:focus-visible,.hold:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
 ".sg{flex:1;height:100%;background:#0B2340;border:1px solid #2A4263;box-sizing:border-box}.sg.on{background:#00D9FF;border-color:#00D9FF}"
 ".hold{position:relative;overflow:hidden;width:208px;height:48px;padding:0;background:#061426;border:1px solid #00D9FF;color:#00D9FF;font:600 12px/1 'Space Grotesk',sans-serif;letter-spacing:.16em;cursor:pointer;touch-action:none;user-select:none;-webkit-user-select:none}"
 ".hold .hf{position:absolute;left:0;top:0;bottom:0;width:0;background:rgba(0,217,255,.32);transition:width .25s ease-out}.hold.on .hf{width:100%;transition:width 1.2s linear}.hold .ht{position:relative}"
 ".hold:hover{background:rgba(0,217,255,.1)}"
 ".done{display:inline-flex;align-items:center;gap:8px;height:48px;width:208px;justify-content:center;color:#34D399;font:600 12px/1 'Space Grotesk',sans-serif;letter-spacing:.16em}"
 ".rk{display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border:1px solid #4676AB;color:#EAF4FF;font:700 14px/1 Orbitron,sans-serif;flex:none}"
 ".qn{flex:1;min-width:0;font:600 17px/24px 'Space Grotesk',sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#EAF4FF}.qn.d{color:#8FB4DB;text-decoration:line-through;text-decoration-color:#4676AB}"
 ".qx{width:92px;text-align:right;font:700 16px/1 Orbitron,sans-serif;letter-spacing:.06em;color:#EAF4FF;font-variant-numeric:tabular-nums}.qx.d{color:#8FB4DB}"
 ".cap{font:500 12px/1 'Space Grotesk',sans-serif;letter-spacing:.2em;color:#8FB4DB}"
 "@media (prefers-reduced-motion:reduce){.hold .hf{transition:none!important}}"
)

LOGIC = """const BASE = 340, MAX = 500, LEVEL = 14;
const Q = [
  { id: '1', name: 'Morning workout', rank: 'C', xp: 40 },
  { id: '2', name: 'Read 20 pages', rank: 'D', xp: 25 },
  { id: '3', name: 'Budget review', rank: 'D', xp: 25 },
  { id: '4', name: 'Inbox zero', rank: 'E', xp: 10 }
];
class Component extends DCLogic {
  renderVals() {
    %s
    const s = this.state || {};
    const done = s.done || { '4': true };
    const hold = s.hold || '';
    const start = (id) => {
      this.setState({ hold: id });
      clearTimeout(this._t);
      this._t = setTimeout(() => {
        const d = Object.assign({}, (this.state && this.state.done) || { '4': true }); d[id] = true;
        this.setState({ done: d, hold: '' });
      }, 1200);
    };
    const stop = () => { clearTimeout(this._t); if (this.state && this.state.hold) this.setState({ hold: '' }); };
    let xp = BASE; Q.forEach((q) => { if (done[q.id] && q.id !== '4') xp += q.xp; });
    xp = Math.min(xp, MAX);
    const lit = Math.round(xp / MAX * 25);
    const left = Q.filter((q) => !done[q.id]).length;
    return {
      %s,
      xp, max: MAX, toNext: MAX - xp, level: LEVEL, nextLevel: LEVEL + 1,
      segs: Array.from({ length: 25 }, (_, i) => ({ cls: i < lit ? 'on' : '' })),
      cleared: left === 0, notCleared: left > 0,
      timeLabel: left === 0 ? 'DAILY QUESTS CLEARED' : '6H 12M LEFT  ·  ' + left + ' REMAINING',
      quests: Q.map((q) => ({
        name: q.name, rank: q.rank, xpLabel: '+' + q.xp + ' XP',
        isDone: !!done[q.id], pending: !done[q.id], nameCls: done[q.id] ? 'd' : '', holdCls: hold === q.id ? 'on' : '',
        down: () => start(q.id), up: stop,
        kdown: (e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); start(q.id); } }
      }))
    };
  }
}""" % (MUTE_JS, MUTE_VALS)

HOLDBTN = ('<sc-if value="{{q.pending}}" hint-placeholder-val="{{ true }}"><button class="hold {{q.holdCls}}" aria-label="Hold to complete {{q.name}}" onPointerDown="{{q.down}}" onPointerUp="{{q.up}}" onPointerLeave="{{q.up}}" onKeyDown="{{q.kdown}}" onKeyUp="{{q.up}}">'
           '<span class="hf"></span><span class="ht">HOLD TO COMPLETE</span></button></sc-if>'
           '<sc-if value="{{q.isDone}}" hint-placeholder-val="{{ false }}"><span class="done">%s COMPLETE</span></sc-if>') % lic("check", 18, 2.25)
BAR = lambda h: '<div role="img" aria-label="XP {{xp}} of {{max}}" style="display:flex;gap:3px;height:%dpx"><sc-for list="{{segs}}" as="s" hint-placeholder-count="25"><i class="sg {{s.cls}}"></i></sc-for></div>' % h

def shell(inner, cid, ox="0.8"):
    return ('<div style="position:relative;width:1440px;height:900px;overflow:hidden;background:#020817;font-family:\'Space Grotesk\',system-ui,sans-serif;color:#EAF4FF">%s%s%s%s%s</div>'
            % (hex_import(cid, 1440, 900, 'ox="%s" oy="0.4"' % ox), "%SCRIM%", topbar(), inner, MUTE_BTN(40, 12)))

# ---------------------------------------------------------------- A · Console
def home_a():
    css = BASE_CSS + COMMON_CSS + ".row{display:flex;align-items:center;gap:20px;height:72px;border-bottom:1px solid #2F8CFF47}.row:first-child{border-top:1px solid #2F8CFF47}"
    inner = ('<main style="position:absolute;left:140px;top:112px;width:880px">'
      '<div class="fu cap" style="display:flex;align-items:center;gap:12px"><i class="dot" style="width:8px;height:8px;border-radius:50%%;background:#00D9FF;display:block"></i>ONLINE  //  PLAYER  //  SYSTEM v0.1</div>'
      '<div class="fu" style="display:flex;align-items:center;gap:24px;margin-top:28px;animation-delay:.1s">%s'
      '<div><h1 style="margin:0;font:700 44px/1.1 Orbitron,sans-serif;letter-spacing:.08em;color:#EAF4FF;text-shadow:0 0 28px rgba(0,217,255,.35)">SUNG</h1>'
      '<div style="display:flex;align-items:center;gap:12px;margin-top:10px">%s<span style="font:600 14px/1 \'Space Grotesk\',sans-serif;letter-spacing:.2em;color:#8FB4DB">LV {{level}}  ·  WARRIOR</span></div></div></div>'
      '<div class="fu" style="margin-top:32px;animation-delay:.2s"><div style="display:flex;justify-content:space-between;margin-bottom:10px" class="cap"><span>XP</span><span><b style="color:#EAF4FF;font-weight:600">{{xp}}</b> / {{max}}  ·  {{toNext}} TO LEVEL {{nextLevel}}</span></div>%s</div>'
      '<div class="fu" style="display:flex;justify-content:space-between;align-items:baseline;margin-top:44px;animation-delay:.3s"><h2 style="margin:0;font:700 16px/1 Orbitron,sans-serif;letter-spacing:.14em;color:#EAF4FF">&gt; DAILY QUESTS</h2>'
      '<span class="cap" style="display:flex;align-items:center;gap:8px">%s{{timeLabel}}</span></div>'
      '<div class="fu" style="margin-top:16px;animation-delay:.4s"><sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="row"><span class="rk">{{q.rank}}</span><span class="qn {{q.nameCls}}">{{q.name}}</span><span class="qx {{q.nameCls}}">{{q.xpLabel}}</span>%s</div></sc-for></div>'
      '</main>') % (avatar(88), rank("D", 32), BAR(14), lic("clock", 16), HOLDBTN)
    return css, shell(inner, "hx-ha").replace("%SCRIM%", scrim(False))

# ---------------------------------------------------------------- B · Window
WIN = lambda x, y, w, h, title, body: (
    '<section style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;clip-path:polygon(0 0,calc(100%% - 18px) 0,100%% 18px,100%% 100%%,18px 100%%,0 calc(100%% - 18px));background:#2F8CFF72">'
    '<div style="position:absolute;inset:1px;clip-path:polygon(0 0,calc(100%% - 17px) 0,100%% 17px,100%% 100%%,17px 100%%,0 calc(100%% - 17px));background:rgba(6,20,38,.9)">'
    '<div style="height:44px;display:flex;align-items:center;justify-content:space-between;padding:0 24px;border-bottom:1px solid #2F8CFF47;background:rgba(11,35,64,.75)"><span style="font:700 13px/1 Orbitron,sans-serif;letter-spacing:.18em;color:#00D9FF">[ %s ]</span><span style="display:flex;gap:6px"><i style="width:6px;height:6px;background:#00D9FF;display:block"></i><i style="width:6px;height:6px;background:#2F8CFF;display:block"></i><i style="width:6px;height:6px;background:#4676AB;display:block"></i></span></div>'
    '%s</div></section>') % (x, y, w, h, title, body)

def home_b():
    css = BASE_CSS + COMMON_CSS + ".qrow{display:flex;align-items:center;gap:16px;height:80px;padding:0 20px;background:rgba(11,35,64,.6);border:1px solid #2F8CFF47;margin-bottom:12px}"
    player = ('<div style="padding:32px 28px;display:flex;flex-direction:column;align-items:center;text-align:center">%s'
      '<h1 style="margin:20px 0 0;font:700 36px/1.1 Orbitron,sans-serif;letter-spacing:.1em;color:#EAF4FF">SUNG</h1>'
      '<div style="display:flex;align-items:center;gap:12px;margin-top:12px">%s<span style="font:600 14px/1 \'Space Grotesk\',sans-serif;letter-spacing:.2em;color:#8FB4DB">WARRIOR</span></div>'
      '<div style="margin-top:28px;font:700 56px/1 Orbitron,sans-serif;color:#EAF4FF;text-shadow:0 0 30px rgba(0,217,255,.4)"><span class="cap" style="display:block;margin-bottom:8px">LEVEL</span>{{level}}</div>'
      '<div style="width:100%%;margin-top:32px"><div style="display:flex;justify-content:space-between;margin-bottom:10px" class="cap"><span>XP</span><span><b style="color:#EAF4FF;font-weight:600">{{xp}}</b> / {{max}}</span></div>%s'
      '<div class="cap" style="margin-top:12px;text-align:right">{{toNext}} TO LEVEL {{nextLevel}}</div></div></div>') % (avatar(140), rank("D", 32), BAR(14))
    quests = ('<div style="padding:24px 28px"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px"><span style="font:700 16px/1 Orbitron,sans-serif;letter-spacing:.14em">TODAY</span>'
      '<span class="cap" style="display:flex;align-items:center;gap:8px">%s{{timeLabel}}</span></div>'
      '<sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="qrow"><span class="rk">{{q.rank}}</span><span class="qn {{q.nameCls}}">{{q.name}}</span><span class="qx {{q.nameCls}}">{{q.xpLabel}}</span>%s</div></sc-for></div>') % (lic("clock", 16), HOLDBTN)
    inner = ('<div class="fu">%s</div><div class="fu" style="animation-delay:.15s">%s</div>' %
             (WIN(80, 128, 400, 680, "PLAYER", player), WIN(520, 128, 840, 680, "DAILY QUESTS", quests)))
    return css, shell(inner, "hx-hb", "0.5").replace("%SCRIM%", '<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:rgba(2,8,23,.55);pointer-events:none"></div>')

# ---------------------------------------------------------------- C · Calm
def home_c():
    css = BASE_CSS + COMMON_CSS + ".crow{display:flex;align-items:center;gap:20px;height:64px;border-bottom:1px solid #1B3556}.crow:last-child{border-bottom:0}"
    inner = ('<main style="position:absolute;left:360px;top:96px;width:720px;display:flex;flex-direction:column;align-items:center">'
      '<div class="fu">%s</div>'
      '<div class="fu" style="margin-top:20px;text-align:center;animation-delay:.1s"><div class="cap">LEVEL</div><div style="font:900 84px/1 Orbitron,sans-serif;color:#EAF4FF;text-shadow:0 0 44px rgba(0,217,255,.45);margin-top:10px">{{level}}</div>'
      '<h1 style="margin:14px 0 0;font:600 18px/1 \'Space Grotesk\',sans-serif;letter-spacing:.3em;color:#8FB4DB;padding-left:.3em">SUNG  ·  WARRIOR</h1></div>'
      '<div class="fu" style="width:100%%;margin-top:28px;animation-delay:.2s">%s<div style="display:flex;justify-content:space-between;margin-top:10px" class="cap"><span>{{xp}} / {{max}} XP</span><span>{{toNext}} TO LEVEL {{nextLevel}}</span></div></div>'
      '<div class="fu" style="width:100%%;margin-top:40px;animation-delay:.3s"><div style="display:flex;justify-content:space-between;align-items:baseline"><span class="cap" style="color:#EAF4FF;letter-spacing:.24em">TODAY</span>'
      '<span class="cap" style="display:flex;align-items:center;gap:8px">%s{{timeLabel}}</span></div>'
      '<div style="margin-top:12px;border-top:1px solid #1B3556"><sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="crow"><span class="rk" style="border-color:#2A4263">{{q.rank}}</span><span class="qn {{q.nameCls}}" style="font-size:16px">{{q.name}}</span><span class="qx {{q.nameCls}}">{{q.xpLabel}}</span>%s</div></sc-for></div></div>'
      '</main>') % (rank("D", 72, True), BAR(10), lic("clock", 16), HOLDBTN)
    return css, shell(inner, "hx-hc", "0.5").replace("%SCRIM%", '<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:radial-gradient(ellipse at 50% 45%,rgba(2,8,23,.9) 0%,rgba(2,8,23,.78) 38%,rgba(2,8,23,.3) 75%);pointer-events:none"></div>')

BUILD = [("R-A-Console.dc.html", home_a, "A · Console", "Home · Console"),
         ("R-A-Window.dc.html", home_b, "B · Window", "Home · Window"),
         ("R-A-Calm.dc.html", home_c, "C · Calm", "Home · Calm")]

def build():
    files = {}
    for fn, f, _, ttl in BUILD:
        css, body = f()
        files[fn] = doc(ttl, 1440, 900, css, body, LOGIC)
    return files

if __name__ == "__main__":
    files = build()
    for n, t in files.items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
    cp = os.path.join(OUT, "canvas.json")
    cv = json.load(open(cp, encoding="utf-8"))
    Y = 14020  # new row sits where the shared background used to be; the background moves down
    for i, (fn, _, t, _) in enumerate(BUILD):
        cv["boards"][fn] = {"x": 1520 * i, "y": Y, "w": 1440, "h": 900, "title": t + " (try it: hold a quest)", "is_interactive": True}
        if fn not in cv["order"]: cv["order"].insert(cv["order"].index("HexBg.dc.html"), fn)
    cv["boards"]["HexBg.dc.html"]["y"] = Y + 1280
    cv["notes"]["sh"]["y"] = Y + 1280 - 260
    cv["notes"]["rA"] = {"x": 0, "y": Y - 260, "text": "Round A · Home · three directions", "kind": "title1", "maxW": 4400}
    json.dump(cv, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
    print(len(cv["boards"]), "boards")
