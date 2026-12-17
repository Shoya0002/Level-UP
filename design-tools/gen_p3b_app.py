"""Shared helpers for Phase 3b app screens (Round E). Uses the extended design system (ds_r2) via BASE_CSS."""
import re
from gen_r5 import *
from gen_p3b_home import lic, topbar, avatar, LOGO
from ds_r2 import rank_svg, RANKS

def subvars(s):
    return re.sub(r"var\(--([a-z0-9-]+)\)", lambda m: M.get(m.group(1), m.group(0)), s)
def rk(letter, size=32):  # design-system rank badge with token values inlined
    return subvars(rank_svg(letter, size))
def T(s, **kw):
    for k, v in kw.items(): s = s.replace("@@%s@@" % k, v)
    return s
def coin(v, cls=""):
    return '<span class="lu-drach %s">%s<b>%s</b><small>DRACHMAE</small></span>' % (cls, lic("coins", 22), v)

APP_CSS = BASE_CSS + (
 ".cap{font:500 12px/16px 'Space Grotesk',sans-serif;letter-spacing:.2em;color:#8FB4DB;text-transform:uppercase}"
 ".tile{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;width:96px;height:56px;border-radius:8px;border:1px solid transparent;color:#8FB4DB;text-decoration:none}"
 ".tile span{font:500 12px/1 'Space Grotesk',sans-serif;letter-spacing:.14em}.tile.on{color:#00D9FF;background:rgba(0,217,255,.12);border-color:#00D9FF}"
 ".sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}"
 ".pv{height:32px;padding:0 12px;background:transparent;border:1px solid #2A4263;color:#8FB4DB;font:500 12px/1 'Space Grotesk',sans-serif;letter-spacing:.12em;cursor:pointer}.pv.on{border-color:#00D9FF;color:#00D9FF}.pv:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
)

def window(x, y, w, h, title, body, hero=False, bar_extra=""):
    return ('<section class="lu-window%s" style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx"><div class="lu-window__in"><div class="lu-window__bar"><span>[ %s ]</span><span>%s</span></div>'
            '<div style="position:absolute;left:1px;right:1px;top:45px;bottom:1px;overflow:auto">%s</div></div></section>') % (" lu-window--hero" if hero else "", x, y, w, h, title, bar_extra, body)

def strip(labels_var="views", caption="PREVIEW STATE (CANVAS ONLY)", n=4):
    return ('<div style="position:absolute;left:0;right:0;bottom:14px;display:flex;justify-content:center;align-items:center;gap:8px"><span class="cap" style="margin-right:6px">%s</span>'
            '<sc-for list="{{%s}}" as="v" hint-placeholder-count="%d"><button class="pv {{v.cls}}" onClick="{{v.pick}}">{{v.label}}</button></sc-for></div>') % (caption, labels_var, n)

def page_shell(inner, cid, W=1440, H=900, top=None, scrimcss="rgba(2,8,23,.55)", ox="0.5", mute=(40, 12), extra=""):
    top = topbar("quests") if top is None else top
    sc = '<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:%s;pointer-events:none"></div>' % scrimcss
    return ('<div style="position:relative;width:%dpx;height:%dpx;overflow:hidden;background:#020817;font-family:\'Space Grotesk\',system-ui,sans-serif;color:#EAF4FF">%s%s%s%s%s%s</div>'
            % (W, H, hex_import(cid, W, H, 'ox="%s" oy="0.4"' % ox), sc, top, inner, extra, MUTE_BTN(*mute)))

def topbar_active(active):
    return topbar(active)

def phone_bar(active="home"):
    tiles = ""
    for k, lab in [("market", "Market"), ("stats", "Stats"), ("home", "Home"), ("quests", "Quests"), ("profile", "Profile")]:
        on = k == active
        tiles += '<a class="ptile%s" href="#" aria-label="%s"%s>%s</a>' % (" on" if on else "", lab, ' aria-current="page"' if on else "", lic(k, 24))
    return ('<header style="position:absolute;left:0;top:0;width:390px;height:104px;background:rgba(2,8,23,.86);border-bottom:1px solid #2F8CFF47">'
            '<div style="position:absolute;left:16px;top:8px">%s</div>'
            '<div style="position:absolute;right:68px;top:0;height:48px;display:flex;align-items:center;gap:8px;color:#EAF4FF" aria-label="Drachmae balance"><span style="color:#00D9FF;display:flex">%s</span><span style="font:700 16px/1 Orbitron,sans-serif;font-variant-numeric:tabular-nums">1,240</span></div>'
            '<nav aria-label="Main" style="position:absolute;left:8px;right:8px;top:48px;display:flex;gap:6px">%s</nav></header>') % (LOGO.replace('width="40" height="40"', 'width="32" height="32"'), lic("coins", 20), tiles)
PHONE_TILE_CSS = (".ptile{display:flex;align-items:center;justify-content:center;flex:1;height:48px;border-radius:8px;border:1px solid transparent;color:#8FB4DB;text-decoration:none}"
                  ".ptile.on{color:#00D9FF;background:rgba(0,217,255,.12);border-color:#00D9FF}.ptile:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}")
