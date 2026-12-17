"""Phase 3b · Round E.1 — Daily Report (perfect / partial / failed day; desktop + phone)."""
import json, os
from gen_p3b_app import *

CHECK = lic("check", 16, 2.25)
def seg(n, on_to, lose=0, gain=0, total=25):
    """n = segments before; gain adds lit (new) segments, lose marks lost segments (red ghost)."""
    out = ""
    for i in range(total):
        cls = ""
        if i < n - lose: cls = "on"
        elif i < n: cls = "risk"
        if gain and n <= i < n + gain: cls = "on"
        out += '<i class="%s"></i>' % cls
    return '<div class="lu-xp" role="img" aria-label="XP change">%s</div>' % out

QS = [("C", "Morning workout", 40, 20), ("D", "Read 20 pages", 25, 12), ("D", "Budget review", 25, 12), ("E", "Inbox zero", 10, 5)]

DAYS = {
 "perfect": dict(head="ALL QUESTS COMPLETED", headc="#34D399", icon="check", done=[1, 1, 1, 1], date="TUE 15 DEC", c=4, f=0, xp="+100", xpc="#34D399", dr="+49",
                 before=(340, 500), after=(440, 500), lv=("14", "14"), bar=(17, 0, 4), note=None, banner=None),
 "partial": dict(head="3 OF 4 COMPLETED", headc="#EAF4FF", icon="alert", done=[1, 1, 0, 1], date="TUE 15 DEC", c=3, f=1, xp="+50", xpc="#34D399", dr="+37",
                 before=(40, 500), after=(90, 500), lv=("14", "14"), bar=(2, 0, 2), note=None,
                 banner=("w", "LEVEL DOWN RISK  ·  ONLY 90 XP BEFORE LEVEL 13", "Complete today's quests to build a buffer.")),
 "failed": dict(head="ALL QUESTS FAILED", headc="#FF6B6B", icon="alert", done=[0, 0, 0, 0], date="TUE 15 DEC", c=0, f=4, xp="−100", xpc="#FF6B6B", dr="+0",
                before=(40, 500), after=(440, 500), lv=("14", "13"), bar=(2, 2, 0), note=None,
                banner=("d", "PENALTY APPLIED  ·  −100 XP  ·  LEVEL 14 → LEVEL 13", "Your streak of misses cost a level. Complete today's quests to climb back.")),
}

def report(kind, phone, cid, ttl):
    d = DAYS[kind]
    W, H = (390, 844) if phone else (1440, 900)
    css = APP_CSS + (
        ".rr{display:flex;align-items:center;gap:14px;height:%dpx;padding:0 16px;background:#0B234080;border:1px solid #2F8CFF47;border-left:3px solid %%s;margin-bottom:6px}" % (46 if phone else 52) +
        ".rr .n{flex:1;min-width:0;font:600 %dpx/22px 'Space Grotesk',sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#EAF4FF;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}" % (14 if phone else 16) +
        ".rr .x{font:700 %dpx/1 Orbitron,sans-serif;letter-spacing:.06em;font-variant-numeric:tabular-nums;min-width:64px;text-align:right}" % (14 if phone else 16) +
        ".stat{flex:1;padding:14px 16px;background:#0B234080;border:1px solid #2F8CFF47;min-width:0}.stat b{display:block;margin-top:8px;font:700 %dpx/1 Orbitron,sans-serif;letter-spacing:.06em;font-variant-numeric:tabular-nums}" % (22 if phone else 28))
    rows = ""
    for (r, n, xp, _), ok in zip(QS, d["done"]):
        col = "#34D399" if ok else "#FF6B6B"
        badge = ('<span class="lu-badge lu-badge--success">%s Complete</span>' % lic("check", 12, 2.5)) if ok else ('<span class="lu-badge lu-badge--danger">%s Failed</span>' % lic("x", 12, 2.5))
        if phone: badge = '<span class="sr">%s</span>%s' % ("complete" if ok else "failed", lic("check", 16, 2.25) if ok else lic("x", 16, 2.25))
        rows += ('<div class="rr" style="border-left-color:%s;%s"><span class="lu-quest__rk" style="width:28px;height:28px;font-size:13px">%s</span><span class="n" style="%s">%s</span>%s<span class="x" style="color:%s">%s%d</span></div>'
                 % (col, "" if ok else "background:#FF6B6B24;", r, "" if ok else "color:#EAF4FF", n, ('<span style="color:%s;display:flex">%s</span>' % (col, badge)) if phone else badge, col, "+" if ok else "−", xp))
    b = d["banner"]
    banner = ""
    if b:
        cls = "d" if b[0] == "d" else "w"
        col = "#FF6B6B" if b[0] == "d" else "#FBBF24"
        bg = "rgba(255,107,107,.08)" if b[0] == "d" else "rgba(251,191,36,.08)"
        banner = ('<div role="%s" style="margin-top:12px;padding:12px 16px;border:1px solid %s;background:%s"><div style="display:flex;align-items:center;gap:10px;color:%s;font:600 %dpx/18px \'Space Grotesk\',sans-serif;letter-spacing:.12em">%s<span>%s</span></div>'
                  '<div style="margin-top:6px;font:400 14px/20px \'Space Grotesk\',sans-serif;color:#C5DAF0;padding-left:28px">%s</div></div>') % ("alert" if b[0] == "d" else "status", col, bg, col, 12 if phone else 13, svg("alert", 18), b[1], b[2])
    n_before, n_after = d["bar"][0], d["bar"][0]
    stats = ('<div style="display:flex;gap:%dpx;%s">' % (8 if phone else 12, "flex-wrap:wrap" if phone else "") +
             ''.join('<div class="stat"%s><div class="cap">%s</div><b style="color:%s">%s</b></div>' % (' style="flex:1 1 calc(50% - 4px)"' if phone else "", lab, col, val) for lab, col, val in [
                 ("Completed", "#34D399" if d["c"] else "#EAF4FF", "%d / 4" % d["c"]), ("Failed", "#FF6B6B" if d["f"] else "#EAF4FF", str(d["f"])),
                 ("XP change", d["xpc"], d["xp"]), ("Drachmae", "#EAF4FF", d["dr"])]) + '</div>')
    lvl = ('<span style="color:#EAF4FF">LEVEL %s</span>' % d["lv"][0]) if d["lv"][0] == d["lv"][1] else ('<span style="color:#FF6B6B">LEVEL %s → LEVEL %s</span>' % d["lv"])
    xpbar = ('<div style="margin-top:16px"><div style="display:flex;justify-content:space-between;margin-bottom:8px" class="cap"><span>XP  <b style="color:#EAF4FF;font-weight:600">%d → %d</b> / 500</span><span>%s</span></div>%s</div>'
             % (d["before"][0], d["after"][0], lvl, seg(d["bar"][0], 0, lose=d["bar"][1], gain=d["bar"][2])))
    head = ('<div style="display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:16px"><h1 style="margin:0;display:flex;align-items:center;gap:12px;font:700 %dpx/1.2 Orbitron,sans-serif;letter-spacing:.1em;color:%s">%s%s</h1>%s</div>'
            % (18 if phone else 26, d["headc"], ('<span style="display:flex">%s</span>' % svg(d["icon"], 26 if not phone else 22, 2)) if d["icon"] != "check" else lic("check", 28, 2.25), d["head"],
               '' if phone else '<span class="cap">DAY ENDED %s · 12:00 AM</span>' % d["date"]))
    btn = '<button class="lu-btn lu-btn--block" autofocus>Acknowledge</button>'
    if phone:
        body = '<div style="padding:16px 14px 110px">%s%s%s<div style="margin-top:16px">%s</div>%s</div>' % (head, stats, xpbar, rows, banner)
        win = window(16, 24, 358, 804, "DAILY REPORT", body, True, '<span class="cap" style="letter-spacing:.1em">%s</span>' % d["date"])
        foot = '<div style="position:absolute;left:16px;right:16px;bottom:40px;z-index:3;padding:12px 0 0;background:linear-gradient(180deg,rgba(2,8,23,0),#061426 30%%)">%s</div>' % btn
        inner = win + foot
    else:
        body = '<div style="padding:28px 32px">%s%s%s<div style="margin-top:16px">%s</div>%s<div style="margin-top:24px">%s</div></div>' % (head, stats, xpbar, rows, banner, btn)
        inner = '<div class="fu">%s</div>' % window(280, 80, 880, 740, "DAILY REPORT", body, True)
    sc = '<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:rgba(2,8,23,.6);pointer-events:none"></div>'
    html = ('<div style="position:relative;width:%dpx;height:%dpx;overflow:hidden;background:#020817;font-family:\'Space Grotesk\',system-ui,sans-serif;color:#EAF4FF">%s%s%s%s</div>'
            % (W, H, hex_import(cid, W, H, 'ox="0.5" oy="0.45"'), sc, inner, MUTE_BTN(20 if phone else 40, 20 if phone else 36)))
    html = html.replace("border-left:3px solid %s", "")
    css = css.replace("border-left:3px solid %s;", "border-left:3px solid #00D9FF;")
    logic = "class Component extends DCLogic {\n  renderVals() {\n    %s\n    return { %s };\n  }\n}" % (MUTE_JS, MUTE_VALS)
    return doc(ttl, W, H, css, html, logic)

def build():
    files, B = {}, []
    names = {"perfect": "Perfect day", "partial": "Partial day", "failed": "Failed day"}
    for i, k in enumerate(("perfect", "partial", "failed")):
        fn = "R-E1-%s-Desktop.dc.html" % k.capitalize()
        files[fn] = report(k, False, "hx-e1d%d" % i, "Daily Report · " + names[k])
        B.append((fn, 1520 * i, 1440, 900, "Daily Report · %s · desktop" % names[k], True))
    for i, k in enumerate(("perfect", "partial", "failed")):
        fn = "R-E1-%s-Phone.dc.html" % k.capitalize()
        files[fn] = report(k, True, "hx-e1p%d" % i, "Daily Report · " + names[k] + " · phone")
        B.append((fn, 470 * i, 390, 844, "Daily Report · %s · phone" % names[k], True))
    return files, B

if __name__ == "__main__":
    files, B = build()
    for n, t in files.items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
