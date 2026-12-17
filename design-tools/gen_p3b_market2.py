"""Phase 3b · Round E.4b/E.5 — Market (picked A · Cards): final Marketplace + Create Potion + contract + can't-afford + empty; Inventory (locked spec) + potion detail sheet; desktop and phone."""
import json, os
from gen_p3b_app import *
import gen_p3b_market as M
from gen_p3b_home import LUC
LUC["flask"] = '<path d="M10 2v7.527a2 2 0 0 1-.211.896L4.72 20.55a1 1 0 0 0 .9 1.45h12.76a1 1 0 0 0 .9-1.45l-5.069-10.127A2 2 0 0 1 14 9.527V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/>'
LUC["plus"] = '<path d="M5 12h14"/><path d="M12 5v14"/>'

POT_JS = M.MLOGIC.split("const V = ")[0].split("const POT = ")[1].split("];")[0] + "];"
POT = "const POT = " + POT_JS + "\n"
COMMON = POT + """const RANKS = ['S', 'A', 'B', 'C', 'D', 'E'];
const CATS = ['Food', 'Rest', 'Leisure', 'Social', 'Shopping', 'Special'];
const fmt = (n) => n.toLocaleString('en-US');
const P = @@P@@;
"""
RB = lambda p: "rS: %s.rank === 'S', rA: %s.rank === 'A', rB: %s.rank === 'B', rC: %s.rank === 'C', rD: %s.rank === 'D', rE: %s.rank === 'E'" % ((p,) * 6)

MARKET_JS = COMMON + """const V = { default: { label: 'DEFAULT', bal: 1240 }, poor: { label: 'LOW BALANCE', bal: 90 }, empty: { label: 'EMPTY', bal: 1240, none: true } };
class Component extends DCLogic {
  renderVals() {
    @@MUTE@@
    const s = this.state || {};
    const g = (k) => (s[k] !== undefined ? s[k] : P[k]);
    const view = g('view'); const v = V[view];
    const spent = s.spent || 0; const owned = s.owned || {}; const added = s.added || [];
    const bal = v.bal - spent; const filter = g('filter'); const modal = g('modal');
    const base = (v.none ? [] : POT).concat(added);
    const selId = g('sel') || 'p5';
    const mkp = (p) => { const need = p.cost - bal; return {
      id: p.id, name: p.name, eff: p.eff, cat: p.cat.toUpperCase(), cost: fmt(p.cost), rank: p.rank, @@RB@@, badgeCls: p.rank === 'S' ? ' lu-badge--special' : '',
      afford: need <= 0, poor: need > 0, need: fmt(Math.max(need, 0)), cls: (selId === p.id ? 'is-selected ' : '') + (p.rank === 'S' ? 'lu-potion--special ' : '') + (need > 0 ? 'is-locked' : ''),
      owned: owned[p.id] || 0, hasOwned: !!owned[p.id], open: () => this.setState({ sel: p.id, modal: 'contract' }) }; };
    const all = base.map(mkp);
    const list = all.filter((p) => filter === 'All' || p.rank === filter);
    const tp = base.find((p) => p.id === selId) || POT[4];
    const need = tp.cost - bal;
    const fname = g('fname'), frank = g('frank'), fcost = g('fcost'), fcat = g('fcat'), frule = g('frule');
    const cn = parseInt(fcost, 10);
    const costBad = fcost !== '' && !(cn >= 1 && cn <= 99999);
    const nameShort = fname.length > 0 && fname.trim().length < 2;
    const valid = fname.trim().length >= 2 && !!frank && cn >= 1 && cn <= 99999 && !!fcat && frule.trim().length >= 2;
    return {
      @@MUTEVALS@@,
      balance: fmt(bal), potions: list, none: !all.length, hasPotions: all.length > 0, noMatch: all.length > 0 && !list.length,
      chips: ['All'].concat(RANKS).map((r) => ({ label: r, pressed: filter === r ? 'true' : 'false', pick: () => this.setState({ filter: r }) })),
      contractOpen: modal === 'contract', closeModal: () => this.setState({ modal: '' }), canBuy: need > 0,
      mName: tp.name, mRank: tp.rank, mCost: fmt(tp.cost), mNeed: fmt(Math.max(need, 0)), mPoor: need > 0,
      buy: () => { const o = Object.assign({}, (this.state && this.state.owned) || {}); o[tp.id] = (o[tp.id] || 0) + 1; this.setState({ owned: o, spent: spent + tp.cost, modal: '', live: tp.name + ' bought for ' + tp.cost + ' Drachmae. It is in your Inventory.' }); },
      live: s.live || '',
      formOpen: !!g('form'), openForm: () => this.setState({ form: true, fname: '', frank: '', fcost: '', fcat: '', frule: '' }), closeForm: () => this.setState({ form: false }),
      fname, fcost, frule, nameShort, nameInvalid: nameShort ? 'true' : 'false', nameCls: nameShort ? 'is-error' : '', costBad, costInvalid: costBad ? 'true' : 'false', costCls: costBad ? 'is-error' : '',
      onName: (e) => this.setState({ fname: e.target.value.slice(0, 30) }), onCost: (e) => this.setState({ fcost: e.target.value.replace(/[^0-9]/g, '').slice(0, 5) }), onRule: (e) => this.setState({ frule: e.target.value.slice(0, 60) }),
      ranks: RANKS.map((r) => ({ label: r, pressed: frank === r ? 'true' : 'false', pick: () => this.setState({ frank: r }) })),
      cats: [{ v: '', label: 'Select a category', sel: !fcat }].concat(CATS.map((c) => ({ v: c, label: c, sel: fcat === c }))), onCat: (e) => this.setState({ fcat: e.target.value }),
      canSave: !valid,
      save: () => { const id = 'n' + (added.length + 1); this.setState({ added: added.concat([{ id, rank: frank, cat: fcat, name: fname.trim(), eff: frule.trim(), rule: frule.trim(), cost: cn }]), form: false, live: fname.trim() + ' is now in the Marketplace.' }); },
      views: Object.keys(V).map((k) => ({ label: V[k].label, cls: k === view ? 'on' : '', pick: () => this.setState({ view: k, spent: 0, owned: {}, added: [], modal: '', form: false, filter: 'All', live: '' }) }))
    };
  }
}"""

INV_JS = COMMON + """const OWN0 = { p3: 1, p5: 1, p7: 2, p9: 3 };
const V = { default: { label: 'DEFAULT' }, empty: { label: 'EMPTY', none: true } };
class Component extends DCLogic {
  renderVals() {
    @@MUTE@@
    const s = this.state || {};
    const g = (k) => (s[k] !== undefined ? s[k] : P[k]);
    const view = g('view'); const v = V[view];
    const filter = g('filter'); const sheet = g('sheet');
    const qty = Object.assign({}, v.none ? {} : OWN0, s.qty || {});
    if (P.zero && s.qty === undefined) qty[P.sheet] = 0;
    const mkp = (p) => ({ id: p.id, name: p.name, eff: p.eff, rule: p.rule, cat: p.cat.toUpperCase(), rank: p.rank, @@RB@@, qty: qty[p.id] || 0, badgeCls: p.rank === 'S' ? ' lu-badge--special' : '',
      cls: (p.rank === 'S' ? 'lu-potion--special ' : '') + ((qty[p.id] || 0) === 0 ? 'is-locked' : ''), open: () => this.setState({ sheet: p.id, granted: false }) });
    const have = POT.filter((p) => (qty[p.id] || 0) > 0 || sheet === p.id && (g('zero') || s.granted)).map(mkp);
    const groups = RANKS.filter((r) => filter === 'All' || filter === r).map((r) => {
      const ps = have.filter((p) => p.rank === r);
      return { rank: r, rS: r === 'S', rA: r === 'A', rB: r === 'B', rC: r === 'C', rD: r === 'D', rE: r === 'E', potions: ps, has: ps.length > 0, empty: ps.length === 0 };
    });
    const tp = POT.find((p) => p.id === sheet) || POT[6];
    const sp = mkp(tp);
    const q = qty[tp.id] || 0;
    const total = have.reduce((a, p) => a + p.qty, 0);
    return {
      @@MUTEVALS@@,
      groups, none: !have.length, hasPotions: have.length > 0, balance: '1,240', totalLabel: total + ' POTIONS OWNED',
      chips: ['All'].concat(RANKS).map((r) => ({ label: r, pressed: filter === r ? 'true' : 'false', pick: () => this.setState({ filter: r }) })),
      sheetOpen: !!sheet, closeSheet: () => this.setState({ sheet: '', granted: false }), sp, q, hasQty: q > 0, noQty: q === 0, granted: !!s.granted,
      use: () => { const x = Object.assign({}, (this.state && this.state.qty) || {}); x[tp.id] = Math.max(0, q - 1); this.setState({ qty: x, granted: true, live: 'Permission granted: ' + tp.name + '. The potion was consumed.' }); },
      live: s.live || '',
      views: Object.keys(V).map((k) => ({ label: V[k].label, cls: k === view ? 'on' : '', pick: () => this.setState({ view: k, qty: {}, sheet: '', granted: false, filter: 'All', live: '' }) }))
    };
  }
}"""

def js(t, P):
    return (t.replace("@@MUTE@@", MUTE_JS).replace("@@MUTEVALS@@", MUTE_VALS).replace("@@RB@@", RB("p")).replace("@@P@@", json.dumps(P)))

CSS = M.CSS + PHONE_TILE_CSS + (
 ".pp{display:flex;align-items:center;gap:12px;padding:12px;background:#061426;border:1px solid #4676AB;margin-bottom:8px;cursor:pointer;color:#EAF4FF}.pp.is-locked .nm{color:#8FB4DB}.pp .nm{font:700 14px/18px Orbitron,sans-serif;letter-spacing:.06em;text-transform:uppercase}.pp .sub{margin-top:4px;font:500 12px/16px 'Space Grotesk',sans-serif;letter-spacing:.1em;color:#8FB4DB}"
 ".gh{display:flex;align-items:center;gap:14px;margin:6px 0 14px}.gh:not(:first-child){margin-top:26px}.gh span.t{font:700 13px/1 Orbitron,sans-serif;letter-spacing:.2em}.gh i{flex:1;height:1px;background:#1B3556}"
 ".none{padding:18px 20px;border:1px dashed #2A4263;color:#8FB4DB;font:500 13px/18px 'Space Grotesk',sans-serif;letter-spacing:.12em;text-transform:uppercase}"
 ".lu-potion.is-locked{opacity:1}")

def rk_if(prefix, size):
    return M.rkif(prefix, size)

CHIPS = M.CHIPS
LIVE = M.LIVE
CONTRACT = M.CONTRACT
def SUBROW(active, phone):
    mk = lambda a: ('<div class="lu-sub" role="tablist"><button role="tab" aria-selected="%s">Marketplace</button><button role="tab" aria-selected="%s">Inventory</button></div>' % (("true", "false") if a == "market" else ("false", "true")))
    if phone:
        right = '<button class="lu-icobtn" aria-label="Create potion" onClick="{{openForm}}" style="border-color:#4676AB;color:#00D9FF">' + lic("plus", 22) + '</button>' if active == "market" else ''
        return '<div style="position:absolute;left:16px;right:16px;top:116px;display:flex;align-items:center;justify-content:space-between">' + mk(active) + right + '</div>'
    right = '<button class="lu-btn lu-btn--sm lu-btn--secondary" onClick="{{openForm}}">' + lic("plus", 18) + ' Create potion</button>' if active == "market" else '<span class="cap">{{totalLabel}}</span>'
    return '<div style="position:absolute;left:80px;right:80px;top:92px;display:flex;align-items:center;justify-content:space-between">' + mk(active) + right + '</div>'

def sheet(kind, phone):
    b = " lu-sheet--bottom" if phone else ""
    dn = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
    if kind == "create":
        return T('<sc-if value="{{formOpen}}" hint-placeholder-val="{{ true }}"><div class="lu-scrim"></div><aside class="lu-sheet@@B@@" role="dialog" aria-modal="true" aria-labelledby="fh"><div class="lu-sheet__head"><span id="fh">Create potion</span><button class="lu-icobtn" aria-label="Close" onClick="{{closeForm}}">@@x@@</button></div>'
          '<div class="lu-sheet__body" style="display:flex;flex-direction:column;gap:18px">'
          '<div class="lu-field fw"><label class="lu-label" for="pn">Potion name</label><input id="pn" class="lu-input {{nameCls}}" value="{{fname}}" onInput="{{onName}}" aria-invalid="{{nameInvalid}}" placeholder="Enter a potion name" autocomplete="off"><sc-if value="{{nameShort}}" hint-placeholder-val="{{ false }}"><div class="lu-msg">@@a@@NAME IS TOO SHORT</div></sc-if></div>'
          '<div class="lu-field fw"><span class="lu-label">Rank</span><div class="lu-chips" role="group" aria-label="Rank"><sc-for list="{{ranks}}" as="r" hint-placeholder-count="6"><button class="lu-chip" aria-pressed="{{r.pressed}}" onClick="{{r.pick}}">{{r.label}}</button></sc-for></div></div>'
          '<div class="lu-field fw"><label class="lu-label" for="pc">Cost</label><div class="lu-affix {{costCls}}"><input id="pc" class="lu-input {{costCls}}" inputmode="numeric" value="{{fcost}}" onInput="{{onCost}}" aria-invalid="{{costInvalid}}" placeholder="0"><span class="lu-unit" aria-hidden="true">DR</span></div><sc-if value="{{costBad}}" hint-placeholder-val="{{ false }}"><div class="lu-msg">@@a@@INVALID COST</div></sc-if></div>'
          '<div class="lu-field fw"><label class="lu-label" for="pk">Category</label><div class="lu-selectwrap"><select id="pk" class="lu-select" onInput="{{onCat}}"><sc-for list="{{cats}}" as="c" hint-placeholder-count="7"><option value="{{c.v}}" selected="{{c.sel}}">{{c.label}}</option></sc-for></select>@@dn@@</div></div>'
          '<div class="lu-field fw"><label class="lu-label" for="pr">Usage rule</label><input id="pr" class="lu-input" value="{{frule}}" onInput="{{onRule}}" placeholder="When and how it can be used" autocomplete="off"><div class="lu-help">For example: Use anytime. Weekends only.</div></div>'
          '<div class="cap" style="letter-spacing:.14em;line-height:18px">POTIONS ARE FREE TO CREATE. YOU PAY DRACHMAE ONLY WHEN YOU BUY ONE.</div></div>'
          '<div class="lu-sheet__foot"><button class="lu-btn lu-btn--sm" style="flex:1" disabled="{{canSave}}" onClick="{{save}}">Create potion</button><button class="lu-btn lu-btn--sm lu-btn--secondary" onClick="{{closeForm}}">Cancel</button></div></aside></sc-if>',
          B=b, x=lic("x", 22), a=svg("alert", 16), dn=dn)
    return T('<sc-if value="{{sheetOpen}}" hint-placeholder-val="{{ true }}"><div class="lu-scrim" onClick="{{closeSheet}}"></div><aside class="lu-sheet@@B@@" role="dialog" aria-modal="true" aria-labelledby="ph"><div class="lu-sheet__head"><span id="ph">Potion detail</span><button class="lu-icobtn" aria-label="Close" onClick="{{closeSheet}}">@@x@@</button></div>'
      '<div class="lu-sheet__body"><div style="display:flex;align-items:center;gap:18px">@@big@@<div><span class="lu-badge{{sp.badgeCls}}">{{sp.cat}}</span><h2 style="margin:10px 0 0;font:700 20px/1.2 Orbitron,sans-serif;letter-spacing:.08em;text-transform:uppercase">{{sp.name}}</h2></div></div>'
      '<div style="margin-top:20px;border-top:1px solid #1B3556"><div class="fx"><span class="cap">ALLOWS</span><b style="font-size:13px;text-align:right">{{sp.eff}}</b></div><div class="fx"><span class="cap">USAGE RULE</span><b style="font-size:13px">{{sp.rule}}</b></div><div class="fx"><span class="cap">QUANTITY OWNED</span><b>×{{q}}</b></div></div>'
      '<sc-if value="{{granted}}" hint-placeholder-val="{{ false }}"><p role="status" style="margin:20px 0 0;display:flex;align-items:center;gap:10px;color:#34D399;font:700 14px/20px Orbitron,sans-serif;letter-spacing:.14em">@@ck@@PERMISSION GRANTED</p></sc-if>'
      '<sc-if value="{{noQty}}" hint-placeholder-val="{{ false }}"><p style="margin:20px 0 0;font:400 15px/22px \'Space Grotesk\',sans-serif;color:#C5DAF0">None left. Buy it again in the Marketplace.</p></sc-if></div>'
      '<div class="lu-sheet__foot"><button class="lu-btn lu-btn--block" disabled="{{noQty}}" onClick="{{use}}">Use potion</button></div></aside></sc-if>',
      B=b, x=lic("x", 22), big=rk_if("sp", 56), ck=lic("check", 18, 2.25))

def market(phone, view, modal, sel, frm, fv, cid, ttl, strip_on, live=True):
    P = {"view": view, "filter": "All", "modal": modal, "sel": sel, "form": frm, "fname": fv[0], "frank": fv[1], "fcost": fv[2], "fcat": fv[3], "frule": fv[4]}
    top = (phone_bar("market") if phone else topbar("market").replace("1,240</span>", "{{balance}}</span>"))
    if phone:
        top = top.replace("1,240</span>", "{{balance}}</span>")
        cards = ('<div class="pp {{p.cls}}" role="button" tabindex="0" onClick="{{p.open}}" aria-label="{{p.name}}, rank {{p.rank}}, {{p.cost}} Drachmae">' + rk_if("p", 44) + '<div style="flex:1;min-width:0"><div class="nm">{{p.name}}</div><div class="sub">{{p.cat}}  ·  {{p.eff}}</div></div>'
                 '<div style="text-align:right"><sc-if value="{{p.afford}}" hint-placeholder-val="{{ true }}"><span class="lu-drach lu-drach--sm"><b>{{p.cost}}</b></span></sc-if><sc-if value="{{p.poor}}" hint-placeholder-val="{{ false }}"><span class="lu-need" style="font-size:12px">Need {{p.need}}</span></sc-if><sc-if value="{{p.hasOwned}}" hint-placeholder-val="{{ false }}"><div class="lu-badge lu-badge--success" style="margin-top:6px">×{{p.owned}}</div></sc-if></div></div>')
        body = T('<div style="padding:12px"><div style="overflow-x:auto;padding-bottom:8px">@@chips@@</div><div style="margin-top:12px"><sc-if value="{{hasPotions}}" hint-placeholder-val="{{ true }}"><sc-for list="{{potions}}" as="p" hint-placeholder-count="10">@@cards@@</sc-for></sc-if>@@empty@@</div></div>', chips=CHIPS.replace('class="lu-chips"', 'class="lu-chips" style="flex-wrap:nowrap"'), cards=cards, empty=M.EMPTY.replace("padding:72px 24px", "padding:32px 8px"))
        inner = SUBROW("market", True) + window(16, 172, 358, 644, "MARKETPLACE", body) + LIVE + '<div style="position:absolute;left:0;top:0;width:390px;height:844px">' + sheet("create", True) + CONTRACT + '</div>'
        shell = page_shell(inner, cid, W=390, H=844, top=top, scrimcss="rgba(2,8,23,.6)", mute=(8, 0))
        return doc(ttl, 390, 844, CSS, shell, js(MARKET_JS, P))
    body = T('<div style="padding:20px 24px">@@chips@@<div style="margin-top:20px"><sc-if value="{{hasPotions}}" hint-placeholder-val="{{ true }}"><div class="pc" style="grid-template-columns:repeat(4,minmax(0,1fr))"><sc-for list="{{potions}}" as="p" hint-placeholder-count="10">@@card@@</sc-for></div></sc-if>@@empty@@</div></div>', chips=CHIPS, card=M.POTCARD(), empty=M.EMPTY)
    inner = SUBROW("market", False) + '<div class="fu">' + window(80, 160, 1280, 650, "MARKETPLACE", body) + '</div>' + LIVE + '<div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:none"><div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:auto">' + sheet("create", False) + CONTRACT + '</div></div>' + (strip("views", "PREVIEW STATE (CANVAS ONLY)", 3) if strip_on else "")
    return doc(ttl, 1440, 900, CSS, page_shell(inner, cid, top=top), js(MARKET_JS, P))

def inventory(phone, view, sheet_id, zero, cid, ttl, strip_on):
    P = {"view": view, "filter": "All", "sheet": sheet_id, "zero": zero}
    top = phone_bar("market") if phone else topbar("market")
    if phone:
        grp = ('<sc-for list="{{groups}}" as="g" hint-placeholder-count="6"><div><div class="gh"><span class="t">' + rk_if("g", 28) + '</span><i></i></div><sc-if value="{{g.has}}" hint-placeholder-val="{{ true }}"><sc-for list="{{g.potions}}" as="p" hint-placeholder-count="2">'
               '<div class="pp {{p.cls}}" role="button" tabindex="0" onClick="{{p.open}}" aria-label="{{p.name}}, rank {{p.rank}}, owned {{p.qty}}">' + rk_if("p", 40) + '<div style="flex:1;min-width:0"><div class="nm">{{p.name}}</div><div class="sub">{{p.cat}}</div></div><span class="lu-badge">×{{p.qty}}</span></div></sc-for></sc-if>'
               '<sc-if value="{{g.empty}}" hint-placeholder-val="{{ false }}"><div class="none">No {{g.rank}}-Rank potions owned</div></sc-if></div></sc-for>')
        body = T('<div style="padding:12px"><div style="overflow-x:auto;padding-bottom:8px">@@chips@@</div><div style="margin-top:12px"><sc-if value="{{none}}" hint-placeholder-val="{{ false }}"><div class="lu-empty" style="padding:32px 8px">' + lic("flask", 44, 1.25) + '<h3>No potions owned</h3><p>Buy potions in the Marketplace. They show up here, ready to use.</p><button class="lu-btn">Open marketplace</button></div></sc-if>@@grp@@</div></div>',
                 chips=CHIPS.replace('class="lu-chips"', 'class="lu-chips" style="flex-wrap:nowrap"'), grp=grp)
        inner = SUBROW("inv", True) + window(16, 172, 358, 644, "INVENTORY", body) + LIVE + '<div style="position:absolute;left:0;top:0;width:390px;height:844px">' + sheet("detail", True) + '</div>'
        return doc(ttl, 390, 844, CSS, page_shell(inner, cid, W=390, H=844, top=top, scrimcss="rgba(2,8,23,.6)", mute=(8, 0)), js(INV_JS, P))
    grp = ('<sc-for list="{{groups}}" as="g" hint-placeholder-count="6"><div><div class="gh"><span class="t" style="display:flex;align-items:center;gap:12px">' + rk_if("g", 32) + '<span>{{g.rank}} RANK</span></span><i></i></div><sc-if value="{{g.has}}" hint-placeholder-val="{{ true }}"><div class="pc" style="grid-template-columns:repeat(4,minmax(0,1fr))"><sc-for list="{{g.potions}}" as="p" hint-placeholder-count="2">'
           '<div class="lu-potion {{p.cls}}" role="button" tabindex="0" onClick="{{p.open}}" aria-label="{{p.name}}, rank {{p.rank}}, owned {{p.qty}}"><span class="lu-potion__top">' + rk_if("p", 44) + '<span class="lu-badge{{p.badgeCls}}">{{p.cat}}</span></span><h3 class="lu-potion__name">{{p.name}}</h3><p class="lu-potion__effect">{{p.eff}}</p><span class="lu-potion__foot"><span class="cap">OWNED</span><span class="lu-badge lu-badge--success">×{{p.qty}}</span></span></div></sc-for></div></sc-if>'
           '<sc-if value="{{g.empty}}" hint-placeholder-val="{{ false }}"><div class="none">No {{g.rank}}-Rank potions owned</div></sc-if></div></sc-for>')
    body = T('<div style="padding:20px 24px">@@chips@@<div style="margin-top:20px"><sc-if value="{{none}}" hint-placeholder-val="{{ false }}"><div class="lu-empty" style="padding:72px 24px">' + lic("flask", 44, 1.25) + '<h3>No potions owned</h3><p>Buy potions in the Marketplace. They show up here, ready to use.</p><button class="lu-btn">Open marketplace</button></div></sc-if>@@grp@@</div></div>', chips=CHIPS, grp=grp)
    inner = SUBROW("inv", False) + '<div class="fu">' + window(80, 160, 1280, 650, "INVENTORY", body) + '</div>' + LIVE + '<div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:none"><div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:auto">' + sheet("detail", False) + '</div></div>' + (strip("views", "PREVIEW STATE (CANVAS ONLY)", 2) if strip_on else "")
    return doc(ttl, 1440, 900, CSS, page_shell(inner, cid, top=top), js(INV_JS, P))

FV = ("Coffee break", "D", "120", "Rest", "Use anytime.")
def build():
    f, B = {}, []
    sp = [
     # (file, kind, args..., title, interactive)
     ("R-E6-Market-Desktop.dc.html", lambda c: market(False, "default", "", "", False, ("", "", "", "", ""), c, "Market · Marketplace", True), "Marketplace · Desktop (final, try it)", True),
     ("R-E6-Market-Form.dc.html", lambda c: market(False, "default", "", "", True, FV, c, "Market · Create potion", False), "Create potion form", False),
     ("R-E6-Market-Contract.dc.html", lambda c: market(False, "default", "contract", "p5", False, ("", "", "", "", ""), c, "Market · Reward contract", False), "Reward contract", False),
     ("R-E6-Market-Poor.dc.html", lambda c: market(False, "poor", "contract", "p2", False, ("", "", "", "", ""), c, "Market · Can't afford", False), "Can't afford · contract with Buy disabled", False),
     ("R-E6-Market-Empty.dc.html", lambda c: market(False, "empty", "", "", False, ("", "", "", "", ""), c, "Market · Empty", False), "Marketplace · Empty state", False),
     ("R-E6-Inv-Desktop.dc.html", lambda c: inventory(False, "default", "", False, c, "Market · Inventory", True), "Inventory · Desktop (try it: open a potion)", True),
     ("R-E6-Inv-Sheet.dc.html", lambda c: inventory(False, "default", "p7", False, c, "Market · Potion detail", False), "Inventory · Potion detail sheet", False),
     ("R-E6-Inv-Zero.dc.html", lambda c: inventory(False, "default", "p3", True, c, "Market · Quantity 0", False), "Inventory · Quantity 0 (after the last use)", False),
     ("R-E6-Market-Phone.dc.html", lambda c: market(True, "default", "", "", False, ("", "", "", "", ""), c, "Market · Phone", False), "Marketplace · Phone (try it)", True),
     ("R-E6-Market-PhoneContract.dc.html", lambda c: market(True, "poor", "contract", "p2", False, ("", "", "", "", ""), c, "Market · Phone can't afford", False), "Marketplace · Phone · can't afford", False),
     ("R-E6-Market-PhoneForm.dc.html", lambda c: market(True, "default", "", "", True, FV, c, "Market · Phone form", False), "Marketplace · Phone · create potion", False),
     ("R-E6-Market-PhoneEmpty.dc.html", lambda c: market(True, "empty", "", "", False, ("", "", "", "", ""), c, "Market · Phone empty", False), "Marketplace · Phone · empty", False),
     ("R-E6-Inv-Phone.dc.html", lambda c: inventory(True, "default", "", False, c, "Market · Phone inventory", False), "Inventory · Phone (try it)", True),
     ("R-E6-Inv-PhoneSheet.dc.html", lambda c: inventory(True, "default", "p7", False, c, "Market · Phone potion detail", False), "Inventory · Phone · potion detail", False),
    ]
    for i, (fn, fun, title, inter) in enumerate(sp):
        f[fn] = fun("hx-e6%02d" % i)
        B.append((fn, title, inter, fn.find("Phone") >= 0 or "Inv-Phone" in fn))
    return f, B

if __name__ == "__main__":
    f, B = build()
    for n, t in f.items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
