"""Phase 3b · final pass — 'Approved screens · App': copies of the approved final screens (5 tabs x desktop/phone) whose top-bar tabs link to each other,
so Play can walk Market -> Stats -> Home -> Quests -> Profile."""
import os, re, json, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "canvas", "project")
TABS = [("Market", "R-E6-Market-%s", "Market"), ("Stats", "R-E7-Stats-%s", "Stats"), ("Home", "R-C-%s", "Home"), ("Quests", "R-E3-Daily-%s", "Quests"), ("Profile", "R-E8-Profile-%s", "Profile")]
DEV = [("Desktop", "tile", 1440, 900, 1520), ("Phone", "ptile", 390, 844, 470)]

def target(tab, dev): return "App-%s-%s.dc.html" % (tab, dev)

def build():
    files, boards, n = {}, [], 0
    for di, (dev, cls, w, h, step) in enumerate(DEV):
        for ti, (tab, pat, label) in enumerate(TABS):
            src = open(os.path.join(OUT, (pat % dev) + ".dc.html"), encoding="utf-8").read()
            for (t2, _, _) in TABS:
                src, c = re.subn(r'(<a class="%s[^"]*") href="#"( aria-label="%s")' % (cls, t2), r'\1 href="%s"\2' % target(t2, dev), src)
                assert c == 1, (tab, dev, t2, c)
            src, c = re.subn(r'cid="hx-[^"]*"', 'cid="hx-app%02d"' % n, src); assert c >= 1, (tab, dev)
            src = re.sub(r"<title>[^<]*</title>", "<title>App · %s · %s</title>" % (tab, dev), src, 1)
            files[target(tab, dev)] = src
            boards.append((target(tab, dev), ti * step, di, w, h, "%s · %s (play it: tap the tabs)" % (tab, dev)))
            n += 1
    return files, boards

if __name__ == "__main__":
    files, boards = build()
    for k, v in files.items(): open(os.path.join(OUT, k), "w", encoding="utf-8", newline="\n").write(v)
    print(len(files), "files")
