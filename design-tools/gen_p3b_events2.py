"""Phase 3b · overlays v2 · Round 1: LEVEL UP in 3 System directions (A System Notice, B Ascension, C Hex Gate)."""
import os, math
from gen_p3b_fx import *

CX = 720

def hexpts(r):
    return " ".join("%.2f,%.2f" % (r * math.cos(-math.pi / 2 + k * math.pi / 3), r * math.sin(-math.pi / 2 + k * math.pi / 3)) for k in range(6))

BTN = '<button class="evbtn2" @@CLICK@@ style="animation:fadeUp .6s cubic-bezier(.2,.8,.2,1) %ss both">Continue</button>'

MOTES = """const motes = (t, dt, a) => { if (a.rand() < dt * 22) a.mote(a.rand() * a.W, a.H + 12, { v: [28, 80], life: [5, 9], size: [2, 5], rgb: '0,217,255' }); };"""

# ===================================================================== A · System Notice
def dir_a():
    brk = ''.join('<i class="brk" style="%s;animation:brk%s .45s cubic-bezier(.2,.9,.3,1) 1.0s both"></i>' % (pos, k) for pos, k in
                  [("left:-16px;top:-16px;border-top-width:3px;border-left-width:3px", "D"), ("right:-16px;top:-16px;border-top-width:3px;border-right-width:3px", "C"),
                   ("left:-16px;bottom:-16px;border-bottom-width:3px;border-left-width:3px", "B"), ("right:-16px;bottom:-16px;border-bottom-width:3px;border-right-width:3px", "A")])
    inner = ('<div style="position:relative;width:660px;animation:glitchIn 1s steps(1,end) .3s both">' + brk +
             '<section class="lu-window lu-window--hero" style="height:auto"><div class="lu-window__in" style="height:auto;background:rgba(6,20,38,.9)">'
             '<div class="lu-window__bar"><span class="type">[ NOTIFICATION ]</span><span style="color:#00D9FF;animation:blink 1.6s infinite">●</span></div>'
             '<div style="position:relative;padding:34px 36px 38px;overflow:hidden"><div class="scan" style="animation:scan 1.1s ease-in .5s both,scan 5s linear 4s infinite"></div>'
             '<div class="big chrome" style="font-size:56px;letter-spacing:.16em;padding-left:.16em;animation:fadeUp .6s cubic-bezier(.2,.8,.2,1) 1.5s both">LEVEL UP!</div>'
             '<div style="display:flex;justify-content:center;align-items:center;margin:16px 0 8px;font:900 156px/1 Orbitron,sans-serif;color:#EAF4FF;filter:drop-shadow(0 0 26px rgba(0,217,255,.65));animation:pop .7s ease-out 2.45s both">'
             '<div style="animation:fadeIn .4s 1.9s both">1</div><div style="height:1em;overflow:hidden;animation:rollblur .75s ease-in-out 2.0s both"><div style="transform:translateY(-1em);animation:roll .75s cubic-bezier(.3,1.35,.4,1) 2.0s both"><div style="height:1em">4</div><div style="height:1em">5</div></div></div></div>'
             '<div class="cap" style="letter-spacing:.24em;color:#C5DAF0;animation:fadeUp .5s ease-out 2.7s both">YOU HAVE REACHED LEVEL 15</div>'
             '<div style="display:flex;gap:12px;justify-content:center;margin-top:20px;animation:fadeUp .5s ease-out 3.0s both"><span class="chipx">XP to next level <b style="color:#EAF4FF;margin-left:8px">520</b></span><span class="chipx">Total XP <b style="color:#EAF4FF;margin-left:8px">8,420</b></span></div>'
             '</div></div></section></div>' + BTN % "3.5")
    css = ".stage{gap:30px}"
    scene = ("(W, H) => { " + MOTES + """
    const CX = W / 2, NY = 425;
    return { still: { x: CX, y: NY, r: 300, rgb: '0,217,255' },
      events: [
        { t: 0.05, s: 'tone' }, { t: 0.3, s: 'glitch' }, { t: 0.43, s: 'glitch' }, { t: 0.6, s: 'glitch' },
        { t: 1.0, s: 'lock' }, { t: 1.1, s: 'tick' }, { t: 1.2, s: 'tick' }, { t: 1.3, s: 'tick' }, { t: 1.4, s: 'tick' },
        { t: 1.55, s: 'whoosh' }, { t: 2.0, s: 'tick' }, { t: 2.2, s: 'tick' },
        { t: 2.5, s: 'chime', fn: (a) => {
          a.ring(CX, NY, { r0: 40, r1: 460, dur: 1.2, w: 3, rgb: '0,217,255' }); a.ring(CX, NY, { r0: 20, r1: 300, dur: 0.85, w: 2, rgb: '160,235,255' });
          a.spark(CX, NY, 80, { speed: [160, 640], life: [0.7, 1.6], size: [5, 12], g: 300, drag: 1.1, rgb: '110,225,255', trail: 1 });
          a.flash(0.32, 0.55, '120,225,255', CX, NY); } },
        { t: 3.1, s: 'shimmer' }, { t: 3.0, fn: (a) => a.rays({ x: CX, y: NY, n: 7, len: 760, w: 0.035, rot: 0.05, rgb: '60,190,255', a: (t) => 0.1 * Math.min(1, (t - 3.0) / 1.2) }) }
      ],
      frame: (t, dt, a) => { motes(t, dt, a); if (t > 2.5 && a.rand() < dt * 18) a.mote(CX + (a.rand() - 0.5) * 360, NY + 90, { v: [40, 110], life: [1.8, 3.2], size: [2, 5], rgb: '140,230,255' }); },
      draw: (t, g, a) => { const p = Math.min(1, Math.max(0, (t - 1.4) / 1.2)); a.orb(CX, NY, 330, '0,150,255', 0.22 * p * (0.85 + 0.15 * Math.sin(t * 2))); },
      cam: (t) => ({ x: 0, y: 0, s: 1 + (t > 2.5 && t < 3.1 ? 0.022 * Math.sin((t - 2.5) / 0.6 * Math.PI) : 0) }) };
    }""")
    return stage_html(inner, extra=""), scene, css, "SOUND: low tone · glitch crackles as the window snaps in · bracket locks · tick per digit · bright chime when 15 lands · shimmer"

# ===================================================================== B · Ascension
def dir_b():
    inner = ('<div class="big" style="font-size:30px;letter-spacing:.55em;padding-left:.55em;color:#8FE6FF;text-shadow:0 0 24px rgba(0,217,255,.8);animation:spacing 1.3s cubic-bezier(.1,.8,.2,1) 1.85s both">LEVEL UP</div>'
             '<div style="position:relative;margin:6px 0 4px"><div class="big sheen" style="font-size:300px;letter-spacing:.02em;padding:0 .04em;filter:drop-shadow(0 0 50px rgba(0,217,255,.7));animation:slamIn .7s cubic-bezier(.1,.9,.2,1) 1.8s both,breathe 3.4s ease-in-out 2.6s infinite,sheen 3.6s ease-in-out 3.2s infinite">15</div></div>'
             '<div style="display:flex;align-items:center;gap:18px;font:600 15px/1 \'Space Grotesk\',sans-serif;letter-spacing:.3em;color:#C5DAF0;animation:fadeUp .6s ease-out 2.7s both"><span style="opacity:.6">LEVEL 14</span><span style="color:#00D9FF">→</span><span style="color:#EAF4FF">LEVEL 15</span></div>'
             '<div style="margin-top:14px;font:500 13px/1 \'Space Grotesk\',sans-serif;letter-spacing:.24em;color:#8FB4DB;animation:fadeUp .6s ease-out 2.95s both">NEXT LEVEL AT 520 XP</div>'
             '<div style="margin-top:34px">' + BTN % "3.4" + '</div>')
    scene = ("(W, H) => { " + MOTES + """
    const CX = W / 2, NY = 395;
    return { still: { x: CX, y: NY, r: 360, rgb: '0,170,255' },
      events: [
        { t: 0.0, s: 'rise' },
        { t: 1.8, s: 'impact', fn: (a) => {
          a.flash(0.7, 0.7, '210,245,255', CX, NY);
          a.ring(CX, NY, { r0: 40, r1: 820, dur: 1.5, w: 7, rgb: '0,217,255', hex: true }); a.ring(CX, NY, { r0: 20, r1: 520, dur: 1.0, w: 3, rgb: '200,245,255' }); a.ring(CX, NY, { r0: 10, r1: 300, dur: 0.7, w: 2, rgb: '255,255,255' });
          a.spark(CX, NY, 170, { speed: [220, 980], life: [0.9, 2.0], size: [4, 11], g: 420, drag: 0.9, rgb: '120,230,255', trail: 1 });
          a.spark(CX, NY, 60, { speed: [100, 420], life: [1.2, 2.4], size: [3, 7], g: -40, drag: 1.4, rgb: '255,255,255' });
          a.rays({ x: CX, y: NY, n: 18, len: 1100, w: 0.028, rot: 0.11, rgb: '70,200,255', a: (t) => (t < 1.8 ? 0 : 0.085 * Math.min(1, (t - 1.8) / 0.7) * (0.85 + 0.15 * Math.sin(t * 2.2))) }); } },
        { t: 1.95, s: 'shimmer' }, { t: 2.15, s: 'bell' }
      ],
      frame: (t, dt, a) => {
        motes(t, dt, a);
        if (t < 1.75) { const k = t / 1.75; if (a.rand() < dt * (50 + k * 260)) a.seek(CX, NY, 1 + (a.rand() * 3 | 0), { r: [260, 640], w: [2.2, 4.8], life: [0.9, 1.5], size: [2.5, 6.5], rgb: a.rand() < 0.3 ? '255,255,255' : '40,200,255' }); }
        if (t > 1.9 && a.rand() < dt * 34) a.mote(CX + (a.rand() - 0.5) * 520, NY + 150 + a.rand() * 120, { v: [60, 170], life: [1.6, 3.2], size: [2, 6], rgb: '120,225,255' }); },
      draw: (t, g, a) => { if (t < 1.8) { const p = t / 1.8; a.orb(CX, NY, 30 + 240 * p * p, '0,217,255', 0.1 + 0.6 * p); } else { a.orb(CX, NY, 440, '0,140,255', 0.16 * (0.9 + 0.1 * Math.sin(t * 2.4))); } },
      cam: (t) => { const k = t - 1.8; const e = k > 0 ? Math.exp(-k * 6.5) : 0; return { x: Math.sin(t * 95) * 11 * e, y: Math.cos(t * 83) * 7 * e, s: 1 + 0.085 * e }; } };
    }""")
    return stage_html(inner), scene, "", "SOUND: rising whoosh and sub-sweep while energy gathers · deep hit at impact · shimmer · bell"

# ===================================================================== C · Hex Gate
def dir_c():
    rings = ""
    specs = [(196, 3.0, "spin", 70, 0.25, 0.3), (164, 1.6, "spinr", 46, 0.0, 0.45), (128, 2.4, "spin", 28, 0.0, 0.6)]
    for r, w, sp, dur, d0, ds in specs:
        rings += ('<g style="--r:%sdeg;animation:lockSpin 1.5s cubic-bezier(.2,.8,.2,1) %ss both"><polygon points="%s" fill="none" stroke="#00D9FF" stroke-width="%s" pathLength="1" stroke-dasharray="1" style="animation:drawIn 1.0s cubic-bezier(.3,.8,.3,1) %ss both,lockIn .5s ease-out 1.4s both;filter:drop-shadow(0 0 8px rgba(0,217,255,.7))"/></g>' % ({"spin": 120, "spinr": -120}[sp] if r != 128 else 90, 0.1 + d0, hexpts(r), w, 0.2 + d0 + (ds - 0.3)))
    ticks = '<g style="animation:spinr 90s linear infinite"><polygon points="%s" fill="none" stroke="#2F8CFF" stroke-width="10" pathLength="1" stroke-dasharray="0.003 0.0147" opacity=".55" style="animation:fadeIn .8s 1.0s both"/></g>' % hexpts(178)
    dots = ''.join('<circle cx="%.1f" cy="%.1f" r="5" fill="#EAF4FF" style="filter:drop-shadow(0 0 7px #00D9FF);animation:fadeIn .3s %ss both"/>' % (196 * math.cos(-math.pi / 2 + k * math.pi / 3), 196 * math.sin(-math.pi / 2 + k * math.pi / 3), 1.0 + k * 0.06) for k in range(6))
    gate = ('<div style="position:relative;width:400px;height:400px;margin-bottom:10px"><svg width="400" height="400" viewBox="-205 -205 410 410" style="position:absolute;left:0;top:0;overflow:visible" aria-hidden="true">' + ticks + rings + dots + '</svg>'
            '<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><div class="big" style="position:absolute;font-size:150px;color:#EAF4FF;text-shadow:0 0 36px rgba(0,217,255,.65);opacity:0;animation:dissolve .6s ease-in 1.5s both">14</div>'
            '<div class="big" style="font-size:150px;color:#EAF4FF;text-shadow:0 0 40px rgba(0,217,255,.75);animation:materialize .7s cubic-bezier(.2,.9,.2,1) 1.75s both,breathe 3.2s ease-in-out 2.6s infinite">15</div></div></div>')
    pillar = ('<div style="position:absolute;left:50%;top:0;height:560px;width:150px;margin-left:-75px;pointer-events:none;mix-blend-mode:screen;-webkit-mask-image:linear-gradient(180deg,#000 62%,transparent);mask-image:linear-gradient(180deg,#000 62%,transparent);background:linear-gradient(90deg,rgba(0,217,255,0),rgba(0,217,255,.55) 40%,rgba(255,255,255,.95) 50%,rgba(0,217,255,.55) 60%,rgba(0,217,255,0));animation:pillar 1.6s cubic-bezier(.2,.8,.2,1) 1.6s both"></div>')
    win = ('<section class="lu-window lu-window--hero" style="width:560px;height:auto;animation:slideUp .6s cubic-bezier(.2,.9,.2,1) 2.4s both"><div class="lu-window__in" style="height:auto;background:rgba(6,20,38,.9)"><div class="lu-window__bar"><span>[ SYSTEM ]</span><span style="color:#00D9FF">LEVEL UP</span></div>'
           '<div style="padding:18px 28px 22px"><div style="font:700 17px/1.3 Orbitron,sans-serif;letter-spacing:.12em">YOU HAVE LEVELED UP.</div>'
           '<div style="display:flex;gap:12px;justify-content:center;margin-top:14px"><span class="chipx">Level <b style="color:#EAF4FF;margin-left:8px">14 → 15</b></span><span class="chipx">Next level <b style="color:#EAF4FF;margin-left:8px">520 XP</b></span></div></div></div></section>')
    inner = pillar + gate + win + '<div style="margin-top:22px">' + BTN % "3.1" + '</div>'
    scene = ("(W, H) => { " + MOTES + """
    const CX = W / 2, NY = 335;
    return { still: { x: CX, y: NY, r: 300, rgb: '0,190,255' },
      events: [
        { t: 0.05, s: 'tone' }, { t: 0.4, s: 'tick' }, { t: 0.75, s: 'tick' }, { t: 1.1, s: 'tick' }, { t: 1.4, s: 'lock', fn: (a) => { a.ring(CX, NY, { r0: 150, r1: 270, dur: 0.8, w: 3, rgb: '0,217,255', hex: true }); a.flash(0.18, 0.4, '120,225,255', CX, NY); } },
        { t: 1.6, s: 'whoosh', fn: (a) => {
          a.spark(CX, NY + 160, 130, { speed: [300, 1100], ang: [-Math.PI / 2 - 0.22, -Math.PI / 2 + 0.22], life: [0.7, 1.5], size: [3, 8], g: 0, drag: 0.5, rgb: '150,235,255', trail: 1 });
          a.flash(0.55, 0.5, '190,240,255', CX, NY); a.ring(CX, NY, { r0: 30, r1: 560, dur: 1.2, w: 5, rgb: '0,217,255', hex: true }); } },
        { t: 1.75, s: 'impact' }, { t: 1.9, s: 'shimmer' }, { t: 2.4, s: 'chime' }
      ],
      frame: (t, dt, a) => { motes(t, dt, a); if (t > 1.7 && a.rand() < dt * 40) a.mote(CX + (a.rand() - 0.5) * 300, NY + 150 + a.rand() * 80, { v: [70, 190], life: [1.2, 2.4], size: [2, 5], rgb: '150,235,255' }); },
      draw: (t, g, a) => { const p = Math.min(1, Math.max(0, (t - 1.2) / 0.7)); a.orb(CX, NY, 300, '0,160,255', 0.26 * p * (0.88 + 0.12 * Math.sin(t * 2.4))); },
      cam: (t) => { const k = t - 1.6; const e = k > 0 ? Math.exp(-k * 7) : 0; return { x: Math.sin(t * 90) * 6 * e, y: 0, s: 1 + 0.04 * e }; } };
    }""")
    return stage_html(inner, extra="padding-top:0"), scene, ".stage{gap:6px}@keyframes lockSpin{from{transform:rotate(var(--r,90deg))}}@keyframes dissolve{0%{opacity:1;filter:blur(0)}100%{opacity:0;filter:blur(14px);transform:translateY(-30px)}}", "SOUND: soft tone · a click as each ring locks · whoosh as the pillar fires · deep hit as 15 materialises · chime when the window lands"

DIRS = [
    ("R-E10-LevelUp-A.dc.html", "A · System Notice", dir_a),
    ("R-E10-LevelUp-B.dc.html", "B · Ascension", dir_b),
    ("R-E10-LevelUp-C.dc.html", "C · Hex Gate", dir_c),
]

def build():
    f = {}
    for i, (fn, name, fun) in enumerate(DIRS):
        stage, scene, css, cues = fun()
        f[fn] = dc_page("Level Up · " + name, stage, scene, css, cues, cid="hx-lu%02d" % i)
    return f

if __name__ == "__main__":
    for n, t in build().items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
    import sys
    if "--harness" in sys.argv:
        hd = os.environ.get("HARNESS_DIR", ".")
        for i, (fn, name, fun) in enumerate(DIRS):
            stage, scene, css, cues = fun()
            open(os.path.join(hd, "h_%s.html" % "ABC"[i]), "w", encoding="utf-8").write(harness(stage, scene, css))
            print("harness", "ABC"[i])
