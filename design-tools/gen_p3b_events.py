"""Phase 3b · Round E.8 — event overlays (8), desktop + phone, live loops driven by one timeline value `t` (seconds).
Quest complete · Level up · Level down · Rank up · Rank down · Chest reveal · Potion purchase · Potion use."""
import os, json
from gen_p3b_app import *
from gen_p3b_home import LUC
from gen_p3b_stats import rank_if

LUC["flask"] = LUC.get("flask", '<path d="M10 2v7.5L4.5 19a2 2 0 0 0 1.7 3h11.6a2 2 0 0 0 1.7-3L14 9.5V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/>')
LUC["coins"] = LUC.get("coins", '<circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="m16.71 13.88.7.71-2.82 2.82"/>')
LUC["check"] = LUC.get("check", '<path d="M20 6 9 17l-5-5"/>')

ELOGIC = """const DUR = @@DUR@@;
const HOLD = 2.4;
const P = @@P@@;
const PTS = [[12, 1.5], [21.5, 7], [21.5, 17], [12, 22.5], [2.5, 17], [2.5, 7]];
class Component extends DCLogic {
  componentDidMount() {
    this._start = Date.now();
    const rm = typeof window !== 'undefined' && window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (rm && (this.state || {}).motion === undefined) this.setState({ motion: 'reduced' });
    this._timer = setInterval(() => {
      const tt = (Date.now() - this._start) / 1000;
      if (tt > DUR + HOLD) { this._start = Date.now(); }
      this.setState({ t: Math.min(tt, DUR + HOLD) });
    }, 33);
  }
  componentWillUnmount() { clearInterval(this._timer); }
  renderVals() {
    @@MJ@@
    const s = this.state || {};
    const reduced = (s.motion !== undefined ? s.motion : P.motion) === 'reduced';
    const t = reduced ? DUR : (s.t !== undefined ? s.t : (P.t !== undefined ? P.t : 0));
    const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
    const seg = (a, b) => clamp((t - a) / (b - a), 0, 1);
    const ease = (p) => 1 - Math.pow(1 - p, 3);
    const num = (n) => Math.round(n).toLocaleString('en-US');
    const st = (o) => Object.keys(o).map((k) => k + ':' + o[k]).join(';');
    const replay = () => { this._start = Date.now(); this.setState({ t: 0 }); };
    @@COMPUTE@@
    return Object.assign({
      @@MV@@,
      sCont: st({ opacity: ease(seg(@@CONT@@, @@CONT@@ + 0.4)) }), cont: replay,
      views: [
        { label: 'REPLAY', cls: '', pick: replay },
        { label: 'MOTION: NORMAL', cls: reduced ? '' : 'on', pick: () => { this._start = Date.now(); this.setState({ motion: 'normal', t: 0 }); } },
        { label: 'MOTION: REDUCED', cls: reduced ? 'on' : '', pick: () => this.setState({ motion: 'reduced' }) }
      ]
    }, o);
  }
}"""

def sz(phone, d, p):
    return p if phone else d

ECSS = APP_CSS + (
 ".ev{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}"
 ".evbtn{height:50px;padding:0 36px;font:700 14px/1 'Space Grotesk',sans-serif;letter-spacing:.14em;text-transform:uppercase;background:#00D9FF;color:#020817;border:1px solid #00D9FF;cursor:pointer}.evbtn:hover{background:#5CE8FF}.evbtn:focus-visible{outline:2px solid #EAF4FF;outline-offset:3px}"
 ".big{font-family:Orbitron,sans-serif;font-weight:900;line-height:1}.lab{font:700 13px/18px Orbitron,sans-serif;letter-spacing:.3em;color:#8FB4DB;text-transform:uppercase}"
 ".cue{position:absolute;left:0;right:0;bottom:58px;text-align:center;font:500 12px/16px 'Space Grotesk',sans-serif;letter-spacing:.12em;color:#8FB4DB;padding:0 24px}"
 ".rw{display:flex;align-items:center;justify-content:space-between;min-height:64px;border-bottom:1px solid #1B3556}.rw:last-of-type{border-bottom:0}"
 "")

def cont(label="Continue"):
    return '<button class="evbtn" style="{{sCont}}" onClick="{{cont}}">%s</button>' % label

def win(title, body, w, hero=True):
    return ('<section class="lu-window%s" style="width:%dpx;height:auto"><div class="lu-window__in" style="height:auto"><div class="lu-window__bar"><span>[ %s ]</span></div><div>%s</div></div></section>'
            % (" lu-window--hero" if hero else "", w, title, body))

# ---------------------------------------------------------------- 1 quest complete
def quest_complete(ph):
    w = sz(ph, 560, 342); pad = sz(ph, 28, 18); fs = sz(ph, 40, 30)
    body = ('<div style="padding:%dpx">' % pad +
            '<div style="display:flex;align-items:center;gap:16px"><div style="flex:none">' + rk("C", sz(ph, 56, 44)) + '</div><div style="flex:1;text-align:left"><div style="font:700 %dpx/1.2 Orbitron,sans-serif;letter-spacing:.1em">MORNING WORKOUT</div><div class="cap" style="margin-top:6px">DAILY QUEST · HEALTH</div></div>' % sz(ph, 18, 14) +
            '<span style="display:flex;color:#34D399;{{sCheck}}">' + lic("check", sz(ph, 40, 32), 2.5) + '</span></div>'
            '<div class="rw" style="margin-top:20px;{{sXp}}"><span class="cap">XP</span><b class="big" style="font-size:%dpx;color:#EAF4FF;text-shadow:0 0 28px rgba(0,217,255,.45)">{{xpG}}</b></div>' % fs +
            '<div class="rw" style="{{sDr}}"><span class="cap">DRACHMAE</span><span style="display:flex;align-items:center;gap:10px"><span style="color:#00D9FF;display:flex">' + lic("coins", sz(ph, 28, 22)) + '</span><b class="big" style="font-size:%dpx">{{drG}}</b></span></div>' % fs +
            '<div style="margin-top:20px;{{sBar}}"><div class="lu-xp" role="img" aria-label="XP progress"><sc-for list="{{segs}}" as="s" hint-placeholder-count="25"><i class="{{s.cls}}"></i></sc-for></div><div class="lu-xp__meta"><span><b>{{xpNow}}</b> XP</span><span>{{toNext}}</span></div></div></div>')
    markup = '<div class="ev" style="gap:%dpx">' % sz(ph, 32, 24) + win("QUEST COMPLETE", body, w) + cont() + '</div>'
    compute = """const xpG = Math.round(40 * ease(seg(0.6, 1.6))), drG = Math.round(12 * ease(seg(1.0, 2.0)));
    const xpNow = 340 + Math.round(40 * ease(seg(1.0, 2.0))); const lit = Math.round(xpNow / 500 * 25);
    const o = { xpG: '+' + xpG, drG: '+' + drG, xpNow: xpNow + ' / 500', toNext: (500 - xpNow) + ' TO LEVEL 15', segs: Array.from({ length: 25 }, (_, i) => ({ cls: i < lit ? 'on' : '' })),
      sCheck: st({ opacity: ease(seg(0.1, 0.5)), transform: 'scale(' + (0.6 + 0.4 * ease(seg(0.1, 0.5))) + ')' }), sXp: st({ opacity: ease(seg(0.5, 0.8)) }), sDr: st({ opacity: ease(seg(0.9, 1.2)) }), sBar: st({ opacity: ease(seg(0.9, 1.2)) }) };"""
    return markup, compute, 4.2, 2.6, "SOUND CUES: soft chime on open · tick for each count step · confirm tone when the numbers stop", "rgba(2,8,23,.7)"

# ---------------------------------------------------------------- 2/3 level up / down
def level(ph, down):
    col = "#FF6B6B" if down else "#00D9FF"
    glow = "rgba(255,107,107,.5)" if down else "rgba(0,217,255,.5)"
    nh = sz(ph, 200, 130); fs = sz(ph, 190, 124)
    title = "LEVEL DOWN" if down else "LEVEL UP"
    sub = ('<div style="font:600 %dpx/22px \'Space Grotesk\',sans-serif;letter-spacing:.12em;color:#C5DAF0;max-width:%dpx">YOU LOST <b style="color:#FF6B6B">60 XP</b>. FINISH TODAY\'S QUESTS TO CLIMB BACK.</div>' % (sz(ph, 16, 14), sz(ph, 520, 300)) if down else
           '<div style="font:600 %dpx/22px \'Space Grotesk\',sans-serif;letter-spacing:.12em;color:#C5DAF0">NEXT LEVEL AT <b style="color:#EAF4FF">520 XP</b></div>' % sz(ph, 16, 14))
    markup = ('<div class="ev" style="gap:%dpx;{{sShake}}"><div class="lab" style="color:%s;font-size:%dpx;{{sTitle}}">%s</div>' % (sz(ph, 18, 12), col, sz(ph, 22, 17), title) +
              '<div style="position:relative;width:%dpx;height:%dpx"><div style="position:absolute;left:50%%;top:50%%;width:%dpx;height:%dpx;margin:-%dpx 0 0 -%dpx;border:2px solid %s;border-radius:50%%;{{sRing}}"></div>' % (sz(ph, 420, 300), nh, sz(ph, 200, 140), sz(ph, 200, 140), sz(ph, 100, 70), sz(ph, 100, 70), col) +
              '<div style="position:absolute;inset:-60px;background:radial-gradient(circle,%s 0%%,rgba(0,0,0,0) 62%%);{{sGlow}}"></div>' % glow +
              '<div class="big" style="position:absolute;left:0;right:0;top:0;height:%dpx;overflow:hidden"><div style="position:absolute;left:0;right:0;top:0;font-size:%dpx;line-height:%dpx;color:%s;text-shadow:0 0 36px %s;{{sOld}}">{{oldNum}}</div><div style="position:absolute;left:0;right:0;top:0;font-size:%dpx;line-height:%dpx;color:%s;text-shadow:0 0 36px %s;{{sNew}}">{{newNum}}</div></div></div>'
              % (nh, fs, nh, "#EAF4FF" if not down else "#FF6B6B", glow, fs, nh, "#EAF4FF" if not down else "#FF6B6B", glow) +
              '<div style="{{sSub}}">' + sub + '</div>' + cont() + '</div>')
    d = -1 if down else 1
    compute = ("""const pN = ease(seg(1.0, 1.7)); const H = %d; const dir = %d;
    const pr = seg(1.0, 2.2); const shake = %s ? Math.sin(t * 90) * 7 * (1 - seg(1.0, 1.5)) * (t > 1.0 ? 1 : 0) : 0;
    const o = { oldNum: '%s', newNum: '%s', sOld: st({ transform: 'translateY(' + (-dir * pN * H) + 'px)', opacity: 1 - pN }), sNew: st({ transform: 'translateY(' + (dir * (1 - pN) * H) + 'px)', opacity: pN }),
      sRing: st({ transform: 'scale(' + (0.3 + 2.4 * pr) + ')', opacity: t > 1.0 ? 1 - pr : 0 }), sGlow: st({ opacity: 0.55 * ease(seg(1.2, 1.9)) }), sTitle: st({ opacity: ease(seg(0.1, 0.6)) }),
      sSub: st({ opacity: ease(seg(1.9, 2.4)) }), sShake: reduced ? '' : st({ transform: 'translateX(' + shake + 'px)' }) };"""
               % (nh, d, "true" if down else "false", "15" if down else "14", "14" if down else "15"))
    cues = ("SOUND CUES: low descending tone · dull thud as the number drops" if down else "SOUND CUES: rising tone while the number rolls · bright hit as it lands")
    return markup, compute, 3.4, 2.9, cues, ("rgba(10,2,4,.84)" if down else "rgba(2,8,23,.78)")

# ---------------------------------------------------------------- 4/5 rank up / down (own design: edges of the badge)
def rank_ev(ph, down):
    S = sz(ph, 340, 260)
    col = "#FF6B6B" if down else "#00D9FF"
    title = "RANK DOWN" if down else "RANK UP"
    rname = "WARRIOR" if down else "KNIGHT"; rl = "D" if down else "C"; ol = "C" if down else "D"
    before = 3 if down else 2; after = 2 if down else 3
    svgm = ('<svg width="%d" height="%d" viewBox="0 0 24 24" role="img" aria-label="Rank badge" style="overflow:visible;{{sHex}}">' % (S, S) +
            '<polygon points="12,1.5 21.5,7 21.5,17 12,22.5 2.5,17 2.5,7" fill="#0B2340" stroke="#2A4263" stroke-width=".5"/>'
            '<sc-for list="{{edges}}" as="e" hint-placeholder-count="2"><line x1="{{e.x1}}" y1="{{e.y1}}" x2="{{e.x2}}" y2="{{e.y2}}" stroke="#00D9FF" stroke-width=".7" stroke-linecap="round"/></sc-for>'
            '<line x1="{{ne.x1}}" y1="{{ne.y1}}" x2="{{ne.x2}}" y2="{{ne.y2}}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="{{ne.off}}" opacity="{{ne.op}}" stroke="{{ne.col}}" stroke-width=".7" stroke-linecap="round"/>'
            '<polyline points="{{crack}}" fill="none" stroke="#FF6B6B" stroke-width=".35" stroke-linejoin="round" style="{{sCrack}}"/>'
            '<text x="12" y="14.6" text-anchor="middle" style="font:700 7px Orbitron,sans-serif;fill:#EAF4FF;{{sOldL}}">%s</text>' % ol +
            '<text x="12" y="14.6" text-anchor="middle" style="font:700 7px Orbitron,sans-serif;fill:%s;{{sNewL}}">%s</text></svg>' % ("#EAF4FF", rl))
    markup = ('<div class="ev" style="gap:%dpx;{{sShake}}"><div class="lab" style="color:%s;font-size:%dpx;{{sTitle}}">%s</div>' % (sz(ph, 22, 14), col, sz(ph, 22, 17), title) +
              '<div style="position:relative;width:%dpx;height:%dpx;display:flex;align-items:center;justify-content:center"><div style="position:absolute;inset:-70px;background:radial-gradient(circle,%s 0%%,rgba(0,0,0,0) 60%%);{{sGlow}}"></div>' % (S, S, "rgba(255,107,107,.28)" if down else "rgba(0,217,255,.4)") +
              '<svg width="%d" height="%d" viewBox="0 0 24 24" aria-hidden="true" style="position:absolute;left:0;top:0;overflow:visible;{{sPulse}}"><polygon points="12,1.5 21.5,7 21.5,17 12,22.5 2.5,17 2.5,7" fill="none" stroke="%s" stroke-width=".3"/></svg>' % (S, S, col) + svgm + '</div>'
              '<div style="{{sName}}"><div class="big" style="font-size:%dpx;letter-spacing:{{lsp}};padding-left:{{lsp}};color:%s;text-shadow:0 0 30px %s">%s</div><div class="cap" style="margin-top:10px;letter-spacing:.2em">RANK %s</div></div>' % (sz(ph, 48, 32), "#EAF4FF" if not down else "#C5DAF0", "rgba(0,217,255,.4)" if not down else "rgba(255,107,107,.35)", rname, rl) +
              cont() + '</div>')
    compute = ("""const down = %s; const before = %d, after = %d;
    const edge = (i) => ({ x1: PTS[i][0], y1: PTS[i][1], x2: PTS[(i + 1) %% 6][0], y2: PTS[(i + 1) %% 6][1] });
    const ni = 2; const ee = edge(ni);
    const lit = []; for (let k = 0; k < 2; k++) lit.push(edge(k));
    const pD = ease(seg(0.9, 1.9)); const ps = seg(2.0, 2.6); const pl = ease(seg(2.0, 2.5));
    let off = 0, ncol = '#00D9FF', op = 1;
    if (!down) { off = 1 - pD; ncol = seg(0.9, 1.9) < 1 ? '#EAF4FF' : '#00D9FF'; }
    else { ncol = t > 1.2 ? '#FF6B6B' : '#00D9FF'; op = t < 0.9 ? 1 : (t < 1.5 ? (Math.sin(t * 70) > 0 ? 1 : 0.25) : 1 - seg(1.5, 2.0)); }
    const mx = (ee.x1 + ee.x2) / 2, my = (ee.y1 + ee.y2) / 2;
    const crack = [[ee.x1, ee.y1], [mx - 0.9, my - 0.2], [mx - 0.2, my + 0.7], [mx + 0.5, my - 0.6], [ee.x2, ee.y2]].map((p) => p[0].toFixed(2) + ',' + p[1].toFixed(2)).join(' ');
    const o = { edges: lit, ne: Object.assign(edge(ni), { off: off, col: ncol, op: op }), crack: crack,
      sCrack: down ? st({ opacity: (t > 1.3 && t < 2.1) ? 1 : 0 }) : 'opacity:0',
      sHex: st({ transform: down ? 'translateY(' + (10 * ease(seg(1.5, 2.3))) + 'px)' : 'scale(' + (1 + 0.04 * Math.sin(Math.PI * seg(1.9, 2.4))) + ')', opacity: down ? 1 - 0.35 * ease(seg(1.5, 2.3)) : 1 }),
      sOldL: st({ opacity: 1 - pl }), sNewL: st({ opacity: pl }), sTitle: st({ opacity: ease(seg(0.1, 0.6)) }),
      sGlow: st({ opacity: down ? 0.4 * ease(seg(1.4, 2.0)) : ease(seg(1.8, 2.4)) }), sPulse: st({ transform: 'scale(' + (1 + 0.9 * ps) + ')', opacity: (t > 2.0 && !down) ? 0.9 * (1 - ps) : 0 }),
      sName: st({ opacity: ease(seg(2.3, 2.9)) }), lsp: (0.5 - 0.3 * ease(seg(2.3, 3.2))).toFixed(3) + 'em',
      sShake: (reduced || !down) ? '' : st({ transform: 'translateX(' + (Math.sin(t * 80) * 6 * (t > 1.5 && t < 1.9 ? 1 : 0)) + 'px)' }) };"""
               % ("true" if down else "false", before, after))
    cues = ("SOUND CUES: stuttering electric hum · dull crack as the edge breaks · low tone as the rank settles" if down else "SOUND CUES: charging hum while the edge draws · large hit when it lights · short chord as the rank name appears")
    return markup, compute, 3.8, 3.4, cues, ("rgba(10,2,4,.86)" if down else "rgba(2,8,23,.8)")

# ---------------------------------------------------------------- 6 chest reveal (special quest)
def chest(ph):
    S = sz(ph, 1.0, 0.72)
    cw, ch = int(280 * S), int(220 * S)
    svgm = ('<svg width="%d" height="%d" viewBox="0 0 200 160" role="img" aria-label="Treasure chest" style="overflow:visible">' % (cw, ch) +
            '<polygon points="60,70 140,70 190,-90 10,-90" fill="url(#bm)" style="{{sBeam}}"/><defs><linearGradient id="bm" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#B794F6" stop-opacity=".7"/><stop offset="1" stop-color="#B794F6" stop-opacity="0"/></linearGradient></defs>'
            '<rect x="30" y="72" width="140" height="70" fill="#0B2340" stroke="#B794F6" stroke-width="2"/><rect x="30" y="94" width="140" height="6" fill="#B794F6" opacity=".45"/>'
            '<rect x="94" y="88" width="12" height="18" fill="#061426" stroke="#B794F6" stroke-width="2"/>'
            '<g transform="{{lidTf}}"><path d="M26 72 V50 Q26 36 100 36 Q174 36 174 50 V72 Z" fill="#0B2340" stroke="#B794F6" stroke-width="2"/><rect x="26" y="58" width="148" height="6" fill="#B794F6" opacity=".45"/></g></svg>')
    markup = ('<div class="ev" style="gap:%dpx"><div class="lab" style="color:#B794F6;font-size:%dpx;{{sTitle}}">SPECIAL QUEST COMPLETE</div>' % (sz(ph, 16, 12), sz(ph, 20, 15)) + svgm +
              '<div style="{{sAmt}}"><div class="cap" style="letter-spacing:.2em">CHEST OPENED</div><div style="display:flex;align-items:center;justify-content:center;gap:12px;margin-top:10px"><span style="color:#00D9FF;display:flex">' + lic("coins", sz(ph, 40, 30)) + '</span><b class="big" style="font-size:%dpx;text-shadow:0 0 30px rgba(0,217,255,.4)">{{amt}}</b></div>' % sz(ph, 72, 52) +
              '<div class="cap" style="margin-top:10px;letter-spacing:.14em">CHEST RANGE 60 TO 120 DRACHMAE</div></div>'
              '<div style="{{sXp}}"><span class="lu-badge lu-badge--success">+300 XP</span></div>' + cont() + '</div>')
    compute = """const pl = ease(seg(1.1, 1.9)); const pa = seg(1.8, 3.0);
    const o = { lidTf: 'rotate(' + (-62 * pl) + ' 26 72)', sBeam: st({ opacity: 0.9 * ease(seg(1.4, 2.2)) }), sTitle: st({ opacity: ease(seg(0.1, 0.6)) }), sAmt: st({ opacity: ease(seg(1.8, 2.2)) }),
      amt: '+' + Math.round(87 * ease(pa)), sXp: st({ opacity: ease(seg(3.1, 3.5)) }) };"""
    return markup, compute, 3.8, 3.8, "SOUND CUES: latch click · shimmer as the lid lifts · coin ticks while the amount counts up · soft confirm", "rgba(2,8,23,.78)"

# ---------------------------------------------------------------- 7 potion purchase
def purchase(ph):
    w = sz(ph, 560, 342); pad = sz(ph, 28, 18)
    body = ('<div style="padding:%dpx"><div style="display:flex;align-items:center;gap:16px"><div style="flex:none">' % pad + rk("B", sz(ph, 56, 44)) +
            '</div><div style="flex:1;text-align:left"><div style="font:700 %dpx/1.2 Orbitron,sans-serif;letter-spacing:.08em">2-HOUR GAMING SESSION</div><div class="cap" style="margin-top:6px">LEISURE · USE ANYTIME</div></div></div>' % sz(ph, 18, 14) +
            '<div class="rw" style="margin-top:18px;{{sCost}}"><span class="cap">COST</span><b class="big" style="font-size:%dpx;color:#FBBF24">−400 DR</b></div>' % sz(ph, 32, 26) +
            '<div class="rw" style="{{sBal}}"><span class="cap">BALANCE</span><span style="display:flex;align-items:center;gap:10px"><span style="color:#00D9FF;display:flex">' + lic("coins", sz(ph, 26, 22)) + '</span><b class="big" style="font-size:%dpx">{{bal}}</b></span></div>' % sz(ph, 32, 26) +
            '<div style="margin-top:18px;display:flex;align-items:center;gap:12px;color:#34D399;font:700 %dpx/1 Orbitron,sans-serif;letter-spacing:.14em;{{sAdd}}">' % sz(ph, 15, 13) + lic("check", 22, 2.5) + 'ADDED TO INVENTORY ×1</div></div>')
    markup = '<div class="ev" style="gap:%dpx">' % sz(ph, 32, 24) + win("REWARD CONTRACT SIGNED", body, w) + cont() + '</div>'
    compute = """const bal = 1240 - Math.round(400 * ease(seg(0.7, 1.7)));
    const o = { bal: num(bal), sCost: st({ opacity: ease(seg(0.2, 0.6)) }), sBal: st({ opacity: ease(seg(0.5, 0.9)) }), sAdd: st({ opacity: ease(seg(1.9, 2.3)), transform: 'translateY(' + (8 * (1 - ease(seg(1.9, 2.3)))) + 'px)' }) };"""
    return markup, compute, 3.2, 2.7, "SOUND CUES: coin clink as the cost lands · short count-down ticks · soft thud when the potion is added", "rgba(2,8,23,.72)"

# ---------------------------------------------------------------- 8 potion use
def use(ph):
    fs = sz(ph, 80, 60)
    flask = ('<svg width="%d" height="%d" viewBox="0 0 64 80" role="img" aria-label="Potion bottle" style="overflow:visible;{{sFlask}}"><defs><clipPath id="cp"><path d="M26 6 V30 L10 62 Q6 72 16 72 H48 Q58 72 54 62 L38 30 V6 Z"/></clipPath></defs>' % (int(fs * 1.6), int(fs * 2)) +
             '<rect x="0" y="{{liqY}}" width="64" height="80" fill="#00D9FF" opacity=".5" clip-path="url(#cp)"/>'
             '<path d="M26 6 V30 L10 62 Q6 72 16 72 H48 Q58 72 54 62 L38 30 V6 Z" fill="none" stroke="#8FB4DB" stroke-width="2.2" stroke-linejoin="round"/><path d="M22 6 H42" stroke="#8FB4DB" stroke-width="2.4" stroke-linecap="round"/></svg>')
    markup = ('<div class="ev" style="gap:%dpx"><div style="display:flex;align-items:center;gap:14px;{{sName}}">' % sz(ph, 22, 16) + rk("D", sz(ph, 40, 34)) + '<div style="text-align:left"><div style="font:700 %dpx/1.2 Orbitron,sans-serif;letter-spacing:.1em">COFFEE BREAK</div><div class="cap" style="margin-top:4px">REST · ×{{qty}} LEFT</div></div></div>' % sz(ph, 20, 15) +
              flask +
              '<div style="display:flex;align-items:center;gap:14px;color:#34D399;font:700 %dpx/1.1 Orbitron,sans-serif;letter-spacing:{{lsp}};text-shadow:0 0 28px rgba(52,211,153,.4);{{sGrant}}">' % sz(ph, 34, 22) + lic("check", sz(ph, 36, 26), 2.5) + 'PERMISSION GRANTED</div>'
              '<div style="font:500 %dpx/22px \'Space Grotesk\',sans-serif;letter-spacing:.12em;color:#C5DAF0;text-transform:uppercase;{{sNote}}">30 minutes. Enjoy it.</div>' % sz(ph, 15, 13) + cont() + '</div>')
    compute = """const pl = seg(0.5, 1.7); const pg = ease(seg(1.7, 2.3));
    const o = { liqY: (22 + 50 * ease(pl)).toFixed(1), qty: pl >= 1 ? 1 : 2, sFlask: st({ opacity: 1 - 0.7 * ease(seg(1.7, 2.4)), transform: 'translateY(' + (-6 * Math.sin(Math.PI * pl)) + 'px)' }),
      sName: st({ opacity: ease(seg(0.1, 0.5)) }), sGrant: st({ opacity: pg }), lsp: (0.5 - 0.3 * pg).toFixed(3) + 'em', sNote: st({ opacity: ease(seg(2.3, 2.8)) }) };"""
    return markup, compute, 3.6, 3.0, "SOUND CUES: glass clink · liquid drain · single clean confirm tone on PERMISSION GRANTED", "rgba(2,8,23,.78)"

BUILDERS = [
 ("R-E9-Quest-Complete", "Quest complete", lambda ph: quest_complete(ph)),
 ("R-E9-Level-Up", "Level up", lambda ph: level(ph, False)),
 ("R-E9-Level-Down", "Level down", lambda ph: level(ph, True)),
 ("R-E9-Rank-Up", "Rank up", lambda ph: rank_ev(ph, False)),
 ("R-E9-Rank-Down", "Rank down", lambda ph: rank_ev(ph, True)),
 ("R-E9-Chest", "Chest reveal", lambda ph: chest(ph)),
 ("R-E9-Potion-Buy", "Potion purchase", lambda ph: purchase(ph)),
 ("R-E9-Potion-Use", "Potion use", lambda ph: use(ph)),
]

def build_one(fn, name, builder, phone, cid):
    markup, compute, dur, contt, cues, scrim = builder(phone)
    W, H = (390, 844) if phone else (1440, 900)
    logic = (ELOGIC.replace("@@DUR@@", str(dur)).replace("@@P@@", json.dumps({"motion": "normal"})).replace("@@MJ@@", MUTE_JS).replace("@@MV@@", MUTE_VALS)
             .replace("@@COMPUTE@@", compute).replace("@@CONT@@", str(contt)))
    cue = '<div class="cue">%s</div>' % cues
    inner = markup + cue + strip("views", "CANVAS ONLY", 3).replace("display:flex;justify-content:center", "display:flex;flex-wrap:wrap;justify-content:center")
    shell = page_shell(inner, cid, W=W, H=H, top="", scrimcss=scrim, mute=((8, 0) if phone else (40, 12)))
    return doc("%s · %s" % (name, "Phone" if phone else "Desktop"), W, H, ECSS, shell, logic)

def build():
    f = {}
    for i, (fn, name, b) in enumerate(BUILDERS):
        f[fn + "-Desktop.dc.html"] = build_one(fn, name, b, False, "hx-ev%02d" % i)
        f[fn + "-Phone.dc.html"] = build_one(fn, name, b, True, "hx-ep%02d" % i)
    return f

if __name__ == "__main__":
    for n, t in build().items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
