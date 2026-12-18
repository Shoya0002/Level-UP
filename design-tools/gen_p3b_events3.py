"""Phase 3b · overlays v3 · Round 2 — all 8 event overlays in the picked B · ASCENSION style (desktop + phone), on the shared 60fps FX engine + synth audio.
Beat grammar: anticipation (energy gathers + rising whoosh) → IMPACT (flash, shockwave, sparks, camera punch, deep hit) → giant sheened type → living idle (rays, motes, breathing glow).
Down events invert it (dull hit, falling red sparks, vignette, zoom-out shake). Sample data comes from the earlier approved overlays."""
import os, math, sys
from gen_p3b_fx import *
from gen_p3b_events2 import hexpts, BTN, MOTES

PTS = [(12, 1.5), (21.5, 7), (21.5, 17), (12, 22.5), (2.5, 17), (2.5, 7)]

def sz(ph, d, p): return p if ph else d

# Export mode (design-tools/export_overlays.py): dynamic values become {{token}} in the HTML and P.token in the scene JS (PRM.token).
EXPORT = False
def PH(k, d): return "{{%s}}" % k if EXPORT else str(d)
def PS(k, d): return "PRM.%s" % k if EXPORT else str(d)

X3 = r"""
.sheen2{background:linear-gradient(105deg,rgba(255,255,255,0) 38%,rgba(255,255,255,.95) 50%,rgba(255,255,255,0) 62%),var(--gr,linear-gradient(180deg,#ffffff 0%,#c9f3ff 42%,#47b8ff 100%));background-size:260% 100%,100% 100%;background-repeat:no-repeat;background-position:160% 0,0 0;-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;animation:sheen 3.6s ease-in-out 3.4s infinite}
.vig{position:absolute;left:-90px;right:-90px;top:-90px;bottom:-90px;pointer-events:none;background:radial-gradient(ellipse at 50% 46%,rgba(0,0,0,0) 28%,rgba(46,0,8,.82) 100%);animation:fadeIn 1.6s both}
.ab{position:absolute;left:0;right:0;text-align:center}
@keyframes pillar2{0%{opacity:0;transform:scaleX(.05)}10%{opacity:1;transform:scaleX(1)}50%{opacity:.7;transform:scaleX(.5)}100%{opacity:0;transform:scaleX(.05)}}
@keyframes fallOut{to{opacity:0;transform:translateY(90px) scale(.8);filter:blur(12px)}}
@keyframes dropIn{from{opacity:0;transform:translateY(-130px) scale(1.5);filter:blur(10px)}60%{opacity:1;filter:blur(0)}78%{transform:translateY(10px) scale(.97)}}
@keyframes stampIn{from{opacity:0;transform:scale(2.8) rotate(-16deg)}60%{opacity:1;transform:scale(.92) rotate(-6deg)}}
@keyframes segOn{from{background:#16314f;box-shadow:none}45%{background:#ffffff;box-shadow:0 0 16px #00D9FF}}
@keyframes edgeDraw{from{stroke-dashoffset:1}}
@keyframes outBlur{to{opacity:0;filter:blur(10px);transform:scale(.55)}}
@keyframes sinkDim{from{transform:none;opacity:1}}
@keyframes edgeLife{0%,48%{opacity:1}54%{opacity:.12}60%{opacity:1}68%{opacity:.18}76%{opacity:.9}84%{opacity:.08}92%{opacity:.6}100%{opacity:0}}
@keyframes edgeCol{0%,42%{stroke:#00D9FF}62%,100%{stroke:#FF6B6B}}
@keyframes crackLife{0%{opacity:0}8%,86%{opacity:1}100%{opacity:0}}
@keyframes hotOut{to{opacity:0}}
@keyframes shake2{0%,100%{transform:translateX(0) rotate(0)}15%{transform:translateX(-6px) rotate(-1.4deg)}30%{transform:translateX(6px) rotate(1.4deg)}45%{transform:translateX(-5px) rotate(-1deg)}60%{transform:translateX(5px) rotate(1deg)}80%{transform:translateX(-2px)}}
@keyframes lidOpen{from{transform:rotate(0)}55%{transform:rotate(-82deg)}to{transform:rotate(-66deg)}}
@keyframes beamIn{from{opacity:0;transform:scaleY(.2)}}
@keyframes flyX{from{transform:translateX(var(--fx))}}
@keyframes flyY{from{transform:translateY(var(--fy)) scale(1.7)}}
@keyframes drainY{from{transform:translateY(0)}}
@keyframes sway{0%,100%{transform:translateX(-3px)}50%{transform:translateX(3px)}}
@keyframes breatheR{0%,100%{filter:drop-shadow(0 0 22px rgba(255,90,90,.4))}50%{filter:drop-shadow(0 0 44px rgba(255,90,90,.8))}}
@keyframes breatheP{0%,100%{filter:drop-shadow(0 0 22px rgba(183,148,246,.45))}50%{filter:drop-shadow(0 0 46px rgba(183,148,246,.85))}}
@keyframes breatheA{0%,100%{filter:drop-shadow(0 0 22px rgba(251,191,36,.45))}50%{filter:drop-shadow(0 0 46px rgba(251,191,36,.85))}}
@keyframes breatheG{0%,100%{filter:drop-shadow(0 0 20px rgba(52,211,153,.4))}50%{filter:drop-shadow(0 0 42px rgba(52,211,153,.8))}}
.xpb{display:flex;gap:3px}.xpb i{flex:1;height:14px;background:#16314f;border:1px solid #2A4263}.xpb i.on{background:#00D9FF;border-color:#00D9FF;box-shadow:0 0 8px rgba(0,217,255,.55)}
.gl-r{--gr:linear-gradient(180deg,#ffffff 0%,#ffd6d6 42%,#ff5a5a 100%)}
.gl-p{--gr:linear-gradient(180deg,#ffffff 0%,#eadcff 42%,#b794f6 100%)}
.gl-g{--gr:linear-gradient(180deg,#ffffff 0%,#d6ffee 42%,#34D399 100%)}
.gl-a{--gr:linear-gradient(180deg,#ffffff 0%,#fff0c2 42%,#FBBF24 100%)}
"""

def T2(s, **kw):
    for k, v in kw.items(): s = s.replace("@@%s@@" % k, str(v))
    return s

def ttl(txt, color, fs, ls, delay, glow, extra=""):
    return T2('<div class="big" style="font-size:@@FS@@px;letter-spacing:@@LS@@em;padding-left:@@LS@@em;color:@@C@@;text-shadow:0 0 24px @@G@@;animation:spacing 1.3s cubic-bezier(.1,.8,.2,1) @@D@@s both;@@X@@">@@TXT@@</div>',
              FS=fs, LS=ls, C=color, G=glow, D=delay, X=extra, TXT=txt)

def sub(txt, color, fs, delay, ls=".3em", extra=""):
    return T2('<div style="font:600 @@FS@@px/1.3 \'Space Grotesk\',sans-serif;letter-spacing:@@LS@@;color:@@C@@;animation:fadeUp .6s ease-out @@D@@s both;@@X@@">@@TXT@@</div>', FS=fs, LS=ls, C=color, D=delay, X=extra, TXT=txt)

def btn(delay): return BTN % delay

# ---------------------------------------------------------------- generic ascend scene (B grammar)
def ascend(ny, ti=1.8, rgb='40,200,255', lite='120,230,255', still='0,170,255', ring='0,217,255', rays_rgb='70,200,255', amp=1.0, punch=0.085, hexring=True,
           rise_at=None, snd_after=(("shimmer", .15), ("bell", .35)), extra_ev="", extra_frame="", counts="", rays_n=18, rays_a=0.085, vort=1.0):
    ra = max(0, ti - 1.8) if rise_at is None else rise_at
    sd = ",".join("{ t: TI + %s, s: '%s' }" % (d, n) for n, d in snd_after)
    js = r"""(W, H) => { @@MOTES@@
    const K = W < 800 ? 0.45 : 1, P = K < 1 ? 0.78 : 1, CX = W / 2, NY = @@NY@@, TI = @@TI@@, AMP = @@AMP@@;
    return { still: { x: CX, y: NY, r: 360 * K, rgb: '@@STILL@@' },
      counts: [@@COUNTS@@],
      events: [
        { t: @@RA@@, s: 'rise' },
        { t: TI, s: 'impact', fn: (a) => {
          a.flash(0.7 * Math.min(AMP, 1.1), 0.7, '210,245,255', CX, NY);
          a.ring(CX, NY, { r0: 40 * K, r1: 820 * K, dur: 1.5, w: 7 * P, rgb: '@@RING@@', hex: @@HEX@@ }); a.ring(CX, NY, { r0: 20 * K, r1: 520 * K, dur: 1.0, w: 3, rgb: '200,245,255' }); a.ring(CX, NY, { r0: 10, r1: 300 * K, dur: 0.7, w: 2, rgb: '255,255,255' });
          a.spark(CX, NY, Math.round(170 * AMP * (K < 1 ? 0.7 : 1)), { speed: [220 * K, 980 * K], life: [0.9, 2.0], size: [4 * P, 11 * P], g: 420 * K, drag: 0.9, rgb: '@@LITE@@', trail: 1 });
          a.spark(CX, NY, Math.round(60 * AMP), { speed: [100 * K, 420 * K], life: [1.2, 2.4], size: [3 * P, 7 * P], g: -40, drag: 1.4, rgb: '255,255,255' });
          a.rays({ x: CX, y: NY, n: @@RN@@, len: 1100 * K, w: 0.028, rot: 0.11, rgb: '@@RAYS@@', a: (t) => (t < TI ? 0 : @@RA2@@ * Math.min(1, (t - TI) / 0.7) * (0.85 + 0.15 * Math.sin(t * 2.2))) }); } },
        @@SD@@@@EXTRA_EV@@
      ],
      frame: (t, dt, a) => {
        motes(t, dt, a);
        if (t < TI - 0.05) { const k = t / TI; if (a.rand() < dt * (50 + k * 260) * @@VORT@@) a.seek(CX, NY, 1 + (a.rand() * 3 | 0), { r: [260 * K, 640 * K], w: [2.2, 4.8], life: [0.9, 1.5], size: [2.5 * P, 6.5 * P], rgb: a.rand() < 0.3 ? '255,255,255' : '@@RGB@@' }); }
        if (t > TI + 0.1 && a.rand() < dt * 34) a.mote(CX + (a.rand() - 0.5) * 520 * K, NY + 150 * K + a.rand() * 120 * K, { v: [60, 170], life: [1.6, 3.2], size: [2 * P, 6 * P], rgb: '@@LITE@@' });
        @@EXTRA_FRAME@@ },
      draw: (t, g, a) => { if (t < TI) { const p = t / TI; a.orb(CX, NY, (30 + 240 * p * p) * K, '@@RGB@@', 0.1 + 0.6 * p); } else { a.orb(CX, NY, 440 * K, '@@STILL@@', 0.16 * (0.9 + 0.1 * Math.sin(t * 2.4))); } },
      cam: (t) => { const k = t - TI; const e = k > 0 ? Math.exp(-k * 6.5) : 0; return { x: Math.sin(t * 95) * 11 * e * K, y: Math.cos(t * 83) * 7 * e * K, s: 1 + @@PUNCH@@ * e }; } };
    }"""
    return T2(js, MOTES=MOTES, NY=ny, TI=ti, AMP=amp, STILL=still, RING=ring, LITE=lite, RGB=rgb, RAYS=rays_rgb, RA=ra, RA2=rays_a, RN=rays_n, HEX=("true" if hexring else "false"),
              PUNCH=punch, SD=sd + ("," if sd and extra_ev else ""), EXTRA_EV=extra_ev, EXTRA_FRAME=extra_frame, VORT=vort, COUNTS=counts)

# ================================================================= 1 · LEVEL UP (the picked B, plus phone)
def ev_levelup(ph):
    fs = sz(ph, 300, 168)
    inner = (ttl("LEVEL UP", "#8FE6FF", sz(ph, 30, 20), sz(ph, .55, .42), 1.85, "rgba(0,217,255,.8)") +
             T2('<div style="position:relative;margin:6px 0 4px"><div class="big sheen" style="font-size:@@F@@px;letter-spacing:.02em;padding:0 .04em;filter:drop-shadow(0 0 50px rgba(0,217,255,.7));animation:slamIn .7s cubic-bezier(.1,.9,.2,1) 1.8s both,breathe 3.4s ease-in-out 2.6s infinite,sheen 3.6s ease-in-out 3.2s infinite">@@LV@@</div></div>', F=fs, LV=PH("lv", 15)) +
             T2('<div style="display:flex;align-items:center;gap:@@G@@px;font:600 @@S@@px/1 \'Space Grotesk\',sans-serif;letter-spacing:.3em;color:#C5DAF0;animation:fadeUp .6s ease-out 2.7s both"><span style="opacity:.6">LEVEL @@PV@@</span><span style="color:#00D9FF">→</span><span style="color:#EAF4FF">LEVEL @@LV@@</span></div>', G=sz(ph, 18, 10), S=sz(ph, 15, 12), PV=PH("prev", 14), LV=PH("lv", 15)) +
             sub("NEXT LEVEL AT %s XP" % PH("nextAt", 520), "#8FB4DB", sz(ph, 13, 11), 2.95, ".24em", "margin-top:14px;font-weight:500") + '<div style="margin-top:%dpx">' % sz(ph, 34, 28) + btn("3.4") + '</div>')
    scene = ascend(sz(ph, 395, 345), ti=1.8)
    return stage_html(inner), scene, "", "SOUND: rising whoosh while energy gathers · deep hit at impact · shimmer · bell", "rgba(2,8,23,.72)"

# ================================================================= 2 · LEVEL DOWN
def ev_leveldown(ph):
    fs = sz(ph, 300, 168)
    num = lambda n, anim, extra="": T2('<div class="big sheen2 gl-r" style="position:absolute;left:0;right:0;top:0;text-align:center;font-size:@@F@@px;line-height:1;filter:drop-shadow(0 0 44px rgba(255,90,90,.6));@@X@@animation:@@A@@">@@N@@</div>', F=fs, X=extra, A=anim, N=n)
    inner = ('<div class="vig"></div>' + ttl("LEVEL DOWN", "#FF8A8A", sz(ph, 30, 20), sz(ph, .55, .42), 1.5, "rgba(255,90,90,.7)") +
             '<div style="position:relative;width:100%%;height:%dpx;margin:6px 0 4px">' % int(fs * 1.02) +
             num(PH("prev", 15), "slamIn .6s cubic-bezier(.1,.9,.2,1) 1.4s both,fallOut .55s ease-in 2.3s forwards", "opacity:0;") +
             num(PH("lv", 14), "dropIn .75s cubic-bezier(.2,.9,.2,1) 2.4s both,breatheR 3.4s ease-in-out 3.4s infinite,sheen 3.6s ease-in-out 3.6s infinite") + '</div>' +
             T2('<div style="display:flex;align-items:center;gap:@@G@@px;font:600 @@S@@px/1 \'Space Grotesk\',sans-serif;letter-spacing:.3em;color:#C5DAF0;animation:fadeUp .6s ease-out 3.0s both"><span style="opacity:.6">LEVEL @@PV@@</span><span style="color:#FF6B6B">→</span><span style="color:#EAF4FF">LEVEL @@LV@@</span></div>', G=sz(ph, 18, 10), S=sz(ph, 15, 12), PV=PH("prev", 15), LV=PH("lv", 14)) +
             sub('YOU LOST <b style="color:#FF6B6B">%s XP</b>' % PH("lost", 60), "#C5DAF0", sz(ph, 17, 14), 3.2, ".22em", "margin-top:16px") +
             sub("FINISH TODAY'S QUESTS TO CLIMB BACK.", "#8FB4DB", sz(ph, 13, 11), 3.4, ".16em", "margin-top:8px;font-weight:500;max-width:%dpx" % sz(ph, 520, 300)) +
             '<div style="margin-top:%dpx">' % sz(ph, 30, 24) + btn("3.8") + '</div>')
    ny = sz(ph, 400, 345)
    scene = T2(r"""(W, H) => { @@DEAD@@
    const K = W < 800 ? 0.45 : 1, P = K < 1 ? 0.78 : 1, CX = W / 2, NY = @@NY@@;
    const embers = (t, dt, a) => { if (a.rand() < dt * 16) a.mote(a.rand() * a.W, -10, { v: [-90, -30], life: [4, 8], size: [2 * P, 5 * P], rgb: '255,90,90' }); };
    return { still: { x: CX, y: NY, r: 330 * K, rgb: '255,60,60' }, counts: [],
      events: [
        { t: 0.0, s: 'rumble' },
        { t: 1.4, s: 'drop', fn: (a) => {
          a.flash(0.32, 0.6, '255,110,110', CX, NY);
          a.ring(CX, NY, { r0: 30 * K, r1: 560 * K, dur: 1.5, w: 6 * P, rgb: '255,90,90', hex: true }); a.ring(CX, NY, { r0: 10, r1: 300 * K, dur: 0.8, w: 2, rgb: '255,170,170' });
          a.spark(CX, NY, Math.round(90 * (K < 1 ? 0.7 : 1)), { speed: [120 * K, 520 * K], life: [1.0, 2.0], size: [3 * P, 8 * P], g: 900 * K, drag: 0.5, rgb: '255,90,90', trail: 1 }); } },
        { t: 2.35, s: 'crack', fn: (a) => {
          a.flash(0.42, 0.55, '255,90,90', CX, NY); a.ring(CX, NY, { r0: 20 * K, r1: 640 * K, dur: 1.3, w: 7 * P, rgb: '255,60,60', hex: true });
          a.spark(CX, NY, Math.round(150 * (K < 1 ? 0.7 : 1)), { speed: [180 * K, 760 * K], ang: [Math.PI * 0.05, Math.PI * 0.95], life: [1.0, 2.2], size: [4 * P, 10 * P], g: 1100 * K, drag: 0.4, rgb: '255,70,70', trail: 1 }); } },
        { t: 2.45, s: 'rumble' }
      ],
      frame: (t, dt, a) => { embers(t, dt, a); if (t > 2.4 && a.rand() < dt * 20) a.mote(CX + (a.rand() - 0.5) * 520 * K, NY - 140 * K, { v: [-70, -20], life: [1.6, 3.0], size: [2 * P, 5 * P], rgb: '255,110,110' }); },
      draw: (t, g, a) => { const p = Math.min(1, t / 1.4); a.orb(CX, NY, 380 * K, '200,20,30', 0.12 * p * (0.9 + 0.1 * Math.sin(t * 2.2))); },
      cam: (t) => { const k1 = t - 1.4, k2 = t - 2.35; const e1 = k1 > 0 ? Math.exp(-k1 * 6) : 0, e2 = k2 > 0 ? Math.exp(-k2 * 5.5) : 0; const e = e1 * 0.6 + e2;
        return { x: Math.sin(t * 80) * 10 * e * K, y: Math.cos(t * 70) * 8 * e * K, s: 1 - 0.06 * e2 - 0.03 * e1 }; } };
    }""", DEAD="", NY=ny)
    return stage_html(inner), scene, "", "SOUND: low sub rumble · dull heavy drop as 15 slams · crack and hard hit as the level falls to 14 · fading rumble", "rgba(10,2,4,.86)"

# ================================================================= 3 · QUEST COMPLETE
def ev_quest(ph):
    W_ = sz(ph, 540, 330)
    lit = 17
    segs = PH("segs", "") if EXPORT else "".join('<i class="on" style="animation:segOn .5s ease-out %.2fs both"></i>' % (2.05 + (i - lit) * 0.14) if i >= lit and i < 19 else ('<i class="on"></i>' if i < lit else '<i></i>') for i in range(25))
    inner = (ttl("QUEST COMPLETE", "#8FE6FF", sz(ph, 26, 18), sz(ph, .5, .34), 1.1, "rgba(0,217,255,.8)") +
             T2('<div style="display:flex;align-items:center;gap:16px;margin-top:@@M@@px;width:@@W@@px;text-align:left;animation:fadeUp .6s ease-out 1.25s both"><div style="flex:none">@@RK@@</div><div style="flex:1"><div style="font:700 @@F@@px/1.2 Orbitron,sans-serif;letter-spacing:.1em">@@NAME@@</div><div class="cap" style="margin-top:6px">@@LABEL@@</div></div>'
                '<span style="display:flex;color:#34D399;filter:drop-shadow(0 0 12px rgba(52,211,153,.7));animation:stampIn .55s cubic-bezier(.2,.9,.2,1) 1.0s both">@@CK@@</span></div>',
                M=sz(ph, 22, 16), W=W_, NAME=PH("name", "MORNING WORKOUT"), LABEL=PH("label", "DAILY QUEST · HEALTH"), RK=("{{badge:%d}}" % sz(ph, 56, 44) if EXPORT else rk("C", sz(ph, 56, 44))), F=sz(ph, 22, 16), CK=lic("check", sz(ph, 44, 34), 2.6)) +
             T2('<div style="display:flex;align-items:baseline;justify-content:center;gap:12px;margin:@@M@@px 0 0"><div id="cxp" class="big sheen2" style="font-size:@@F@@px;padding:0 .04em;filter:drop-shadow(0 0 40px rgba(0,217,255,.6));animation:slamIn .7s cubic-bezier(.1,.9,.2,1) 1.0s both,sheen 3.6s ease-in-out 3.2s infinite">+@@XP@@</div><div class="big" style="font-size:@@F2@@px;letter-spacing:.2em;color:#8FE6FF;animation:fadeUp .5s ease-out 1.3s both">XP</div></div>',
                M=sz(ph, 6, 4), F=sz(ph, 170, 110), F2=sz(ph, 30, 22), XP=PH("xp", 40)) +
             T2('<div style="display:flex;align-items:center;justify-content:center;gap:12px;animation:fadeUp .6s ease-out 1.5s both"><span style="color:#00D9FF;display:flex">@@C@@</span><b class="big" style="font-size:@@F@@px;letter-spacing:.06em"><span id="cdr">+@@DR@@</span></b><span class="cap" style="letter-spacing:.24em">DRACHMAE</span></div>', C=lic("coins", sz(ph, 30, 24)), F=sz(ph, 34, 26), DR=PH("dr", 12)) +
             T2('<div style="width:@@W@@px;margin-top:@@M@@px;animation:fadeUp .6s ease-out 1.8s both"><div class="xpb" role="img" aria-label="XP progress">@@S@@</div><div style="display:flex;justify-content:space-between;margin-top:10px;font:600 @@F@@px/1 \'Space Grotesk\',sans-serif;letter-spacing:.16em;color:#C5DAF0"><span><b id="cxn" style="color:#EAF4FF">@@XN@@ / @@XM@@</b> XP</span><span>@@TN@@ TO LEVEL @@NL@@</span></div></div>', W=W_, M=sz(ph, 26, 22), S=segs, F=sz(ph, 13, 11), XN=PH("xpTo", 380), XM=PH("xpMax", 500), TN=PH("toNext", 120), NL=PH("nextLevel", 15)) +
             '<div style="margin-top:%dpx">' % sz(ph, 30, 24) + btn("3.0") + '</div>')
    cnt = ("{ id: 'cxp', t0: 1.15, dur: 0.9, from: 0, to: %s, pre: '+' }, { id: 'cdr', t0: 1.5, dur: 0.9, from: 0, to: %s, pre: '+' }, { id: 'cxn', t0: 1.9, dur: 0.7, from: %s, to: %s, suf: %s }"
           % (PS("xp", 40), PS("dr", 12), PS("xpFrom", 340), PS("xpTo", 380), ("' / ' + PRM.xpMax" if EXPORT else "' / 500'")))
    bar_x = ("CX - 270 + %s * (540 / 25) + 9" % PS("barIdx", 17.5)) if not ph else ("CX - 165 + %s * (330 / 25) + 5" % PS("barIdx", 17.5))
    ev = "{ t: 1.0, s: 'stamp' }, { t: 1.2, s: 'tick' }, { t: 1.4, s: 'tick' }, { t: 1.6, s: 'tick' }, { t: 1.8, s: 'tick' }, { t: 2.05, s: 'chime', fn: (a) => { a.spark(@@BX@@, BARY, 36, { speed: [80 * K, 360 * K], life: [0.5, 1.2], size: [3 * P, 7 * P], g: 200 * K, drag: 1.2, rgb: '140,235,255', trail: 1 }); a.ring(@@BX@@, BARY, { r0: 6, r1: 90 * K, dur: 0.7, w: 2, rgb: '0,217,255' }); } }".replace("@@BX@@", bar_x)
    ny = sz(ph, 385, 330)
    scene = ascend(ny, ti=1.0, amp=0.55, punch=0.045, rays_a=0.05, rays_n=12, snd_after=(("shimmer", .2),), extra_ev=ev, counts=cnt, vort=0.7, rise_at=0.0)
    scene = scene.replace("const K = W < 800", "const BARY = @@BY@@; const K = W < 800").replace("@@BY@@", str(sz(ph, 569, 495)))
    return stage_html(inner), scene, "", "SOUND: soft tone · stamp as the check lands · tick per XP step · chime as the bar ignites", "rgba(2,8,23,.72)"

# ================================================================= rank badge (shared by rank up / down)
def badge_svg(S, lit_edges, extra_inner="", gid=""):
    lines = "".join('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#00D9FF" stroke-width=".7" stroke-linecap="round" style="filter:drop-shadow(0 0 .6px #00D9FF)"/>' % (PTS[k][0], PTS[k][1], PTS[(k + 1) % 6][0], PTS[(k + 1) % 6][1]) for k in lit_edges)
    if EXPORT: lines = "{{statics}}"
    return ('<svg width="%d" height="%d" viewBox="0 0 24 24" role="img" aria-label="Rank badge" style="overflow:visible">' % (S, S) +
            '<polygon points="12,1.5 21.5,7 21.5,17 12,22.5 2.5,17 2.5,7" fill="#0B2340" stroke="#2A4263" stroke-width=".5"/>' + lines + extra_inner + '</svg>')

# ================================================================= 4 · RANK UP
def ev_rankup(ph):
    S = sz(ph, 330, 240); NYb = sz(ph, 330, 300)
    e2 = (PTS[2], PTS[3])
    E4 = ("{{ex1}}", "{{ey1}}", "{{ex2}}", "{{ey2}}") if EXPORT else ("21.5", "17", "12", "22.5")
    edge = lambda col, anim, extra="": '<line x1="%s" y1="%s" x2="%s" y2="%s" pathLength="1" ' % E4 + 'stroke-dasharray="1" stroke="%s" stroke-width=".7" stroke-linecap="round" style="%sanimation:%s"/>' % (col, extra, anim)
    inner_svg = (edge("#00D9FF", "edgeDraw 1.6s ease-in-out .9s both", "filter:drop-shadow(0 0 .8px #00D9FF);") + edge("#FFFFFF", "edgeDraw 1.6s ease-in-out .9s both,hotOut .5s ease-out 2.6s forwards", "opacity:0;filter:drop-shadow(0 0 1.2px #fff);") +
                 '<text x="12" y="14.6" text-anchor="middle" style="font:700 7px Orbitron,sans-serif;fill:#8FB4DB;opacity:0;animation:outBlur .5s ease-in 2.5s forwards">'+PH("fromL","D")+'</text>'
                 '<text x="12" y="14.6" text-anchor="middle" style="font:700 7px Orbitron,sans-serif;fill:#EAF4FF;animation:slamIn .7s cubic-bezier(.1,.9,.2,1) 2.65s both">'+PH("toL","C")+'</text>')
    badge = '<div style="position:absolute;left:50%%;top:%dpx;margin:-%dpx 0 0 -%dpx;filter:drop-shadow(0 0 30px rgba(0,217,255,.55));animation:breathe 3.4s ease-in-out 3.4s infinite">' % (NYb, S // 2, S // 2) + badge_svg(S, [0, 1], inner_svg) + '</div>'
    pillar = '<div style="position:absolute;left:50%%;top:0;height:%dpx;width:%dpx;margin-left:-%dpx;pointer-events:none;mix-blend-mode:screen;-webkit-mask-image:linear-gradient(180deg,transparent,#000 40%%);mask-image:linear-gradient(180deg,transparent,#000 40%%);background:linear-gradient(90deg,rgba(0,217,255,0),rgba(0,217,255,.5) 40%%,rgba(255,255,255,.95) 50%%,rgba(0,217,255,.5) 60%%,rgba(0,217,255,0));opacity:0;animation:pillar2 1.9s cubic-bezier(.2,.8,.2,1) 2.7s both"></div>' % (NYb, sz(ph, 150, 100), sz(ph, 75, 50))
    top = '<div class="ab" style="top:%dpx">' % sz(ph, 62, 78) + ttl("RANK UP", "#8FE6FF", sz(ph, 34, 22), sz(ph, .6, .45), 2.7, "rgba(0,217,255,.8)") + '</div>'
    name = ('<div class="ab" style="top:%dpx">' % (NYb + S // 2 + sz(ph, 24, 22)) +
            T2('<div class="big sheen2" style="font-size:@@F@@px;letter-spacing:.14em;padding-left:.14em;filter:drop-shadow(0 0 30px rgba(0,217,255,.6));animation:slamIn .7s cubic-bezier(.1,.9,.2,1) 3.0s both,sheen 3.6s ease-in-out 3.8s infinite">@@NM@@</div>', F=sz(ph, 76, 46), NM=PH("rankName", "KNIGHT")) +
            sub("RANK %s → RANK %s" % (PH("fromL", "D"), PH("toL", "C")), "#C5DAF0", sz(ph, 16, 13), 3.4, ".3em", "margin-top:14px") + '</div>')
    cont = '<div class="ab" style="top:%dpx">%s</div>' % (NYb + S // 2 + sz(ph, 190, 150), btn("4.0"))
    ev = ("{ t: 0.9, s: 'lock' }, " + ", ".join("{ t: %.2f, s: 'tick' }" % (1.1 + i * 0.22) for i in range(7)) + ", { t: 2.7, s: 'whoosh' }, { t: 3.1, s: 'chime' }")
    scene = ascend(NYb, ti=2.65, amp=1.35, punch=0.1, snd_after=(("shimmer", .15), ("bell", .55)), extra_ev=ev, rays_a=0.1, vort=1.2)
    return stage_html(pillar + badge + top + name + cont, extra="display:block"), scene, "", "SOUND: rising hum as the edge draws · tick per lit step · huge hit as the badge ignites · chord as KNIGHT lands", "rgba(2,8,23,.8)"

# ================================================================= 5 · RANK DOWN
def ev_rankdown(ph):
    S = sz(ph, 330, 240); NYb = sz(ph, 330, 300)
    crack = "17.6,18.4 16.9,19.5 17.2,20.2 16.4,20.9 16.6,21.4"
    mid = ((21.5 + 12) / 2, (17 + 22.5) / 2)
    E4 = ("{{ex1}}", "{{ey1}}", "{{ex2}}", "{{ey2}}") if EXPORT else ("21.5", "17", "12", "22.5")
    if EXPORT: crack = "{{crack}}"
    inner_svg = ('<line x1="%s" y1="%s" x2="%s" y2="%s" ' % E4 + 'stroke="#00D9FF" stroke-width=".7" stroke-linecap="round" style="opacity:0;animation:edgeLife 2.1s linear both,edgeCol 2.1s linear both"/>'
                 '<polyline points="%s" fill="none" stroke="#FF6B6B" stroke-width=".32" stroke-linejoin="round" style="opacity:0;filter:drop-shadow(0 0 .5px #FF6B6B);animation:crackLife 1.0s linear 1.4s both"/>' % crack +
                 '<text x="12" y="14.6" text-anchor="middle" style="font:700 7px Orbitron,sans-serif;fill:#8FB4DB;opacity:0;animation:outBlur .45s ease-in 2.15s forwards">'+PH("fromL","C")+'</text>'
                 '<text x="12" y="14.6" text-anchor="middle" style="font:700 7px Orbitron,sans-serif;fill:#FFD0D0;animation:dropIn .7s cubic-bezier(.2,.9,.2,1) 2.35s both">'+PH("toL","D")+'</text>')
    badge = ('<div style="position:absolute;left:50%%;top:%dpx;margin:-%dpx 0 0 -%dpx;transform:translateY(16px) scale(.95);opacity:.62;filter:drop-shadow(0 0 26px rgba(255,90,90,.45));animation:sinkDim .8s ease-in 2.1s both">' % (NYb, S // 2, S // 2) +
             badge_svg(S, [0, 1], inner_svg) + '</div>')
    top = '<div class="ab" style="top:%dpx">' % sz(ph, 62, 78) + ttl("RANK DOWN", "#FF8A8A", sz(ph, 34, 22), sz(ph, .6, .45), 2.5, "rgba(255,90,90,.7)") + '</div>'
    name = ('<div class="ab" style="top:%dpx">' % (NYb + S // 2 + sz(ph, 24, 22)) +
            T2('<div class="big sheen2 gl-r" style="font-size:@@F@@px;letter-spacing:.14em;padding-left:.14em;filter:drop-shadow(0 0 30px rgba(255,90,90,.55));animation:dropIn .7s cubic-bezier(.2,.9,.2,1) 2.9s both,breatheR 3.4s ease-in-out 3.7s infinite,sheen 3.6s ease-in-out 3.9s infinite">@@NM@@</div>', F=sz(ph, 76, 44), NM=PH("rankName", "WARRIOR")) +
            sub("RANK %s → RANK %s" % (PH("fromL", "C"), PH("toL", "D")), "#C5DAF0", sz(ph, 16, 13), 3.3, ".3em", "margin-top:14px") + '</div>')
    cont = '<div class="ab" style="top:%dpx">%s</div>' % (NYb + S // 2 + sz(ph, 190, 150), btn("3.9"))
    ex = (NYb) + (mid[1] - 12) * S / 24
    exx = (mid[0] - 12) * S / 24
    scene = T2(r"""(W, H) => {
    const K = W < 800 ? 0.45 : 1, P = K < 1 ? 0.78 : 1, CX = W / 2, NY = @@NY@@, EX = CX + (@@EXX@@), EY = (@@EY@@);
    const embers = (t, dt, a) => { if (a.rand() < dt * 16) a.mote(a.rand() * a.W, -10, { v: [-90, -30], life: [4, 8], size: [2 * P, 5 * P], rgb: '255,90,90' }); };
    return { still: { x: CX, y: NY, r: 330 * K, rgb: '255,60,60' }, counts: [],
      events: [
        { t: 0.0, s: 'rumble' }, { t: 1.0, s: 'glitch' }, { t: 1.15, s: 'glitch' }, { t: 1.35, s: 'glitch' }, { t: 1.55, s: 'glitch' }, { t: 1.8, s: 'glitch' },
        { t: 2.1, s: 'crack', fn: (a) => {
          a.flash(0.5, 0.6, '255,90,90', EX, EY); a.ring(EX, EY, { r0: 10, r1: 520 * K, dur: 1.3, w: 6 * P, rgb: '255,70,70', hex: true });
          a.spark(EX, EY, Math.round(160 * (K < 1 ? 0.7 : 1)), { speed: [140 * K, 700 * K], ang: [0, Math.PI], life: [1.0, 2.3], size: [3 * P, 9 * P], g: 1300 * K, drag: 0.35, rgb: '255,80,80', trail: 1 });
          a.spark(EX, EY, 40, { speed: [60 * K, 260 * K], life: [0.8, 1.6], size: [3 * P, 6 * P], g: 700 * K, drag: 0.6, rgb: '255,230,230' }); } },
        { t: 2.15, s: 'rumble' }, { t: 2.4, s: 'drop' }
      ],
      frame: (t, dt, a) => { embers(t, dt, a); if (t > 2.1 && a.rand() < dt * 22) a.mote(EX + (a.rand() - 0.5) * 90 * K, EY, { v: [-110, -30], life: [1.2, 2.4], size: [2 * P, 4 * P], rgb: '255,120,120' }); },
      draw: (t, g, a) => { const p = Math.min(1, t / 1.6); a.orb(CX, NY, 380 * K, '190,20,30', 0.1 * p * (0.9 + 0.1 * Math.sin(t * 2.2))); if (t > 1.0 && t < 2.1) a.orb(EX, EY, 70 * K, '255,60,60', 0.5 * ((t - 1.0) / 1.1)); },
      cam: (t) => { const k = t - 2.1; const e = k > 0 ? Math.exp(-k * 5) : 0; const pre = (t > 1.0 && t < 2.1) ? (t - 1.0) / 1.1 * 0.25 * Math.sin(t * 90) : 0;
        return { x: (Math.sin(t * 80) * 12 * e + pre * 6) * K, y: Math.cos(t * 70) * 9 * e * K, s: 1 - 0.06 * e }; } };
    }""", NY=NYb, EXX=("(PRM.mx - 12) * %d / 24" % S) if EXPORT else "%.2f" % (exx), EY=("%d + (PRM.my - 12) * %d / 24" % (NYb, S)) if EXPORT else "%.2f" % ex)
    return stage_html('<div class="vig"></div>' + badge + top + name + cont, extra="display:block"), scene, "", "SOUND: low rumble · stuttering glitch as the edge fails · crack and hard hit as it breaks · low drop as the rank falls", "rgba(10,2,4,.88)"

# ================================================================= 6 · CHEST REVEAL
def ev_chest(ph):
    cw = sz(ph, 290, 220); ch = int(cw * 0.8)
    NYc = sz(ph, 405, 330)
    svg = ('<svg width="%d" height="%d" viewBox="0 0 200 160" role="img" aria-label="Treasure chest" style="overflow:visible;animation:shake2 .9s linear .85s 1">' % (cw, ch) +
           '<defs><linearGradient id="bm" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#E4D4FF" stop-opacity=".9"/><stop offset="1" stop-color="#B794F6" stop-opacity="0"/></linearGradient></defs>'
           '<polygon points="64,74 136,74 230,-210 -30,-210" fill="url(#bm)" style="transform-origin:100px 74px;mix-blend-mode:screen;animation:beamIn 1.2s cubic-bezier(.2,.8,.2,1) 1.85s both"/>'
           '<rect x="30" y="72" width="140" height="70" fill="#0B2340" stroke="#B794F6" stroke-width="2"/><rect x="30" y="94" width="140" height="6" fill="#B794F6" opacity=".45"/>'
           '<rect x="94" y="88" width="12" height="18" fill="#061426" stroke="#B794F6" stroke-width="2"/>'
           '<g style="transform-origin:26px 72px;transform:rotate(-66deg);animation:lidOpen .75s cubic-bezier(.2,1.2,.3,1) 1.85s both"><path d="M26 72 V50 Q26 36 100 36 Q174 36 174 50 V72 Z" fill="#0B2340" stroke="#B794F6" stroke-width="2"/><rect x="26" y="58" width="148" height="6" fill="#B794F6" opacity=".45"/></g></svg>')
    top = '<div class="ab" style="top:%dpx">' % sz(ph, 80, 84) + ttl("SPECIAL QUEST COMPLETE", "#D5C0FF", sz(ph, 26, 15), sz(ph, .45, .26), 1.9, "rgba(183,148,246,.8)", "") + '</div>'
    chest = '<div style="position:absolute;left:50%%;top:%dpx;margin:-%dpx 0 0 -%dpx;filter:drop-shadow(0 0 36px rgba(183,148,246,.5))">%s</div>' % (NYc, ch // 2, cw // 2, svg)
    amt = ('<div class="ab" style="top:%dpx">' % (NYc + ch // 2 + sz(ph, 18, 14)) + sub("CHEST OPENED", "#C5DAF0", sz(ph, 14, 12), 2.1, ".3em") +
           T2('<div style="display:flex;align-items:center;justify-content:center;gap:14px;margin-top:6px;animation:fadeUp .5s ease-out 2.05s both"><span style="color:#B794F6;display:flex">@@C@@</span><div id="cht" class="big sheen2 gl-p" style="font-size:@@F@@px;padding:0 .04em;filter:drop-shadow(0 0 36px rgba(183,148,246,.7));animation:slamIn .7s cubic-bezier(.1,.9,.2,1) 2.0s both,breatheP 3.4s ease-in-out 3.2s infinite,sheen 3.6s ease-in-out 3.6s infinite">+@@AMT@@</div><span class="cap" style="letter-spacing:.24em">DR</span></div>', C=lic("coins", sz(ph, 54, 36)), F=sz(ph, 128, 88), AMT=PH("amt", 87)) +
           sub("CHEST RANGE %s TO %s DRACHMAE" % (PH("lo", 60), PH("hi", 120)), "#8FB4DB", sz(ph, 13, 11), 3.0, ".16em", "margin-top:10px;font-weight:500") +
           '<div style="margin-top:16px;animation:fadeUp .5s ease-out 3.3s both"><span class="lu-badge lu-badge--success">+'+PH("xp", 300)+' XP</span></div></div>')
    cont = '<div class="ab" style="top:%dpx">%s</div>' % (sz(ph, 792, 722), btn("3.7"))
    cn = "{ id: 'cht', t0: 2.05, dur: 1.2, from: 0, to: %s, pre: '+' }" % PS("amt", 87)
    coins = ", ".join("{ t: %.2f, fn: (a) => a.coin(CX, NY - 10 * K, %d, { ang: [-Math.PI / 2 - 0.75, -Math.PI / 2 + 0.75], speed: [520 * K, 1180 * K], g: 1500 * K, life: [1.5, 2.4], size: [5 * P, 9 * P] }) }" % (1.85 + i * 0.28, 26 - i * 4) for i in range(4))
    ticks = ", ".join("{ t: %.2f, s: 'coin' }" % (2.05 + i * 0.13) for i in range(9))
    ev = "{ t: 0.85, s: 'lock' }, { t: 1.05, s: 'lock' }, { t: 1.25, s: 'lock' }, " + coins + ", " + ticks + ", { t: 3.4, s: 'chime' }"
    scene = ascend(NYc, ti=1.85, rgb='183,148,246', lite='214,190,255', still='150,100,255', ring='183,148,246', rays_rgb='170,120,255', amp=1.1, punch=0.07, snd_after=(("shimmer", .1),), extra_ev=ev, counts=cn, rays_a=0.1)
    return stage_html(top + chest + amt + cont, extra="display:block"), scene, "", "SOUND: latch clicks while the chest shakes · hit and shimmer as the lid bursts · coin ticks as the amount counts up · chime", "rgba(8,3,22,.78)"

# ================================================================= 7 · POTION PURCHASE
def ev_buy(ph):
    w = sz(ph, 580, 340)
    body = (T2('<div style="padding:@@P@@px;text-align:left"><div style="display:flex;align-items:center;gap:16px"><div style="flex:none">@@RK@@</div><div style="flex:1"><div style="font:700 @@F@@px/1.2 Orbitron,sans-serif;letter-spacing:.08em">@@NM@@</div><div class="cap" style="margin-top:6px">@@LB@@</div></div></div>'
                '<div class="rw" style="margin-top:18px"><span class="cap">COST</span><b class="big" style="font-size:@@F2@@px;color:#FBBF24;text-shadow:0 0 22px rgba(251,191,36,.45)">−@@CO@@ DR</b></div>'
                '<div class="rw"><span class="cap">BALANCE</span><span style="display:flex;align-items:center;gap:10px"><span style="color:#00D9FF;display:flex">@@C@@</span><b id="cbal" class="big" style="font-size:@@F2@@px">@@BAL@@</b></span></div></div>',
                P=sz(ph, 28, 18), RK=("{{badge:%d}}" % sz(ph, 56, 44) if EXPORT else rk("B", sz(ph, 56, 44))), F=sz(ph, 18, 14), F2=sz(ph, 34, 26), C=lic("coins", sz(ph, 28, 22)),
                NM=PH("name", "2-HOUR GAMING SESSION"), LB=PH("label", "LEISURE · USE ANYTIME"), CO=PH("cost", 400), BAL=PH("balTo", 840)))
    window = ('<div style="position:relative;animation:glitchIn 1s steps(1,end) .3s both"><section class="lu-window lu-window--hero" style="width:%dpx;height:auto"><div class="lu-window__in" style="height:auto;background:rgba(6,20,38,.92)"><div class="lu-window__bar"><span>[ %s ]</span><span style="color:#FBBF24">%s</span></div>%s</div></section>' % (w, sz(ph, 'REWARD CONTRACT', 'CONTRACT'), sz(ph, 'DRAFT → SIGNED', 'SIGNED'), body) +
              '<div style="position:absolute;right:%dpx;bottom:-%dpx;width:%dpx;height:%dpx;border:3px solid #FBBF24;border-radius:50%%;display:flex;align-items:center;justify-content:center;font:900 %dpx/1 Orbitron,sans-serif;letter-spacing:.14em;color:#FBBF24;text-shadow:0 0 14px rgba(251,191,36,.6);box-shadow:0 0 24px rgba(251,191,36,.3),inset 0 0 14px rgba(251,191,36,.2);transform:rotate(-6deg);background:rgba(8,18,36,.55);animation:stampIn .55s cubic-bezier(.2,.9,.2,1) 1.3s both">SIGNED</div></div>'
              % (sz(ph, -6, -4), sz(ph, 78, 60), sz(ph, 112, 80), sz(ph, 112, 80), sz(ph, 17, 12)))
    slot_s = sz(ph, 96, 76); fx = sz(ph, -330, -120); fy = sz(ph, -90, -250)
    slot = ('<div style="display:flex;align-items:center;gap:@@G@@px;margin-top:@@M@@px;animation:fadeUp .5s ease-out 2.0s both"><div style="width:@@S@@px;height:@@S@@px;border:1px solid #2F8CFF72;background:rgba(11,35,64,.7);display:flex;align-items:center;justify-content:center;position:relative">'
            '<div style="--fx:@@FX@@px;animation:flyX 1.0s linear 2.35s both"><div style="--fy:@@FY@@px;color:#EAF4FF;display:flex;filter:drop-shadow(0 0 14px rgba(0,217,255,.8));animation:flyY 1.0s cubic-bezier(.4,0,.2,1) 2.35s both">@@FL@@</div></div></div>'
            '<div style="text-align:left"><div class="cap" style="letter-spacing:.24em">INVENTORY</div><div style="display:flex;align-items:center;gap:10px;margin-top:6px;color:#34D399;font:700 @@F@@px/1 Orbitron,sans-serif;letter-spacing:.14em;animation:fadeUp .5s ease-out 3.3s both">@@CK@@ADDED ×1</div></div></div>')
    slot = T2(slot, G=sz(ph, 20, 16), M=sz(ph, 26, 22), S=slot_s, FX=fx, FY=fy, FL=lic("flask", sz(ph, 44, 34), 1.7), F=sz(ph, 15, 13), CK=lic("check", 20, 2.5))
    inner = ttl("PURCHASE COMPLETE", "#8FE6FF", sz(ph, 26, 17), sz(ph, .5, .34), 1.1, "rgba(0,217,255,.8)") + '<div style="margin-top:%dpx">%s</div>' % (sz(ph, 24, 18), window) + slot + '<div style="margin-top:%dpx">%s</div>' % (sz(ph, 28, 22), btn("3.9"))
    ny = sz(ph, 385, 330)
    cn = "{ id: 'cbal', t0: 1.5, dur: 1.0, from: %s, to: %s, comma: true }" % (PS("balFrom", 1240), PS("balTo", 840))
    ev = ("{ t: 0.05, s: 'tone' }, { t: 0.3, s: 'glitch' }, { t: 0.48, s: 'glitch' }, { t: 1.3, s: 'stamp', fn: (a) => { a.flash(0.3, 0.45, '255,220,140', CX, NY); a.ring(CX, NY + 40 * K, { r0: 20 * K, r1: 360 * K, dur: 0.9, w: 4 * P, rgb: '251,191,36', hex: true }); a.spark(CX + 160 * K, NY + 60 * K, 50, { speed: [160 * K, 620 * K], life: [0.7, 1.5], size: [3 * P, 8 * P], g: 500 * K, drag: 0.9, rgb: '255,215,120', trail: 1 }); } }, "
          + ", ".join("{ t: %.2f, s: 'coin' }" % (1.5 + i * 0.16) for i in range(6)) +
          ", { t: 1.5, fn: (a) => a.coin(CX + 90 * K, NY + 150 * K, 18, { ang: [-Math.PI * 0.85, -Math.PI * 0.15], speed: [200 * K, 520 * K], g: 900 * K, life: [1.0, 1.8], size: [4 * P, 7 * P] }) }, "
          "{ t: 3.3, s: 'shimmer', fn: (a) => { a.ring(SLX, SLY, { r0: 6, r1: 140 * K, dur: 0.8, w: 3, rgb: '0,217,255' }); a.spark(SLX, SLY, 46, { speed: [100 * K, 460 * K], life: [0.6, 1.4], size: [3 * P, 7 * P], g: 260 * K, drag: 1.1, rgb: '140,235,255', trail: 1 }); } }, { t: 3.35, s: 'stamp' }")
    scene = ascend(ny, ti=1.3, amp=0.2, punch=0.04, rays_a=0.0, rays_n=6, snd_after=(), extra_ev=ev, counts=cn, vort=0.0, rise_at=-99, rgb='251,191,36', lite='255,215,120', still='0,150,255', ring='251,191,36')
    scene = scene.replace("{ t: -99, s: 'rise' },", "").replace("const K = W < 800", "const SLX = @@SLX@@, SLY = @@SLY@@; const K = W < 800").replace("@@SLX@@", str(sz(ph, 646, 128))).replace("@@SLY@@", str(sz(ph, 604, 552)))
    return stage_html(inner), scene, "", "SOUND: tone · glitch as the contract appears · stamp seal · coin ticks as the balance drops · soft thud and shimmer as the potion lands in Inventory", "rgba(2,8,23,.74)"

# ================================================================= 8 · POTION USE
def ev_use(ph):
    fw = sz(ph, 200, 150); fh = int(fw * 1.25)
    NYf = sz(ph, 360, 300)
    flask = ('<div style="position:absolute;left:50%%;top:%dpx;margin:-%dpx 0 0 -%dpx;animation:fadeIn .5s .15s both"><svg width="%d" height="%d" viewBox="0 0 64 80" role="img" aria-label="Potion bottle" style="overflow:visible;opacity:.2;transform:translateY(-10px) scale(.96);filter:drop-shadow(0 0 22px rgba(0,217,255,.55));animation:flaskLife 3.4s linear both">' % (NYf, fh // 2, fw // 2, fw, fh) +
             '<defs><clipPath id="cp"><path d="M26 6 V30 L10 62 Q6 72 16 72 H48 Q58 72 54 62 L38 30 V6 Z"/></clipPath></defs>'
             '<g clip-path="url(#cp)"><g style="animation:drainY 1.7s cubic-bezier(.5,0,.3,1) .5s both;transform:translateY(46px)"><rect x="-6" y="22" width="76" height="70" fill="#00D9FF" opacity=".55"/><g style="animation:sway 1.1s ease-in-out infinite"><ellipse cx="32" cy="22" rx="30" ry="2.4" fill="#8FF1FF" opacity=".85"/></g></g></g>'
             '<path d="M26 6 V30 L10 62 Q6 72 16 72 H48 Q58 72 54 62 L38 30 V6 Z" fill="none" stroke="#8FB4DB" stroke-width="2.2" stroke-linejoin="round"/><path d="M22 6 H42" stroke="#8FB4DB" stroke-width="2.4" stroke-linecap="round"/></svg></div>')
    css = "@keyframes flaskLife{0%,64%{opacity:1;transform:none}100%{opacity:.2;transform:translateY(-10px) scale(.96)}}"
    top = ('<div class="ab" style="top:%dpx"><div style="display:inline-flex;align-items:center;gap:14px;animation:fadeUp .6s ease-out .2s both">%s<div style="text-align:left"><div style="font:700 %dpx/1.2 Orbitron,sans-serif;letter-spacing:.1em">%s</div><div class="cap" style="margin-top:4px">%s · ×%s → ×%s</div></div></div></div>'
           % (sz(ph, 70, 80), ("{{badge:%d}}" % sz(ph, 44, 36) if EXPORT else rk("D", sz(ph, 44, 36))), sz(ph, 20, 16), PH("name", "COFFEE BREAK"), PH("cat", "REST"), PH("qFrom", 2), PH("qTo", 1)))
    grant_y = sz(ph, 560, 470)
    grant = ('<div class="ab" style="top:%dpx"><div style="display:flex;align-items:center;justify-content:center;gap:%dpx;%s">' % (grant_y, sz(ph, 18, 6), sz(ph, '', 'flex-direction:column;padding:0 16px')) +
             T2('<span style="color:#34D399;display:flex;filter:drop-shadow(0 0 20px rgba(52,211,153,.8));animation:stampIn .6s cubic-bezier(.2,.9,.2,1) 2.5s both">@@CK@@</span><div class="big sheen2 gl-g" style="font-size:@@F@@px;letter-spacing:.06em;filter:drop-shadow(0 0 34px rgba(52,211,153,.65));animation:slamIn .7s cubic-bezier(.1,.9,.2,1) 2.45s both,breatheG 3.4s ease-in-out 3.3s infinite,sheen 3.6s ease-in-out 3.6s infinite">PERMISSION GRANTED</div>', CK=lic("check", sz(ph, 64, 40), 2.6), F=sz(ph, 74, 36)) + '</div>' +
             sub(PH("rule", "30 MINUTES") + ". ENJOY IT.", "#C5DAF0", sz(ph, 17, 14), 3.0, ".24em", "margin-top:14px") + '</div>')
    cont = '<div class="ab" style="top:%dpx">%s</div>' % (sz(ph, 790, 700), btn("3.6"))
    bubbles = ("if (t > 0.3 && t < 2.1 && a.rand() < dt * 30) a.mote(CX + (a.rand() - 0.5) * 70 * K, NY + 30 * K + a.rand() * 40 * K, { v: [50, 120], life: [0.8, 1.6], size: [2 * P, 5 * P], rgb: '140,240,255' });"
               " if (t > 1.5 && t < 2.35 && a.rand() < dt * 90) a.seek(CX, NY - 40 * K, 1, { r: [120 * K, 320 * K], w: [4, 8], life: [0.6, 0.9], size: [2.5 * P, 5 * P], rgb: a.rand() < 0.4 ? '255,255,255' : '52,211,153' });")
    ev = "{ t: 0.3, s: 'tick' }, { t: 0.55, s: 'drop' }, { t: 1.5, s: 'whoosh' }, { t: 2.45, s: 'grant' }, { t: 2.5, s: 'stamp' }"
    scene = ascend(NYf, ti=2.45, rgb='52,211,153', lite='150,245,205', still='20,170,120', ring='52,211,153', rays_rgb='52,211,153', amp=0.95, punch=0.06, snd_after=(("shimmer", .15),), extra_ev=ev, extra_frame=bubbles, rays_a=0.07, vort=0.0, rise_at=-99)
    scene = scene.replace("{ t: -99, s: 'rise' },", "")
    return stage_html(flask + top + grant + cont, extra="display:block"), scene, css, "SOUND: glass clink · liquid drain · rising swirl as the vapour turns to energy · single clean confirm tone and stamp on PERMISSION GRANTED", "rgba(2,8,23,.78)"

# ================================================================= 9 - TITLE ACQUIRED
def hexs(k):
    return " ".join("%.2f,%.2f" % (12 + (x - 12) * k, 12 + (y - 12) * k) for x, y in PTS)

def ev_title(ph):
    """A new title was earned: a gold medallion stamps in, the title name slams in as large sheened type."""
    S = sz(ph, 150, 112)
    medal = ('<svg width="%d" height="%d" viewBox="0 0 24 24" role="img" aria-label="Title medal" style="overflow:visible;animation:stampIn .7s cubic-bezier(.2,.9,.2,1) 1.8s both,breatheA 3.4s ease-in-out 2.8s infinite">' % (S, S) +
             '<polygon points="%s" fill="#0B2340" stroke="#FBBF24" stroke-width=".7" stroke-linejoin="round"/>' % hexs(1) +
             '<polygon points="%s" fill="none" stroke="#FFE08A" stroke-width=".25" stroke-linejoin="round" opacity=".6"/>' % hexs(0.82) +
             '<path d="M12 6.6l1.6 3.4 3.7.5-2.7 2.6.7 3.7L12 15l-3.3 1.8.7-3.7L6.7 10.5l3.7-.5z" fill="#FBBF24" stroke="#FFF3C4" stroke-width=".25" stroke-linejoin="round"/></svg>')
    inner = (ttl("TITLE ACQUIRED", "#FFD36B", sz(ph, 30, 20), sz(ph, .55, .36), 1.85, "rgba(251,191,36,.8)") +
             '<div style="margin:%dpx 0 %dpx;filter:drop-shadow(0 0 34px rgba(251,191,36,.55))">%s</div>' % (sz(ph, 18, 12), sz(ph, 16, 12), medal) +
             T2('<div class="big sheen2 gl-a" style="font-size:@@F@@px;line-height:1.12;letter-spacing:.07em;padding:0 .07em;max-width:@@MW@@px;margin:0 auto;overflow-wrap:anywhere;filter:drop-shadow(0 0 40px rgba(251,191,36,.6));animation:slamIn .7s cubic-bezier(.1,.9,.2,1) 2.2s both,breatheA 3.4s ease-in-out 3.0s infinite,sheen 3.6s ease-in-out 3.4s infinite">@@NM@@</div>', F=sz(ph, 64, 32), MW=sz(ph, 1100, 340), NM=PH("name", "UNBROKEN")) +
             sub(PH("line", "FINISH EVERY DAILY QUEST 7 DAYS IN A ROW."), "#C5DAF0", sz(ph, 15, 12), 2.9, ".16em", "margin-top:16px;font-weight:500;max-width:%dpx;margin-left:auto;margin-right:auto" % sz(ph, 620, 320)) +
             sub("EQUIP IT FROM YOUR PROFILE.", "#8FB4DB", sz(ph, 12, 11), 3.15, ".24em", "margin-top:10px;font-weight:500") +
             '<div style="margin-top:%dpx">' % sz(ph, 30, 24) + btn("3.5") + '</div>')
    scene = ascend(sz(ph, 345, 295), ti=1.8, rgb='251,191,36', lite='255,226,140', still='250,180,30', ring='251,191,36', rays_rgb='255,200,60', amp=0.9, snd_after=(("shimmer", .15), ("bell", .35)), extra_ev="{ t: 1.82, s: 'stamp' }")
    return stage_html(inner), scene, "", "SOUND: rising whoosh while energy gathers · stamp and deep hit as the medal lands · shimmer · bell", "rgba(14,8,2,.78)"

BUILDERS = [
    ("R-E9-Quest-Complete", "Quest complete", ev_quest),
    ("R-E9-Level-Up", "Level up", ev_levelup),
    ("R-E9-Level-Down", "Level down", ev_leveldown),
    ("R-E9-Rank-Up", "Rank up", ev_rankup),
    ("R-E9-Rank-Down", "Rank down", ev_rankdown),
    ("R-E9-Chest", "Chest reveal", ev_chest),
    ("R-E9-Potion-Buy", "Potion purchase", ev_buy),
    ("R-E9-Potion-Use", "Potion use", ev_use),
    ("R-E9-Title-Acquired", "Title acquired", ev_title),
]

def build_one(name, fun, ph, cid):
    stage, scene, css, cues, scrim = fun(ph)
    W, H = (390, 844) if ph else (1440, 900)
    return dc_page("%s · %s" % (name, "Phone" if ph else "Desktop"), stage, scene, X3 + css, cues, scrim, cid, W, H, phone=ph)

def build():
    f = {}
    for i, (fn, name, fun) in enumerate(BUILDERS):
        f[fn + "-Desktop.dc.html"] = build_one(name, fun, False, "hx-ev%02d" % i)
        f[fn + "-Phone.dc.html"] = build_one(name, fun, True, "hx-ep%02d" % i)
    return f

if __name__ == "__main__":
    if "--harness" in sys.argv:
        hd = os.environ.get("HARNESS_DIR", ".")
        for i, (fn, name, fun) in enumerate(BUILDERS):
            for ph in (False, True):
                stage, scene, css, cues, scrim = fun(ph)
                W, H = (390, 844) if ph else (1440, 900)
                key = "%d%s" % (i, "p" if ph else "d")
                open(os.path.join(hd, "h_%s.html" % key), "w", encoding="utf-8").write(harness(stage, scene, X3 + css, scrim, W, H))
        print("harness ok")
    else:
        for n, t in build().items():
            open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
