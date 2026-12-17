"""Phase 3b · Round E.6b — Stats final (picked B · Dashboard rows): desktop live, new player, domain sheet, day sheet; phone x4."""
import re, os, json
import gen_p3b_stats as S
from gen_p3b_stats import *

PHONE_CSS = (".dm{flex-wrap:wrap;height:auto;padding:12px 14px;gap:8px 12px}.dm .nm{flex:1;width:auto}.dm .lu-xp{order:9;flex:1 1 100%!important}.dm .xt{width:auto}"
 ".gcol{grid-template-rows:repeat(7,20px);gap:3px}.gc{width:20px;height:20px}"
 ".lr{grid-template-columns:32px 1fr;row-gap:6px;padding:12px 0;min-height:0}.lr>span:nth-child(3){grid-column:2}.lr>div:nth-child(4){grid-column:2;text-align:left!important}"
 ".hr{flex-wrap:wrap;padding:10px 0;gap:6px 12px;min-height:0}"
 ".scr{top:104px;padding:12px 16px 72px}")

def phone_page(cid, ttl, strip_on=False, view="default", sheet="", dom=0, day=None):
    P = json.dumps({"view": view, "sheet": sheet, "dom": dom, "day": day, "tip": None, "fout": "All", "frank": "All"})
    blocks = master(phone=True) + radar() + domains() + gridblock() + logblock() + histblock()
    blocks = re.sub(r"padding:(\d+)px 24px", r"padding:\1px 14px", blocks)
    blocks = blocks.replace("repeat(7,24px);gap:4px;font:500 11px/24px", "repeat(7,20px);gap:3px;font:500 11px/20px")
    blocks = blocks.replace('class="lg" style="margin-top:14px;gap:18px"', 'class="lg" style="margin-top:14px;gap:8px 16px;flex-wrap:wrap"')
    blocks = blocks.replace('<div class="lu-window__bar">', '<div class="lu-window__bar" style="padding:0 14px">')
    inner = '<div class="scr"><div style="display:flex;flex-direction:column;gap:16px">' + blocks + '</div></div>'
    sh = (S.DOMAIN_SHEET + S.DAY_SHEET).replace('<aside class="lu-sheet"', '<aside class="lu-sheet lu-sheet--bottom"')
    inner += '<div style="position:absolute;left:0;top:0;width:390px;height:844px;pointer-events:none"><div style="position:absolute;left:0;top:0;width:390px;height:844px;pointer-events:auto">' + sh + '</div></div>'
    if strip_on: inner += strip("views", "STATE (CANVAS ONLY)", 2)
    shell = page_shell(inner, cid, W=390, H=844, top=phone_bar("stats"), scrimcss="rgba(2,8,23,.6)", mute=(8, 0))
    return doc(ttl, 390, 844, S.CSS + PHONE_CSS, shell, S.SLOGIC.replace("@@P@@", P))

def desk(cid, ttl, strip_on=False, **kw):
    return S.page("B", cid, ttl, strip_on=strip_on, **kw)

SPEC = [
 ("R-E7-Stats-Desktop.dc.html", lambda c: desk(c, "Stats · Desktop", True), "Stats · Desktop (final, try it: states at the bottom)", True, 0, 0),
 ("R-E7-Stats-New.dc.html", lambda c: desk(c, "Stats · New player", False, view="new"), "Stats · New player (no data yet)", False, 1, 0),
 ("R-E7-Stats-Domain.dc.html", lambda c: desk(c, "Stats · Domain details", False, sheet="domain", dom=1), "Stats · Domain details sheet", False, 2, 0),
 ("R-E7-Stats-Day.dc.html", lambda c: desk(c, "Stats · Day details", False, sheet="day", day=40), "Stats · Day details sheet", False, 3, 0),
 ("R-E7-Stats-Phone.dc.html", lambda c: phone_page(c, "Stats · Phone", True), "Stats · Phone (try it)", True, 0, 1),
 ("R-E7-Stats-PhoneNew.dc.html", lambda c: phone_page(c, "Stats · Phone new player", False, view="new"), "Stats · Phone · new player", False, 1, 1),
 ("R-E7-Stats-PhoneDomain.dc.html", lambda c: phone_page(c, "Stats · Phone domain details", False, sheet="domain", dom=1), "Stats · Phone · domain details", False, 2, 1),
 ("R-E7-Stats-PhoneDay.dc.html", lambda c: phone_page(c, "Stats · Phone day details", False, sheet="day", day=40), "Stats · Phone · day details", False, 3, 1),
]

def build():
    f = {}
    for i, (fn, fun, *_r) in enumerate(SPEC):
        f[fn] = fun("hx-e8%02d" % i)
    return f

if __name__ == "__main__":
    for n, t in build().items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
