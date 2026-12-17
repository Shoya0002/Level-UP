"""Phase 3b · Round D — design system extension (app shell, progress, quests, market, overlays). Imported by gen_ds.py."""

RANKS = [("E", "Peasant", 1), ("D", "Warrior", 2), ("C", "Knight", 3), ("B", "King", 4), ("A", "Monarch", 5), ("S", "Shadow Monarch", 6)]
PTS = [(12, 1.5), (21.5, 7), (21.5, 17), (12, 22.5), (2.5, 17), (2.5, 7)]

def rank_svg(letter, size=32, label=True):
    n = [r for r in RANKS if r[0] == letter][0][2]
    edges = "".join('<line x1="%s" y1="%s" x2="%s" y2="%s" style="stroke:var(--accent)" stroke-width="2" stroke-linecap="round"/>' % (PTS[i][0], PTS[i][1], PTS[(i + 1) % 6][0], PTS[(i + 1) % 6][1]) for i in range(n))
    poly = " ".join("%s,%s" % p for p in PTS)
    fill = "var(--accent-fill)" if letter == "S" else "var(--bg-panel)"
    return ('<svg class="lu-rank%s" width="%d" height="%d" viewBox="0 0 24 24" role="img" aria-label="Rank %s"><polygon points="%s" style="fill:%s;stroke:var(--border-disabled)" stroke-width="1.6"/>%s'
            '<text x="12" y="16" text-anchor="middle" style="font:700 11px var(--font-display);fill:var(--text-primary)">%s</text></svg>') % (" lu-rank--s" if letter == "S" else "", size, size, letter, poly, fill, edges, letter)

CSS_ADD = r"""
/* =========================================================== app shell / progress / quests / market / overlays (Phase 3b) */
/* ---- system window ---- */
.lu-window{position:relative;background:var(--border-window);clip-path:polygon(0 0,calc(100% - 18px) 0,100% 18px,100% 100%,18px 100%,0 calc(100% - 18px))}
.lu-window__in{margin:1px;background:var(--bg-window);clip-path:polygon(0 0,calc(100% - 17px) 0,100% 17px,100% 100%,17px 100%,0 calc(100% - 17px));height:calc(100% - 2px)}
.lu-window__bar{display:flex;align-items:center;justify-content:space-between;height:44px;padding:0 var(--space-6);border-bottom:1px solid var(--border-subtle);background:var(--bg-panel);font:700 13px/18px var(--font-display);letter-spacing:.18em;text-transform:uppercase;color:var(--accent)}
.lu-window__body{padding:var(--space-6)}
.lu-window--hero{filter:drop-shadow(0 0 22px rgba(0,217,255,.22))}

/* ---- top-bar nav tile ---- */
.lu-tile{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;width:96px;height:56px;border-radius:var(--radius-md);border:1px solid transparent;background:transparent;color:var(--text-muted);text-decoration:none;cursor:pointer;transition:color var(--dur-hover) var(--ease-standard),background var(--dur-hover) var(--ease-standard)}
.lu-tile span{font:500 12px/1 var(--font-body);letter-spacing:.14em;text-transform:uppercase}
.lu-tile:hover,.lu-tile.is-hover{color:var(--text-primary);background:rgba(47,140,255,.1)}
.lu-tile[aria-current="page"],.lu-tile.is-active{color:var(--accent);background:var(--accent-fill);border-color:var(--accent)}
.lu-tile:focus-visible,.lu-tile.is-focus{outline:2px solid var(--focus-ring);outline-offset:2px}
.lu-tile--icon{width:auto;flex:1;height:48px}.lu-tile--icon span{display:none}

/* ---- rank badge ---- */
.lu-rank{flex:none}.lu-rank--s{filter:drop-shadow(0 0 8px rgba(0,217,255,.5))}

/* ---- drachmae ---- */
.lu-drach{display:inline-flex;align-items:center;gap:var(--space-2);color:var(--text-primary)}
.lu-drach svg{color:var(--accent)}
.lu-drach b{font:700 18px/1 var(--font-display);letter-spacing:.06em;font-variant-numeric:tabular-nums}
.lu-drach small{font:500 12px/1 var(--font-body);letter-spacing:.14em;color:var(--text-muted)}
.lu-drach--lg b{font-size:28px}.lu-drach--sm b{font-size:15px}
.lu-need{display:inline-flex;align-items:center;gap:6px;font:500 13px/18px var(--font-body);letter-spacing:.12em;text-transform:uppercase;color:var(--warning)}

/* ---- xp bar ---- */
.lu-xp{display:flex;gap:3px;height:14px}
.lu-xp i{display:block;flex:1;height:100%;background:var(--bg-panel);border:1px solid var(--border-disabled)}
.lu-xp i.on{background:var(--accent);border-color:var(--accent)}
.lu-xp i.warn{background:var(--warning-ghost);border-color:var(--warning)}
.lu-xp i.risk{background:var(--danger-ghost);border-color:var(--danger)}
.lu-xp--sm{height:10px}
.lu-xp__meta{display:flex;justify-content:space-between;margin-top:var(--space-2);font:500 12px/16px var(--font-body);letter-spacing:.2em;text-transform:uppercase;color:var(--text-muted)}
.lu-xp__meta b{color:var(--text-primary);font-weight:600}.lu-xp__meta .max{color:var(--accent)}

/* ---- press and hold ---- */
.lu-hold{position:relative;overflow:hidden;display:inline-flex;align-items:center;justify-content:center;width:208px;height:48px;padding:0;background:var(--bg-deep);border:1px solid var(--accent);border-radius:var(--radius-none);color:var(--accent);font:600 12px/1 var(--font-body);letter-spacing:.16em;text-transform:uppercase;cursor:pointer;touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}
.lu-hold__fill{position:absolute;left:0;top:0;bottom:0;width:var(--p,0%);background:var(--accent-fill-hover);transition:width var(--dur-hover) ease-out}
.lu-hold__label{position:relative}
.lu-hold:hover,.lu-hold.is-hover{background:var(--accent-fill)}
.lu-hold:focus-visible,.lu-hold.is-focus{outline:2px solid var(--focus-ring);outline-offset:2px}
.lu-hold.is-holding .lu-hold__fill{transition:width var(--dur-hold) linear}
.lu-hold.is-next{background:var(--accent);color:var(--bg-midnight)}.lu-hold.is-next .lu-hold__fill{background:rgba(2,8,23,.32)}
.lu-hold.is-next:hover{background:var(--accent-neon)}
.lu-hold.is-denied{animation:lu-shake .3s ease-in-out}
.lu-hold:disabled{color:var(--text-disabled);border-color:var(--border-disabled);background:transparent;cursor:not-allowed}
.lu-done{display:inline-flex;align-items:center;justify-content:center;gap:var(--space-2);width:208px;height:48px;color:var(--success);font:600 12px/1 var(--font-body);letter-spacing:.16em;text-transform:uppercase}
@keyframes lu-shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}

/* ---- badges ---- */
.lu-badge{display:inline-flex;align-items:center;gap:6px;height:24px;padding:0 var(--space-2);border:1px solid var(--border-control);background:transparent;color:var(--text-secondary);font:600 12px/1 var(--font-body);letter-spacing:.14em;text-transform:uppercase}
.lu-badge--success{color:var(--success);border-color:var(--success);background:var(--success-soft)}
.lu-badge--warning{color:var(--warning);border-color:var(--warning);background:var(--warning-soft)}
.lu-badge--danger{color:var(--danger);border-color:var(--danger);background:var(--danger-soft)}
.lu-badge--special{color:var(--special);border-color:var(--special);background:var(--special-soft)}
.lu-badge--neutral{color:var(--text-muted);border-color:var(--border-disabled)}

/* ---- countdown ---- */
.lu-count{display:inline-flex;align-items:center;gap:var(--space-2);font:500 12px/16px var(--font-body);letter-spacing:.2em;text-transform:uppercase;color:var(--text-muted)}
.lu-count b{font:700 16px/1 var(--font-display);letter-spacing:.08em;font-variant-numeric:tabular-nums;color:var(--text-primary)}
.lu-count.is-warn,.lu-count.is-warn b{color:var(--warning)}.lu-count.is-over,.lu-count.is-over b{color:var(--danger)}

/* ---- quest card ---- */
.lu-quest{display:flex;align-items:center;gap:var(--space-4);min-height:76px;padding:0 var(--space-5);background:var(--bg-row);border:1px solid var(--border-subtle);border-left:3px solid var(--accent)}
.lu-quest__rk{display:inline-flex;align-items:center;justify-content:center;flex:none;width:32px;height:32px;border:1px solid var(--border-control);font:700 14px/1 var(--font-display);color:var(--text-primary)}
.lu-quest__name{flex:1;min-width:0;font:600 17px/24px var(--font-body);letter-spacing:.1em;text-transform:uppercase;color:var(--text-primary)}
.lu-quest__meta{display:flex;align-items:center;gap:var(--space-3);margin-top:4px}
.lu-quest__xp{width:92px;text-align:right;font:700 16px/1 var(--font-display);letter-spacing:.06em;font-variant-numeric:tabular-nums;color:var(--text-primary)}
.lu-quest.is-done{border-left-color:var(--border-disabled)}
.lu-quest.is-done .lu-quest__name,.lu-quest.is-done .lu-quest__xp{color:var(--text-muted);text-decoration:line-through;text-decoration-color:var(--border-control)}
.lu-quest.is-failed{border-left-color:var(--danger);background:var(--danger-soft)}
.lu-quest--special{border-left-color:var(--special)}
.lu-quest--special .lu-quest__rk{border-color:var(--special);color:var(--special)}
.lu-quest--special.is-inactive{border-left-color:var(--border-disabled)}
.lu-quest--special.is-inactive .lu-quest__rk{border-color:var(--border-disabled);color:var(--text-muted)}
.lu-quest--special.is-overdue{border-left-color:var(--danger);background:var(--danger-soft)}

/* ---- sub switch + chips ---- */
.lu-sub{display:inline-flex;border-bottom:1px solid var(--border-subtle)}
.lu-sub button{height:48px;padding:0 var(--space-6);background:transparent;border:0;border-bottom:2px solid transparent;margin-bottom:-1px;font:600 14px/20px var(--font-body);letter-spacing:.18em;text-transform:uppercase;color:var(--text-muted);cursor:pointer}
.lu-sub button:hover,.lu-sub button.is-hover{color:var(--text-primary)}
.lu-sub button[aria-selected="true"],.lu-sub button.is-selected{color:var(--accent);border-bottom-color:var(--accent)}
.lu-sub button.is-special[aria-selected="true"]{color:var(--special);border-bottom-color:var(--special)}
.lu-sub button:focus-visible,.lu-sub button.is-focus{outline:2px solid var(--focus-ring);outline-offset:-4px}
.lu-chips{display:inline-flex;gap:var(--space-2);flex-wrap:wrap}
.lu-chip{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-width:44px;height:44px;padding:0 var(--space-4);background:var(--bg-deep);border:1px solid var(--border-control);border-radius:var(--radius-none);font:600 13px/1 var(--font-body);letter-spacing:.14em;text-transform:uppercase;color:var(--text-secondary);cursor:pointer}
.lu-chip:hover,.lu-chip.is-hover{border-color:var(--accent-azure);color:var(--text-primary)}
.lu-chip[aria-pressed="true"],.lu-chip.is-selected{border-color:var(--accent);background:var(--accent-fill);color:var(--text-primary)}
.lu-chip:focus-visible,.lu-chip.is-focus{outline:2px solid var(--focus-ring);outline-offset:2px}
.lu-chip:disabled{color:var(--text-disabled);border-color:var(--border-disabled);cursor:not-allowed}

/* ---- scrim / side sheet / modal ---- */
.lu-scrim{position:absolute;inset:0;background:var(--scrim)}
.lu-sheet{position:absolute;right:0;top:0;bottom:0;width:480px;max-width:100%;background:var(--bg-window);border-left:1px solid var(--border-window);display:flex;flex-direction:column}
.lu-sheet--bottom{left:0;right:0;top:auto;width:auto;max-height:85%;border-left:0;border-top:1px solid var(--border-window)}
.lu-sheet__head{display:flex;align-items:center;justify-content:space-between;gap:var(--space-4);height:64px;padding:0 var(--space-6);border-bottom:1px solid var(--border-subtle);font:700 16px/24px var(--font-display);letter-spacing:.14em;text-transform:uppercase}
.lu-sheet__body{flex:1;overflow:auto;padding:var(--space-6)}
.lu-sheet__foot{display:flex;gap:var(--space-3);padding:var(--space-4) var(--space-6);border-top:1px solid var(--border-subtle)}
.lu-icobtn{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;padding:0;background:transparent;border:1px solid transparent;color:var(--text-muted);cursor:pointer}
.lu-icobtn:hover{color:var(--text-primary);border-color:var(--border-control)}.lu-icobtn:focus-visible{outline:2px solid var(--focus-ring);outline-offset:2px}
.lu-modal{position:relative;width:520px;max-width:calc(100% - 32px)}
.lu-modal__title{margin:0 0 var(--space-4);font:700 20px/28px var(--font-display);letter-spacing:.12em;text-transform:uppercase;color:var(--text-primary)}
.lu-modal__rows{display:grid;grid-template-columns:auto 1fr;gap:var(--space-2) var(--space-6);margin:0 0 var(--space-4);font:500 14px/20px var(--font-body);letter-spacing:.12em;text-transform:uppercase}
.lu-modal__rows dt{color:var(--text-muted)}.lu-modal__rows dd{margin:0;color:var(--text-primary);text-align:right}
.lu-modal__warn{display:flex;gap:var(--space-2);margin:0 0 var(--space-6);font:500 13px/18px var(--font-body);letter-spacing:.1em;text-transform:uppercase;color:var(--danger)}
.lu-modal__actions{display:flex;gap:var(--space-3)}

/* ---- potion card ---- */
.lu-potion{position:relative;display:flex;flex-direction:column;gap:var(--space-3);width:240px;min-height:208px;padding:var(--space-4);background:var(--bg-deep);border:1px solid var(--border-control);border-radius:var(--radius-none);color:var(--text-primary);text-align:left;cursor:pointer}
.lu-potion__top{display:flex;align-items:flex-start;justify-content:space-between}
.lu-potion__name{margin:0;font:700 17px/24px var(--font-display);letter-spacing:.08em;text-transform:uppercase}
.lu-potion__effect{margin:0;font:400 14px/20px var(--font-body);color:var(--text-secondary);flex:1}
.lu-potion__foot{display:flex;align-items:center;justify-content:space-between;gap:var(--space-2);padding-top:var(--space-3);border-top:1px solid var(--border-subtle)}
.lu-potion:hover,.lu-potion.is-hover{border-color:var(--accent-azure);background:var(--bg-navy)}
.lu-potion:focus-visible,.lu-potion.is-focus{outline:2px solid var(--focus-ring);outline-offset:3px}
.lu-potion.is-selected{border-color:var(--accent);background:var(--accent-fill);box-shadow:var(--glow-subtle)}
.lu-potion.is-locked .lu-potion__name,.lu-potion.is-locked .lu-potion__effect{color:var(--text-muted)}
.lu-potion--special{border-color:var(--special)}.lu-potion--special .lu-potion__name{color:var(--special)}

/* ---- empty state ---- */
.lu-empty{display:flex;flex-direction:column;align-items:center;gap:var(--space-4);padding:var(--space-10) var(--space-6);text-align:center}
.lu-empty svg{color:var(--border-control)}
.lu-empty h3{margin:0;font:700 20px/28px var(--font-display);letter-spacing:.12em;text-transform:uppercase}
.lu-empty p{margin:0;max-width:420px;font:400 15px/22px var(--font-body);color:var(--text-muted)}

@media (prefers-reduced-motion:reduce){
 .lu-hold.is-holding .lu-hold__fill{transition:width var(--dur-hold) steps(6,end)}
 .lu-hold.is-denied{animation:none}.lu-tile{transition-duration:100ms}
}
"""

ICONS_ADD = {
 "home": '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
 "market": '<path d="m2 7 4.41-4.41A2 2 0 0 1 7.83 2h8.34a2 2 0 0 1 1.42.59L22 7"/><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M15 22v-4a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v4"/><path d="M2 7h20"/>',
 "stats": '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
 "quests": '<path d="M15 12h-5"/><path d="M15 8h-5"/><path d="M19 17V5a2 2 0 0 0-2-2H4"/><path d="M8 21h12a2 2 0 0 0 2-2v-1a1 1 0 0 0-1-1H11a1 1 0 0 0-1 1v1a2 2 0 1 1-4 0V5a2 2 0 1 0-4 0v2a1 1 0 0 0 1 1h3"/>',
 "profile": '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
 "coins": '<circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="m16.71 13.88.7.71-2.82 2.82"/>',
 "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
 "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
 "flask": '<path d="M10 2v7.527a2 2 0 0 1-.211.896L4.72 20.55a1 1 0 0 0 .9 1.45h12.76a1 1 0 0 0 .9-1.45l-5.069-10.127A2 2 0 0 1 14 9.527V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/>',
}

def build(comps, page, cell, svg, ICON):
    ICON.update(ICONS_ADD)
    R = lambda l, s=32: rank_svg(l, s)
    seg = lambda n, warn=0, risk=0, total=25: '<div class="lu-xp" role="img" aria-label="XP">' + "".join('<i class="%s"></i>' % ("risk" if n - risk <= i < n and risk else "warn" if n - warn <= i < n and warn else "on" if i < n else "") for i in range(total)) + '</div>'
    coin = lambda v, cls="": '<span class="lu-drach %s">%s<b>%s</b><small>DRACHMAE</small></span>' % (cls, svg("coins", 22), v)

    # ---------------- NavTile
    comps["NavTile"] = ("""The five top-bar tabs: MARKET, STATS, HOME, QUESTS, PROFILE. Equal rounded tiles with a Lucide icon above an uppercase label.

## Use
- Order is fixed with HOME in the centre. The current page is `aria-current="page"` and shows cyan text, a 14% cyan fill and a cyan border.
- 96 × 56px, `radius-md` (8px, the only rounded control in the system), 12px label.
- **Phone (under 768px):** icon only (`lu-tile--icon`), 48px high, sharing the row equally; the label becomes the `aria-label`.
- Tiles are links (routes), not buttons.

## States
default, hover (soft azure fill, white text), active (current page), focus (2px cyan outline, 2px offset).

## Sound
Soft tick on hover; a short whoosh on navigation.""",
     page("App shell", 300, "Top-bar tabs with icon and label.",
      '<div class="row">' + cell("Default", '<a class="lu-tile" href="#">%s<span>Market</span></a>' % svg("market", 22)) +
      cell("Hover", '<a class="lu-tile is-hover" href="#">%s<span>Stats</span></a>' % svg("stats", 22)) +
      cell("Active (current page)", '<a class="lu-tile" href="#" aria-current="page">%s<span>Home</span></a>' % svg("home", 22)) +
      cell("Focus", '<a class="lu-tile is-focus" href="#">%s<span>Quests</span></a>' % svg("quests", 22)) + '</div>'
      '<div style="margin-top:32px;display:flex;gap:8px;padding:12px;background:var(--bg-deep);border:1px solid var(--border-subtle);width:520px">' +
      "".join('<a class="lu-tile%s" href="#" aria-label="%s"%s>%s</a>' % (" is-active" if k == "home" else "", k.title(), "", svg(k, 24)) for k in ("market", "stats", "home", "quests", "profile")).replace('class="lu-tile', 'class="lu-tile lu-tile--icon') +
      '</div><span class="cap" style="display:block;margin-top:10px">Phone: icon only, 48px high</span>'))

    # ---------------- RankBadge
    comps["RankBadge"] = ("""The player's rank, shown wherever a level or a quest or potion rank appears. A hexagon whose edges light up one by one: **E lights one edge, S lights all six.**

## Ranks
| Rank | Title | Edges lit |
|---|---|---|
| E | Peasant | 1 |
| D | Warrior | 2 |
| C | Knight | 3 |
| B | King | 4 |
| A | Monarch | 5 |
| S | Shadow Monarch | 6, with a soft fill and glow |

## Use
- The letter is Orbitron, centred. Sizes: 24px in dense rows, 32px beside a name, 72px as a Home focal badge.
- Rank is derived from level and is never edited. Quest and potion ranks use the same badge (or the plain square `lu-quest__rk` letter inside a quest row where space is tight).
- Colour never carries rank: shape (edges lit) and the letter do. The glow on S is the one allowed exception to "one glow per screen" only when S is the player's own rank and the hero element.

## Accessibility
`role="img"` with `aria-label="Rank D"`; show the title in text next to it where there is room.""",
     page("Progress", 320, "Hexagon with 1 to 6 lit edges, E to S.",
      '<div class="row" style="gap:32px">' + "".join(cell("%s · %s" % (l, t), R(l, 56)) for l, t, _ in RANKS) + '</div>'
      '<div class="row" style="margin-top:32px;gap:24px">' + cell("24px", R("D", 24)) + cell("32px", R("D", 32)) + cell("72px", R("D", 72)) + cell("S at 72px (own rank)", R("S", 72)) + '</div>'))

    # ---------------- XpBar
    comps["XpBar"] = ("""The segmented energy meter that shows XP toward the next level. 25 segments, each 4% of the level.

## States
- **Normal:** cyan segments for XP, dark segments for what's left.
- **XP at risk (amber):** the segments you could lose today turn faded amber with an amber border, and a banner explains it. It starts **under 2 hours left** while quests are still pending and the possible loss is smaller than your XP.
- **Level-down risk (red):** same ghost segments in faded red when the loss is bigger than your current XP, with the banner `LEVEL DOWN RISK`.
- **Max level (100):** a full bar and the word `MAX LEVEL`. No "to next" text.
- **Empty:** all segments dark (a new player).

## Use
- Height 14px (10px compact). Meta row below: `340 / 500 XP` on the left, `160 TO LEVEL 15` on the right.
- Fill changes animate segment by segment in 400ms. Reduced motion: no animation.
- Risk is never colour alone: a banner with an icon always accompanies it.

## Accessibility
`role="img"` with `aria-label="XP 340 of 500"`.""",
     page("Progress", 560, "25 segments with normal, amber, red and max states.",
      '<div style="display:flex;flex-direction:column;gap:28px;width:640px">' +
      cell("Normal", seg(17) + '<div class="lu-xp__meta"><span><b>340</b> / 500 XP</span><span>160 to level 15</span></div>') +
      cell("XP at risk (amber)", seg(17, warn=5) + '<div class="lu-xp__meta"><span><b>340</b> / 500 XP</span><span style="color:var(--warning)">up to −90 XP</span></div>') +
      cell("Level-down risk (red)", seg(2, risk=2) + '<div class="lu-xp__meta"><span><b>40</b> / 500 XP</span><span style="color:var(--danger)">level 13 if failed</span></div>') +
      cell("Max level 100", seg(25) + '<div class="lu-xp__meta"><span><b>MAX</b></span><span class="max">Max level</span></div>') +
      cell("Empty (new player)", seg(0) + '<div class="lu-xp__meta"><span><b>0</b> / 100 XP</span><span>100 to level 2</span></div>') + '</div>'))

    # ---------------- PressHoldButton
    comps["PressHoldButton"] = ("""Completes a daily quest. The player **presses and holds for 1.2 seconds**; a fill grows across the button while they hold.

## Use
- Label `HOLD TO COMPLETE`; while holding it reads `KEEP HOLDING…`. After completion the button is replaced by a green `COMPLETE` with a check.
- **Early release:** the fill drains and the button shakes for 0.3s. Nothing else happens, and nothing is lost.
- **Keyboard:** hold Space or Enter. Ignore key repeat.
- 48px high on desktop, 44px minimum on phone (full width of the quest row). Sharp corners.
- The first pending quest uses the solid `is-next` style (cyan fill, dark text); the others are outlined. Never more than one solid per screen.
- Announce the result in a live region: "Morning workout complete, plus 40 XP".
- Touch: block text selection and the long-press menu (`touch-action:none`, `-webkit-touch-callout:none`).
- Reduced motion: the fill advances in six steps instead of sliding.

## States
default, hover, focus, holding (fill growing), early release (shake), next (solid), complete, disabled.

## Sound
A rising tone while holding (pitch follows the fill); a confirm chime on completion; a soft low tick on early release.""",
     page("Progress", 520, "Hold 1.2s to complete. Try the first button.",
      '<div class="row">' +
      cell("Default (try it: press and hold)", '<button class="lu-hold" id="h1" aria-label="Hold to complete Read 20 pages"><span class="lu-hold__fill"></span><span class="lu-hold__label">Hold to complete</span></button>') +
      cell("Hover", '<button class="lu-hold is-hover"><span class="lu-hold__fill"></span><span class="lu-hold__label">Hold to complete</span></button>') +
      cell("Focus", '<button class="lu-hold is-focus"><span class="lu-hold__fill"></span><span class="lu-hold__label">Hold to complete</span></button>') +
      cell("Holding (60%)", '<button class="lu-hold" style="--p:60%"><span class="lu-hold__fill"></span><span class="lu-hold__label">Keep holding…</span></button>') +
      cell("Next up (solid)", '<button class="lu-hold is-next"><span class="lu-hold__fill"></span><span class="lu-hold__label">Hold to complete</span></button>') +
      cell("Early release", '<button class="lu-hold is-denied"><span class="lu-hold__fill"></span><span class="lu-hold__label">Hold to complete</span></button>') +
      cell("Complete", '<span class="lu-done">%s Complete</span>' % svg("check", 18, 2.25)) +
      cell("Disabled", '<button class="lu-hold" disabled><span class="lu-hold__fill"></span><span class="lu-hold__label">Hold to complete</span></button>') + '</div>',
      script='''var b=document.getElementById("h1"),t;function st(){b.classList.add("is-holding");b.style.setProperty("--p","100%");b.querySelector(".lu-hold__label").textContent="Keep holding…";t=setTimeout(function(){b.outerHTML='<span class="lu-done">Complete</span>'},1200)}
function sp(){clearTimeout(t);b.classList.remove("is-holding");b.style.setProperty("--p","0%");b.querySelector(".lu-hold__label").textContent="Hold to complete"}
b.addEventListener("pointerdown",st);b.addEventListener("pointerup",sp);b.addEventListener("pointerleave",sp);b.addEventListener("keydown",function(e){if((e.key==" "||e.key=="Enter")&&!e.repeat){e.preventDefault();st()}});b.addEventListener("keyup",sp);b.addEventListener("contextmenu",function(e){e.preventDefault()});'''))

    # ---------------- QuestCard
    comps["QuestCard"] = ("""One quest in a list. Daily quests are cyan-edged; special quests are purple-edged.

## Parts
Rank square (C, D or E for dailies), name, XP reward, and the action on the right (hold button, ACCEPT, or nothing). Special quests add a status badge (`ACTIVE`, `INACTIVE`, `CHALLENGE`) and a countdown under the name.

## States
- **Daily · pending:** cyan edge, hold button on the right.
- **Daily · complete:** muted edge, struck-through name, green `COMPLETE`.
- **Daily · failed** (Daily Report): red edge and a red-tinted row, `FAILED` badge, the penalty shown as `−25 XP`.
- **Special · active:** purple edge, purple rank square, `ACTIVE` badge and a countdown (amber under 2 hours).
- **Special · inactive:** dim edge, grey rank square, `INACTIVE` badge. Listed after active ones.
- **Special · overdue:** red edge, red tint, `OVERDUE` badge, countdown shows `OVERDUE 02H 10M`.

## Use
Min height 76px. Never rely on colour alone: every state also has a word or icon. Special quests cannot be deleted; abandoning one counts as failure.""",
     page("Quests", 700, "Daily and special quest rows in every state.",
      '<div style="display:flex;flex-direction:column;gap:12px;width:880px">' +
      '<div class="lu-quest"><span class="lu-quest__rk">C</span><div class="lu-quest__name">Morning workout</div><span class="lu-quest__xp">+40 XP</span><button class="lu-hold is-next"><span class="lu-hold__fill"></span><span class="lu-hold__label">Hold to complete</span></button></div>'
      '<div class="lu-quest is-done"><span class="lu-quest__rk">E</span><div class="lu-quest__name">Inbox zero</div><span class="lu-quest__xp">+10 XP</span><span class="lu-done">%s Complete</span></div>' % svg("check", 18, 2.25) +
      '<div class="lu-quest is-failed"><span class="lu-quest__rk">D</span><div class="lu-quest__name">Read 20 pages</div><span class="lu-badge lu-badge--danger">%s Failed</span><span class="lu-quest__xp" style="color:var(--danger)">−25 XP</span></div>' % svg("alert", 14) +
      '<div class="lu-quest lu-quest--special"><span class="lu-quest__rk">B</span><div style="flex:1;min-width:0"><div class="lu-quest__name">Launch the side project</div><div class="lu-quest__meta"><span class="lu-badge lu-badge--special">Active</span><span class="lu-count is-warn">%s <b>01H 40M</b> left</span></div></div><span class="lu-quest__xp">+300 XP</span></div>' % svg("clock", 14) +
      '<div class="lu-quest lu-quest--special"><span class="lu-quest__rk">A</span><div style="flex:1;min-width:0"><div class="lu-quest__name">Run a half marathon</div><div class="lu-quest__meta"><span class="lu-badge lu-badge--special">Active</span><span class="lu-badge lu-badge--warning">Challenge</span><span class="lu-count">%s <b>12D 04H</b> left</span></div></div><span class="lu-quest__xp">+900 XP</span></div>' % svg("clock", 14) +
      '<div class="lu-quest lu-quest--special is-inactive"><span class="lu-quest__rk">C</span><div style="flex:1;min-width:0"><div class="lu-quest__name">Save 2,000 Drachmae</div><div class="lu-quest__meta"><span class="lu-badge lu-badge--neutral">Inactive</span></div></div><button class="lu-btn lu-btn--sm lu-btn--secondary">Accept</button></div>'
      '<div class="lu-quest lu-quest--special is-overdue"><span class="lu-quest__rk">C</span><div style="flex:1;min-width:0"><div class="lu-quest__name">Finish the course</div><div class="lu-quest__meta"><span class="lu-badge lu-badge--danger">%s Overdue</span><span class="lu-count is-over">%s <b>02H 10M</b> late</span></div></div><span class="lu-quest__xp" style="color:var(--danger)">−120 XP</span></div>' % (svg("alert", 14), svg("clock", 14)) +
      '</div>'))

    # ---------------- SubSwitch
    comps["SubSwitch"] = ("""Switches between two views inside a tab: **Daily | Special** (Quests) and **Marketplace | Inventory** (Market).

## Use
- `role="tablist"` with `role="tab"` buttons; the selected one has `aria-selected="true"` and a 2px underline in cyan. On the Special tab the underline is purple (`is-special`).
- 48px high, label in uppercase `button-sm` style. Arrow keys move between tabs; Home and End jump.
- Keep the switch at the top of the tab's content, under the top bar. Never more than two or three items.

## States
default, hover, selected, focus (inset outline).""",
     page("Quests", 260, "Underlined two-way switch.",
      '<div class="row" style="gap:48px">' + cell("Daily selected", '<div class="lu-sub" role="tablist"><button role="tab" aria-selected="true">Daily</button><button role="tab" aria-selected="false">Special</button></div>') +
      cell("Special selected", '<div class="lu-sub" role="tablist"><button role="tab" aria-selected="false">Daily</button><button class="is-special" role="tab" aria-selected="true">Special</button></div>') +
      cell("Hover", '<div class="lu-sub" role="tablist"><button role="tab" aria-selected="true">Marketplace</button><button class="is-hover" role="tab" aria-selected="false">Inventory</button></div>') +
      cell("Focus", '<div class="lu-sub" role="tablist"><button role="tab" aria-selected="true">Marketplace</button><button class="is-focus" role="tab" aria-selected="false">Inventory</button></div>') + '</div>'))

    # ---------------- FilterChips
    comps["FilterChips"] = ("""A horizontal row of single-choice filters: **ALL, S, A, B, C, D, E** (Inventory and Marketplace) or ALL / COMPLETED / FAILED (the integrity log).

## Use
- `aria-pressed` on each chip; one selected at a time; default is `ALL`.
- 44px high, at least 44px wide. On phone the row scrolls sideways with a fade at the edge.
- A chip with nothing in it stays selectable and shows the group's empty label (for example "No S-Rank potions owned").

## States
default, hover, selected (cyan border, 14% fill), focus, disabled.""",
     page("Market", 280, "ALL, S to E rank filters.",
      '<div class="row" style="flex-direction:column;gap:24px">' +
      cell("Default (ALL selected)", '<div class="lu-chips">' + '<button class="lu-chip" aria-pressed="true">All</button>' + "".join('<button class="lu-chip" aria-pressed="false">%s</button>' % l for l in "SABCDE") + '</div>') +
      cell("Hover, focus and disabled", '<div class="lu-chips"><button class="lu-chip is-hover">A</button><button class="lu-chip is-focus">B</button><button class="lu-chip" disabled>S</button></div>') + '</div>'))

    # ---------------- SideSheet
    comps["SideSheet"] = ("""A panel that slides in from the right (desktop) or up from the bottom (phone) for detail without leaving the page: Domain details, Day detail, Potion detail.

## Use
- 480px wide on desktop, full width and at most 85% high on phone. A 90% Midnight scrim covers the page; clicking the scrim or pressing Escape closes it.
- Header: title (Orbitron, uppercase) and a 44px close button. Body scrolls. An optional footer holds the main action (`USE POTION`).
- Focus moves into the sheet when it opens, is trapped inside, and returns to the opener on close.
- Motion: 400ms slide with fade; reduced motion: fade only, 150ms.

## Accessibility
`role="dialog"`, `aria-modal="true"`, `aria-labelledby` the title.""",
     page("Overlays", 560, "Right-hand detail panel over a scrim.",
      '<div style="position:relative;width:820px;height:460px;border:1px solid var(--border-subtle);background:var(--bg-deep);overflow:hidden"><div style="padding:24px;color:var(--text-muted);font:500 12px var(--font-body);letter-spacing:.2em">PAGE BEHIND</div><div class="lu-scrim"></div>'
      '<aside class="lu-sheet" role="dialog" aria-modal="true" aria-labelledby="st"><div class="lu-sheet__head"><span id="st">Potion detail</span><button class="lu-icobtn" aria-label="Close">%s</button></div>' % svg("x", 22) +
      '<div class="lu-sheet__body"><div style="display:flex;gap:16px;align-items:center">%s<div><h3 style="margin:0;font:700 18px var(--font-display);letter-spacing:.08em">COFFEE BREAK</h3><span class="lu-badge" style="margin-top:8px">Quantity owned: 2</span></div></div>' % R("D", 48) +
      '<p style="margin:24px 0 0;font:400 15px/22px var(--font-body);color:var(--text-secondary)">Allows one 20-minute break from work, guilt-free. Use it once, then it is consumed.</p></div>'
      '<div class="lu-sheet__foot"><button class="lu-btn lu-btn--block">Use potion</button></div></aside></div>'))

    # ---------------- ContractModal
    comps["ContractModal"] = ("""A deliberate pause before something that can't be undone: accepting a special quest, buying a potion, abandoning a quest, deleting a domain or the account.

## Use
- A System window (cut corners) centred on a scrim. Title in Orbitron, a short list of the facts, one warning line in red, then two actions: the primary action on the left and `CANCEL` (secondary) on the right.
- **Special Quest Contract:** `SPECIAL QUEST CONTRACT`, rows `RANK`, `DURATION`, `REWARD`, `PENALTY`, warning `FAILURE WILL DAMAGE PROGRESSION.`, actions `ACCEPT QUEST` / `CANCEL`. It cannot be skipped.
- **Reward Contract:** `BUY POTION` / `CANCEL`; the line reads "This potion grants temporary permission."
- **Destructive confirms** (abandon, delete domain, delete account) list exactly what will be wiped. The destructive action label is the verb (`DELETE DOMAIN`), and Cancel is the default focus.
- Focus is trapped; Escape cancels. Modals never stack.

## Accessibility
`role="alertdialog"` for destructive confirms, `role="dialog"` for contracts; `aria-labelledby` the title, `aria-describedby` the warning.

## Sound
A low "paper" tone on open; a confirm tone on accept; a short sting on destructive confirm.""",
     page("Overlays", 560, "System contract window with facts, warning and two actions.",
      '<div style="position:relative;width:820px;height:460px;background:var(--bg-deep);border:1px solid var(--border-subtle);display:flex;align-items:center;justify-content:center;overflow:hidden"><div class="lu-scrim"></div>'
      '<div class="lu-window lu-window--hero lu-modal" role="dialog" aria-modal="true" aria-labelledby="mt" style="height:auto"><div class="lu-window__in" style="height:auto"><div class="lu-window__bar"><span>[ System ]</span></div><div class="lu-window__body">'
      '<h2 class="lu-modal__title" id="mt">Special quest contract</h2><dl class="lu-modal__rows"><dt>Quest</dt><dd>Run a half marathon</dd><dt>Rank</dt><dd>A · Challenge</dd><dt>Duration</dt><dd>14 days</dd><dt>Reward</dt><dd>+900 XP</dd><dt>Penalty</dt><dd style="color:var(--danger)">−450 XP</dd></dl>'
      '<p class="lu-modal__warn">%s Failure will damage progression.</p><div class="lu-modal__actions"><button class="lu-btn" style="flex:1">Accept quest</button><button class="lu-btn lu-btn--secondary" style="flex:1">Cancel</button></div></div></div></div></div>' % svg("alert", 18)))

    # ---------------- Countdown
    comps["Countdown"] = ("""Time left on a quest, or to the day-end reset.

## States
- **Normal:** muted label, white digits. `6H 12M LEFT`.
- **Warning (under 2 hours):** amber label and digits, with the clock icon. The same moment turns the XP bar amber.
- **Overdue:** red, `OVERDUE 02H 10M`.
- Format: days and hours (`12D 04H`) above 24 hours, hours and minutes (`06H 12M`) under 24 hours, minutes and seconds (`14M 05S`) under 1 hour. Digits are tabular so they don't jump.

## Use
Never colour alone: the clock icon and the word `LEFT` or `OVERDUE` are always present. Update once a second only when under 1 hour; otherwise once a minute. Announce threshold changes (amber and red) once in a polite live region.""",
     page("Progress", 260, "Normal, warning under 2 hours, overdue.",
      '<div class="row" style="gap:48px">' + cell("Normal", '<span class="lu-count">%s <b>06H 12M</b> left</span>' % svg("clock", 16)) +
      cell("Under 2 hours (amber)", '<span class="lu-count is-warn">%s <b>01H 04M</b> left</span>' % svg("clock", 16)) +
      cell("Under 1 hour", '<span class="lu-count is-warn">%s <b>14M 05S</b> left</span>' % svg("clock", 16)) +
      cell("Overdue (red)", '<span class="lu-count is-over">%s Overdue <b>02H 10M</b></span>' % svg("clock", 16)) + '</div>'))

    # ---------------- PotionCard
    comps["PotionCard"] = ("""One potion in the Marketplace grid or the Inventory. Always called a **Potion** (never "card" or "reward") and always bought with Drachmae.

## Anatomy
Rank badge top-left and the largest thing on the card (it decides how rare the potion is), name, a category tag, a one-line effect, and a footer with the cost (Marketplace) or the quantity owned (Inventory).

## States
- **Default / hover / focus / selected.**
- **Can't afford:** the cost turns amber with `NEED 120 MORE DRACHMAE`; the card stays selectable so the player can read it, and the Buy button inside the contract is disabled.
- **Owned (Inventory):** footer shows `×2`; quantity 0 shows `×0` and a muted card.
- **Special:** purple border and name for special/legendary potions only.

## Use
Cards in a grid are the one allowed use of repeated identical cards (the brief's potion grid). Min width 240px; the grid fills the row. Selecting opens the Reward Contract (Marketplace) or the detail sheet (Inventory).""",
     page("Market", 480, "Marketplace and Inventory potion cards.",
      '<div class="row" style="gap:24px">' + "".join(
        cell(cap, '<button class="lu-potion %s">%s</button>' % (cls, '<span class="lu-potion__top">%s<span class="lu-badge">%s</span></span><h3 class="lu-potion__name">%s</h3><p class="lu-potion__effect">%s</p><span class="lu-potion__foot">%s</span>' % (R(r, 40), tag, name, eff, foot)))
        for cap, cls, r, tag, name, eff, foot in [
          ("Default", "", "D", "Rest", "Coffee break", "One guilt-free 20-minute break.", coin("120", "lu-drach--sm")),
          ("Hover", "is-hover", "C", "Food", "Cheat meal", "One meal off the plan.", coin("300", "lu-drach--sm")),
          ("Selected", "is-selected", "B", "Leisure", "Gaming night", "Three hours of games, no guilt.", coin("800", "lu-drach--sm")),
          ("Can't afford", "", "A", "Travel", "Weekend away", "Two days off everything.", '<span class="lu-need">%s Need 1,260 more</span>' % svg("alert", 14)),
          ("Owned (Inventory)", "", "E", "Rest", "Nap", "A 30-minute nap.", '<span class="lu-badge">×2 owned</span>'),
          ("Special", "lu-potion--special", "S", "Special", "Day of nothing", "A full day, wiped clean.", coin("5,000", "lu-drach--sm"))]) + '</div>'))

    # ---------------- DrachmaValue
    comps["DrachmaValue"] = ("""The currency amount: coin icon, number, the word DRACHMAE.

## Use
- Top bar: 18px number with the word. On phone drop the word and keep the icon and number.
- Large (28px) on contracts and the purchase moment. Small (15px) on potion cards.
- Numbers use thousands separators and tabular figures. Never abbreviate (no "1.2K").
- **Not enough:** the amount stays white and a separate amber line says `NEED 120 MORE DRACHMAE` with an alert icon.
- A change shows `+40` (green) or `−120` (red) briefly beside the value and counts up or down over 700ms; reduced motion shows the final value.

## Accessibility
`aria-label="1,240 Drachmae"` on the container; the icon is decorative.""",
     page("Market", 260, "Coin, number and the word DRACHMAE.",
      '<div class="row" style="gap:48px;align-items:flex-end">' + cell("Top bar", coin("1,240")) + cell("Large", coin("1,240", "lu-drach--lg")) + cell("Small", coin("120", "lu-drach--sm")) +
      cell("Not enough", '<span class="lu-need">%s Need 120 more Drachmae</span>' % svg("alert", 16)) + '</div>'))

    # ---------------- EmptyState
    comps["EmptyState"] = ("""What a list shows when it has nothing in it. Every empty list says what it is, why it's empty, and the one thing to do next.

## Use
- Icon (44px, muted), a title in Orbitron (`NO DAILY QUESTS YET`), one sentence in muted body text, and at most one action (secondary or primary button).
- Examples: no daily quests (action `NEW DAILY QUEST`), no potions in the Marketplace (`CREATE POTION`), no potions owned in a rank (text only: `No S-Rank potions owned`), no stats data yet (text only).
- Centred in the list's panel with 40px vertical padding. No illustrations.""",
     page("Progress", 360, "Icon, title, one sentence, one action.",
      '<div class="lu-window" style="width:640px"><div class="lu-window__in"><div class="lu-window__bar"><span>[ Daily quests ]</span></div><div class="lu-empty">%s<h3>No daily quests yet</h3><p>Daily quests are the habits you repeat every day. Create your first one to start earning XP.</p><button class="lu-btn">New daily quest</button></div></div></div>' % svg("quests", 44)))

    # ---------------- SystemWindow
    comps["SystemWindow"] = ("""The cut-corner panel that holds a screen's content: Solo Leveling's notification window. Used for the player panel, the quest list, contracts, and the Home screen.

## Anatomy
Two layers: an outer layer in `border-window` with the clipped corners, and an inner layer in `bg-window` inset 1px with the same clip, so the cut corners carry a visible border. A 44px title bar `[ NAME ]` in Orbitron 13px cyan, with three small squares on the right (cyan, azure, dim) as decoration.

## Use
- Top-right and bottom-left corners are cut by 18px. Keep the body padding at 24 to 28px.
- Only one window may use the `hero` glow on a screen (contracts and event overlays); regular windows do not glow.
- Content inside is never clipped: leave 24px from the cut corners.
- On phone the windows stack with 12px gaps and the quest list scrolls inside its window.""",
     page("App shell", 360, "Cut-corner panel with a title bar.",
      '<div class="row" style="gap:32px"><div class="lu-window" style="width:360px;height:220px"><div class="lu-window__in"><div class="lu-window__bar"><span>[ Player status ]</span><span style="display:flex;gap:6px"><i style="width:6px;height:6px;background:var(--accent)"></i><i style="width:6px;height:6px;background:var(--accent-azure)"></i><i style="width:6px;height:6px;background:var(--border-control)"></i></span></div><div class="lu-window__body" style="color:var(--text-secondary)">Window body</div></div></div>'
      '<div class="lu-window lu-window--hero" style="width:360px;height:220px"><div class="lu-window__in"><div class="lu-window__bar"><span>[ System ]</span></div><div class="lu-window__body" style="color:var(--text-secondary)">Hero window (contracts and event overlays only)</div></div></div></div>'))
