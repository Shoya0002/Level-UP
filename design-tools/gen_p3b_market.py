"""Phase 3b · Round E.4 — Market: Marketplace · three variations of the potion grid (cards / rank shelves / showcase)."""
import json, os
from gen_p3b_app import *
from gen_p3b_home import LUC
LUC["plus"] = '<path d="M5 12h14"/><path d="M12 5v14"/>'
LUC["lock"] = '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>'

MLOGIC = """const POT = [
  { id: 'p1', rank: 'S', cat: 'Special', name: 'Day of nothing', eff: 'A full day wiped clean of every task.', rule: 'Use on a day with no deadlines.', cost: 5000 },
  { id: 'p2', rank: 'A', cat: 'Leisure', name: 'Weekend away', eff: 'Two days off everything.', rule: 'Plan it ahead.', cost: 1500 },
  { id: 'p3', rank: 'B', cat: 'Leisure', name: 'Gaming night', eff: 'Three hours of games, no guilt.', rule: 'Use anytime.', cost: 800 },
  { id: 'p4', rank: 'B', cat: 'Food', name: 'Dinner out', eff: 'A proper dinner at a restaurant.', rule: 'Once per week.', cost: 600 },
  { id: 'p5', rank: 'C', cat: 'Food', name: 'Cheat meal', eff: 'One meal off the plan.', rule: 'Use anytime.', cost: 300 },
  { id: 'p6', rank: 'C', cat: 'Shopping', name: 'Shopping trip', eff: 'One hour of browsing, one purchase.', rule: 'Weekends only.', cost: 400 },
  { id: 'p7', rank: 'D', cat: 'Rest', name: 'Coffee break', eff: 'One guilt-free 20-minute break.', rule: 'Use anytime.', cost: 120 },
  { id: 'p8', rank: 'D', cat: 'Leisure', name: 'Movie night', eff: 'One film, no phone.', rule: 'Evenings only.', cost: 200 },
  { id: 'p9', rank: 'E', cat: 'Rest', name: 'Nap', eff: 'A 30-minute nap.', rule: 'Use anytime.', cost: 60 },
  { id: 'p10', rank: 'E', cat: 'Social', name: 'Call a friend', eff: 'A long chat with someone you like.', rule: 'Use anytime.', cost: 40 }
];
const V = { default: { label: 'DEFAULT', bal: 1240 }, poor: { label: 'LOW BALANCE', bal: 90 }, empty: { label: 'EMPTY', bal: 1240, none: true } };
const RANKS = ['S', 'A', 'B', 'C', 'D', 'E'];
const fmt = (n) => n.toLocaleString('en-US');
class Component extends DCLogic {
  renderVals() {
    %s
    const s = this.state || {};
    const g = (k) => (s[k] !== undefined ? s[k] : P[k]);
    const view = g('view'); const v = V[view];
    const spent = s.spent || 0; const owned = s.owned || {};
    const bal = v.bal - spent;
    const filter = g('filter'); const modal = g('modal');
    const selId = g('sel') || 'p5';
    const mkp = (p) => {
      const need = p.cost - bal;
      return {
        id: p.id, name: p.name, eff: p.eff, rule: p.rule, cat: p.cat.toUpperCase(), cost: fmt(p.cost), rank: p.rank,
        rS: p.rank === 'S', rA: p.rank === 'A', rB: p.rank === 'B', rC: p.rank === 'C', rD: p.rank === 'D', rE: p.rank === 'E',
        badgeCls: p.rank === 'S' ? ' lu-badge--special' : '', afford: need <= 0, poor: need > 0, need: fmt(Math.max(need, 0)), special: p.rank === 'S',
        cls: (selId === p.id ? 'is-selected ' : '') + (p.rank === 'S' ? 'lu-potion--special ' : '') + (need > 0 ? 'is-locked' : ''),
        owned: owned[p.id] || 0, hasOwned: !!owned[p.id],
        open: () => this.setState({ sel: p.id, modal: 'contract' }), pick: () => this.setState({ sel: p.id })
      };
    };
    const all = v.none ? [] : POT.map(mkp);
    const list = all.filter((p) => filter === 'All' || p.rank === filter);
    const shelves = RANKS.map((r) => ({ rank: r, rS: r === 'S', rA: r === 'A', rB: r === 'B', rC: r === 'C', rD: r === 'D', rE: r === 'E', potions: list.filter((p) => p.rank === r) })).filter((x) => x.potions.length);
    const tp = POT.find((p) => p.id === selId) || POT[4];
    const sel = mkp(tp);
    const need = tp.cost - bal;
    return {
      %s,
      balance: fmt(bal), potions: list, shelves, none: !all.length, hasPotions: all.length > 0, noMatch: all.length > 0 && !list.length,
      chips: ['All'].concat(RANKS).map((r) => ({ label: r === 'All' ? 'All' : r, pressed: filter === r ? 'true' : 'false', pick: () => this.setState({ filter: r }) })),
      sel, hasSel: all.length > 0,
      contractOpen: modal === 'contract', closeModal: () => this.setState({ modal: '' }), canBuy: need > 0,
      mName: tp.name, mRank: tp.rank, mCost: fmt(tp.cost), mNeed: fmt(Math.max(need, 0)), mPoor: need > 0, mOk: need <= 0,
      buy: () => { const o = Object.assign({}, (this.state && this.state.owned) || {}); o[tp.id] = (o[tp.id] || 0) + 1; this.setState({ owned: o, spent: spent + tp.cost, modal: '', live: tp.name + ' bought for ' + tp.cost + ' Drachmae. It is in your Inventory.' }); },
      live: s.live || '',
      views: Object.keys(V).map((k) => ({ label: V[k].label, cls: k === view ? 'on' : '', pick: () => this.setState({ view: k, spent: 0, owned: {}, modal: '', filter: 'All', live: '' }) }))
    };
  }
}""" % (MUTE_JS, MUTE_VALS)

def rkif(prefix, size):
    return "".join('<sc-if value="{{%s.r%s}}" hint-placeholder-val="{{ %s }}">%s</sc-if>' % (prefix, r, "true" if r == "S" else "false", rk(r, size)) for r in "SABCDE")

CSS = APP_CSS + (
 ".lu-potion{width:auto;min-height:196px;text-align:left}.lu-potion__top{align-items:center}.pc{display:grid;gap:16px}"
 ".sh{display:flex;gap:20px;align-items:stretch;margin-bottom:16px}.sh .rail{flex:none;width:112px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;border-right:1px solid #1B3556;padding-right:16px}"
 ".sh .row{flex:1;display:flex;gap:12px;min-width:0}.sh .lu-potion{flex:none;width:240px;min-height:176px}"
 ".ft{display:flex;flex-direction:column;gap:16px}.fx{display:flex;justify-content:space-between;align-items:baseline;height:44px;border-bottom:1px solid #1B3556}.fx b{font:700 16px/1 Orbitron,sans-serif;letter-spacing:.06em}"
 ".mini{display:flex;align-items:center;gap:12px;min-height:84px;padding:12px;background:#061426;border:1px solid #4676AB;color:#EAF4FF;text-align:left;cursor:pointer}.mini:hover{border-color:#2F8CFF;background:#081B33}.mini.is-selected{border-color:#00D9FF;background:#00D9FF24}"
 ".mini .nm{font:700 14px/18px Orbitron,sans-serif;letter-spacing:.06em;text-transform:uppercase}.mini .sub{margin-top:4px;font:500 12px/1 'Space Grotesk',sans-serif;letter-spacing:.1em;color:#8FB4DB}"
 ".sp{border-color:#B794F6!important}.ow{margin-left:auto}")

POTCARD = lambda: ('<div class="lu-potion {{p.cls}}" role="button" tabindex="0" onClick="{{p.open}}" aria-label="{{p.name}}, rank {{p.rank}}, {{p.cost}} Drachmae"><span class="lu-potion__top">' + rkif("p", 44) + '<span class="lu-badge{{p.badgeCls}}">{{p.cat}}</span></span>'
    '<h3 class="lu-potion__name">{{p.name}}</h3><p class="lu-potion__effect">{{p.eff}}</p><span class="lu-potion__foot">'
    '<sc-if value="{{p.afford}}" hint-placeholder-val="{{ true }}"><span class="lu-drach lu-drach--sm">' + lic("coins", 18) + '<b>{{p.cost}}</b></span></sc-if>'
    '<sc-if value="{{p.poor}}" hint-placeholder-val="{{ false }}"><span class="lu-need">' + svg("alert", 14) + ' Need {{p.need}} more</span></sc-if>'
    '<sc-if value="{{p.hasOwned}}" hint-placeholder-val="{{ false }}"><span class="lu-badge lu-badge--success">×{{p.owned}} owned</span></sc-if></span></div>')
CHIPS = ('<div class="lu-chips" role="group" aria-label="Filter by rank"><sc-for list="{{chips}}" as="c" hint-placeholder-count="7"><button class="lu-chip" aria-pressed="{{c.pressed}}" onClick="{{c.pick}}">{{c.label}}</button></sc-for></div>')
EMPTY = ('<sc-if value="{{none}}" hint-placeholder-val="{{ false }}"><div class="lu-empty" style="padding:72px 24px">' + lic("market", 44, 1.25) + '<h3>No potions in the market</h3><p>Potions are rewards you create yourself, then buy with Drachmae. Create your first one.</p><button class="lu-btn">Create potion</button></div></sc-if>'
         '<sc-if value="{{noMatch}}" hint-placeholder-val="{{ false }}"><div class="lu-empty" style="padding:48px 24px"><p>No potions of this rank in the market.</p></div></sc-if>')
SUB = ('<div style="position:absolute;left:80px;right:80px;top:92px;display:flex;align-items:center;justify-content:space-between"><div style="display:flex;align-items:center;gap:32px"><div class="lu-sub" role="tablist"><button role="tab" aria-selected="true">Marketplace</button><button role="tab" aria-selected="false">Inventory</button></div></div>'
       '<button class="lu-btn lu-btn--sm lu-btn--secondary">' + lic("plus", 18) + ' Create potion</button></div>')
LIVE = '<div class="sr" role="status" aria-live="polite">{{live}}</div>'
CONTRACT = ('<sc-if value="{{contractOpen}}" hint-placeholder-val="{{ false }}"><div class="lu-scrim"></div><div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><div class="lu-window lu-window--hero lu-modal" role="dialog" aria-modal="true" aria-labelledby="mt" style="height:auto"><div class="lu-window__in" style="height:auto"><div class="lu-window__bar"><span>[ Reward contract ]</span></div><div class="lu-window__body">'
    '<h2 class="lu-modal__title" id="mt">Buy potion</h2><dl class="lu-modal__rows"><dt>Potion</dt><dd>{{mName}}</dd><dt>Rank</dt><dd>{{mRank}}</dd><dt>Cost</dt><dd>{{mCost}} DR</dd></dl>'
    '<p style="margin:0 0 20px;font:500 14px/20px \'Space Grotesk\',sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#C5DAF0">This potion grants temporary permission.</p>'
    '<sc-if value="{{mPoor}}" hint-placeholder-val="{{ false }}"><p class="lu-need" style="margin:0 0 16px">' + svg("alert", 16) + ' Need {{mNeed}} more Drachmae</p></sc-if>'
    '<div class="lu-modal__actions"><button class="lu-btn lu-btn--sm" style="flex:1" disabled="{{canBuy}}" onClick="{{buy}}">Buy potion</button><button class="lu-btn lu-btn--sm lu-btn--secondary" style="flex:1" onClick="{{closeModal}}">Cancel</button></div></div></div></div></div></sc-if>')

def grid():
    body = T('<div style="padding:20px 24px">@@chips@@<div style="margin-top:20px"><sc-if value="{{hasPotions}}" hint-placeholder-val="{{ true }}"><div class="pc" style="grid-template-columns:repeat(4,minmax(0,1fr))"><sc-for list="{{potions}}" as="p" hint-placeholder-count="10">@@card@@</sc-for></div></sc-if>@@empty@@</div></div>',
             chips=CHIPS, card=POTCARD(), empty=EMPTY)
    return window(80, 160, 1280, 650, "MARKETPLACE", body)

def shelves():
    card = POTCARD()
    body = T('<div style="padding:20px 24px">@@chips@@<div style="margin-top:20px"><sc-if value="{{hasPotions}}" hint-placeholder-val="{{ true }}"><sc-for list="{{shelves}}" as="g" hint-placeholder-count="6"><div class="sh"><div class="rail">@@rail@@<span class="cap" style="letter-spacing:.14em">RANK</span></div><div class="row"><sc-for list="{{g.potions}}" as="p" hint-placeholder-count="2">@@card@@</sc-for></div></div></sc-for></sc-if>@@empty@@</div></div>',
             chips=CHIPS, rail=rkif("g", 72), card=card, empty=EMPTY)
    return window(80, 160, 1280, 650, "MARKETPLACE · BY RANK", body)

def showcase():
    mini = ('<div class="mini {{p.cls}}" role="button" tabindex="0" onClick="{{p.pick}}" aria-label="{{p.name}}, rank {{p.rank}}">' + rkif("p", 36) + '<div style="min-width:0;flex:1"><div class="nm">{{p.name}}</div><div class="sub">{{p.cost}} DR  ·  {{p.cat}}</div></div></div>')
    feat = T('<sc-if value="{{hasSel}}" hint-placeholder-val="{{ true }}"><div style="padding:24px 28px"><div style="display:flex;align-items:center;gap:20px">@@big@@<div><span class="lu-badge">{{sel.cat}}</span><h2 style="margin:10px 0 0;font:700 22px/1.2 Orbitron,sans-serif;letter-spacing:.08em;text-transform:uppercase">{{sel.name}}</h2></div></div>'
             '<p style="margin:20px 0 0;font:400 16px/24px \'Space Grotesk\',sans-serif;color:#C5DAF0">{{sel.eff}}</p>'
             '<div style="margin-top:20px;border-top:1px solid #1B3556"><div class="fx"><span class="cap">USAGE RULE</span><b style="font-size:13px">{{sel.rule}}</b></div><div class="fx"><span class="cap">COST</span><span class="lu-drach">' + lic("coins", 20) + '<b>{{sel.cost}}</b></span></div></div>'
             '<sc-if value="{{sel.poor}}" hint-placeholder-val="{{ false }}"><p class="lu-need" style="margin:16px 0 0">' + svg("alert", 16) + ' Need {{sel.need}} more Drachmae</p></sc-if>'
             '<button class="lu-btn lu-btn--block" style="margin-top:20px" onClick="{{sel.open}}">Buy potion</button></div></sc-if>', big=rkif("sel", 96))
    right = T('<div style="padding:20px 24px">@@chips@@<div style="margin-top:20px"><sc-if value="{{hasPotions}}" hint-placeholder-val="{{ true }}"><div class="pc" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:12px"><sc-for list="{{potions}}" as="p" hint-placeholder-count="10">@@mini@@</sc-for></div></sc-if>@@empty@@</div></div>', chips=CHIPS, mini=mini, empty=EMPTY)
    return window(80, 160, 440, 650, "SELECTED POTION", feat) + window(560, 160, 800, 650, "MARKETPLACE", right)

VARS = [("R-E5-Cards.dc.html", grid, "A · Cards", "Marketplace · Cards"), ("R-E5-Shelves.dc.html", shelves, "B · Rank shelves", "Marketplace · Rank shelves"), ("R-E5-Showcase.dc.html", showcase, "C · Showcase", "Marketplace · Showcase")]

def build():
    f = {}
    for i, (fn, fun, _, ttl) in enumerate(VARS):
        top = topbar("market").replace("1,240</span>", "{{balance}}</span>")
        inner = SUB + '<div class="fu">%s</div>' % fun() + LIVE + CONTRACT + strip("views", "PREVIEW STATE (CANVAS ONLY)", 3)
        P = json.dumps({"view": "default", "filter": "All", "modal": "", "sel": ""})
        f[fn] = doc(ttl, 1440, 900, CSS, page_shell(inner, "hx-e5%d" % i, top=top), "const P = %s;\n" % P + MLOGIC)
    return f

if __name__ == "__main__":
    for n, t in build().items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
