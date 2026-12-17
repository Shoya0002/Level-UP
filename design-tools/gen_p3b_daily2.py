"""Phase 3b · Round E.2b — Quests: Daily (picked C · list + detail): final desktop, phone, New Daily Quest form, empty state."""
import json, os
from gen_p3b_app import *
import gen_p3b_quests as Q0

DLOGIC = """const BASE = [
  { id: '1', name: 'Morning workout', rank: 'C', cat: 'Health', xp: 40, dr: 20 },
  { id: '2', name: 'Read 20 pages', rank: 'D', cat: 'Studies', xp: 25, dr: 12 },
  { id: '3', name: 'Budget review', rank: 'D', cat: 'Career', xp: 25, dr: 12 },
  { id: '4', name: 'Inbox zero', rank: 'E', cat: 'Career', xp: 10, dr: 5 }
];
const RW = { C: [40, 20], D: [25, 12], E: [10, 5] };
const CATS = ['Career', 'Health', 'Studies'];
const P = @@P@@;
const V = {
  default: { label: 'DEFAULT', done: { '4': 1 } },
  cleared: { label: 'ALL DONE', done: { '1': 1, '2': 1, '3': 1, '4': 1 } },
  empty:   { label: 'EMPTY', none: true }
};
class Component extends DCLogic {
  renderVals() {
    %s
    const s = this.state || {};
    const g = (k) => (s[k] !== undefined ? s[k] : P[k]);
    const view = g('view');
    const v = V[view];
    const extra = s.extra || {};
    const hold = s.hold || '';
    const added = s.added || [];
    const start = (id) => {
      this.setState({ hold: id, shake: '' });
      clearTimeout(this._t);
      this._t = setTimeout(() => {
        const q = BASE.find((x) => x.id === id);
        const e = Object.assign({}, (this.state && this.state.extra) || {}); e[id] = 1;
        this.setState({ extra: e, hold: '', live: q.name + ' complete, plus ' + q.xp + ' XP and ' + q.dr + ' Drachmae' });
      }, 1200);
    };
    const stop = () => {
      clearTimeout(this._t);
      const h = this.state && this.state.hold;
      if (h) { this.setState({ hold: '', shake: h }); clearTimeout(this._u); this._u = setTimeout(() => this.setState({ shake: '' }), 400); }
    };
    const list0 = (v.none ? [] : BASE).concat(added);
    const done = Object.assign({}, v.done || {}, extra);
    const pend = list0.filter((q) => !done[q.id] && !q.tomorrow);
    const nextId = pend.length ? pend[0].id : '';
    const selId = g('sel') || nextId || (list0[0] ? list0[0].id : '');
    const mk = (q) => ({
      id: q.id, name: q.name, rank: q.rank, cat: q.cat.toUpperCase(),
      xpLabel: '+' + q.xp + ' XP', lossLabel: q.tomorrow ? 'NOT AT STAKE YET' : '−' + q.xp + ' XP IF FAILED', drLabel: '+' + q.dr, dr: q.dr,
      isDone: !!done[q.id], pending: !done[q.id] && !q.tomorrow, tomorrow: !!q.tomorrow,
      statusLabel: done[q.id] ? 'Complete' : q.tomorrow ? 'Starts tomorrow' : 'Pending',
      statusCls: done[q.id] ? 'lu-badge--success' : q.tomorrow ? 'lu-badge--warning' : 'lu-badge--neutral',
      nameCls: done[q.id] ? 'd' : '', holdCls: hold === q.id ? 'is-holding' : (s.shake === q.id ? 'is-denied' : ''), p: hold === q.id ? '100%%' : '0%%',
      nextCls: nextId === q.id ? 'is-next' : '', holdText: hold === q.id ? 'KEEP HOLDING…' : 'HOLD TO COMPLETE',
      selCls: selId === q.id ? 'sel' : '', select: () => this.setState({ sel: q.id, detail: true }),
      down: () => start(q.id), up: stop, noMenu: (e) => e.preventDefault(),
      kdown: (e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); start(q.id); } }
    });
    const quests = list0.map(mk);
    const sel = quests.find((q) => q.id === selId);
    const left = pend.length;
    const fname = g('fname'), frank = g('frank'), fcat = g('fcat');
    const nameShort = fname.length > 0 && fname.trim().length < 2;
    const valid = fname.trim().length >= 2 && !!frank && !!fcat;
    const rw = RW[frank] || [0, 0];
    const close = () => this.setState({ form: false });
    return {
      %s,
      quests, none: !!v.none && !added.length, hasQuests: !(v.none && !added.length),
      countLabel: !list0.length ? 'NO QUESTS' : left + ' PENDING  ·  ' + quests.filter((q) => q.isDone).length + ' DONE',
      timeLabel: left ? '6H 12M LEFT' : 'RESETS IN 6H 12M',
      hasSel: !!sel, sel: sel || {}, selText: !sel ? '' : sel.isDone ? 'Completed today. The reward has been added to your XP and Drachmae.' : sel.tomorrow ? 'Starts tomorrow at 12:00 AM. It can not be completed today and nothing is at stake yet.' : 'Hold the button for 1.2 seconds to complete it. If the day ends first, the XP shown is deducted.',
      live: s.live || '', detailOpen: !!g('detail'), closeDetail: () => this.setState({ detail: false }),
      formOpen: !!g('form'), openForm: () => this.setState({ form: true, fname: '', frank: '', fcat: '' }), closeForm: close,
      fname, nameShort, nameInvalid: nameShort ? 'true' : 'false', nameCls: nameShort ? 'is-error' : '', onName: (e) => this.setState({ fname: e.target.value.slice(0, 40) }),
      ranks: ['C', 'D', 'E'].map((r) => ({ label: r, checked: frank === r ? 'true' : 'false', pick: () => this.setState({ frank: r }) })),
      cats: [{ v: '', label: 'Select a domain', sel: !fcat }].concat(CATS.map((c) => ({ v: c, label: c, sel: fcat === c }))), onCat: (e) => this.setState({ fcat: e.target.value }),
      hasRank: !!frank, noRank: !frank, fxp: '+' + rw[0] + ' XP', floss: '−' + rw[0] + ' XP', fdr: '+' + rw[1],
      canSave: !valid,
      save: () => { const id = 'n' + (added.length + 1); this.setState({ added: added.concat([{ id, name: fname.trim(), rank: frank, cat: fcat, xp: rw[0], dr: rw[1], tomorrow: true }]), form: false, sel: id, live: fname.trim() + ' added. It starts tomorrow.' }); },
      views: Object.keys(V).map((k) => ({ label: V[k].label, cls: k === view ? 'on' : '', pick: () => { clearTimeout(this._t); this.setState({ view: k, extra: {}, added: [], hold: '', live: '', sel: '', form: false, detail: false }); } }))
    };
  }
}""" % (MUTE_JS, MUTE_VALS)

FORM = lambda phone: T(
    '<sc-if value="{{formOpen}}" hint-placeholder-val="{{ @@F@@ }}"><div class="lu-scrim"></div>'
    '<aside class="lu-sheet@@B@@" role="dialog" aria-modal="true" aria-labelledby="fh"><div class="lu-sheet__head"><span id="fh">New daily quest</span><button class="lu-icobtn" aria-label="Close" onClick="{{closeForm}}">@@x@@</button></div>'
    '<div class="lu-sheet__body" style="display:flex;flex-direction:column;gap:@@G@@px">'
    '<div class="lu-field fw"><label class="lu-label" for="qn">Quest name</label><input id="qn" class="lu-input {{nameCls}}" value="{{fname}}" onInput="{{onName}}" aria-invalid="{{nameInvalid}}" placeholder="Enter a quest name" autocomplete="off">'
    '<sc-if value="{{nameShort}}" hint-placeholder-val="{{ false }}"><div class="lu-msg">@@a@@NAME IS TOO SHORT</div></sc-if></div>'
    '<div class="lu-field fw"><span class="lu-label" id="rl">Rank</span><div class="lu-seg" role="radiogroup" aria-labelledby="rl" style="display:flex;width:100%"><sc-for list="{{ranks}}" as="r" hint-placeholder-count="3"><button role="radio" aria-checked="{{r.checked}}" style="flex:1" onClick="{{r.pick}}">{{r.label}}</button></sc-for></div>'
    '<div class="lu-help">Daily quests use ranks C, D and E.</div></div>'
    '<div class="lu-field fw"><label class="lu-label" for="qc">Domain</label><div class="lu-selectwrap"><select id="qc" class="lu-select" onInput="{{onCat}}"><sc-for list="{{cats}}" as="c" hint-placeholder-count="4"><option value="{{c.v}}" selected="{{c.sel}}">{{c.label}}</option></sc-for></select>@@dn@@</div></div>'
    '<div style="padding:14px 16px;border:1px solid #2F8CFF47;background:#0B234080"><div class="cap" style="margin-bottom:8px">SET BY THE SYSTEM</div>'
    '<sc-if value="{{hasRank}}" hint-placeholder-val="{{ true }}"><div style="display:flex;justify-content:space-between;font:700 14px/1 Orbitron,sans-serif;letter-spacing:.06em"><span>{{fxp}}</span><span style="color:#FF6B6B">{{floss}} IF FAILED</span><span>{{fdr}} DR</span></div></sc-if>'
    '<sc-if value="{{noRank}}" hint-placeholder-val="{{ false }}"><div class="lu-help">Choose a rank to see the reward and the penalty.</div></sc-if></div>'
    '<div class="cap" style="letter-spacing:.14em;line-height:18px">STARTS TOMORROW. DAILY QUESTS CAN NOT BE PAUSED OR DELETED.</div></div>'
    '<div class="lu-sheet__foot"><button class="lu-btn lu-btn--sm" style="flex:1" disabled="{{canSave}}" onClick="{{save}}">Save quest</button><button class="lu-btn lu-btn--sm lu-btn--secondary" onClick="{{closeForm}}">Cancel</button></div></aside></sc-if>',
    F="true", B=" lu-sheet--bottom" if phone else "", G="20", x=lic("x", 22), a=svg("alert", 16), dn=svg("alert", 0) if False else '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>')

DETAIL = lambda: T('<sc-if value="{{hasSel}}" hint-placeholder-val="{{ true }}"><div style="padding:24px 24px">'
    '<div style="display:flex;align-items:center;gap:16px">@@rk@@<div style="min-width:0"><div class="cap">{{sel.cat}}</div><h2 style="margin:6px 0 0;font:700 20px/1.2 Orbitron,sans-serif;letter-spacing:.08em;text-transform:uppercase">{{sel.name}}</h2></div></div>'
    '<div style="margin-top:12px"><span class="lu-badge {{sel.statusCls}}">{{sel.statusLabel}}</span></div>'
    '<div style="margin-top:20px;border-top:1px solid #1B3556"><div class="fx"><span class="cap">REWARD</span><b>{{sel.xpLabel}}</b></div><div class="fx"><span class="cap">DRACHMAE</span><b>{{sel.drLabel}}</b></div>'
    '<div class="fx"><span class="cap">IF FAILED</span><b style="color:#FF6B6B;font-size:14px">{{sel.lossLabel}}</b></div><div class="fx"><span class="cap">DEADLINE</span><b style="font-size:14px">DAY END · 12:00 AM</b></div></div>'
    '<p style="margin:20px 0 0;font:400 15px/22px \'Space Grotesk\',sans-serif;color:#C5DAF0">{{selText}}</p></div></sc-if>', rk=rk("D", 56))

CSS = Q0.CSS + PHONE_TILE_CSS + (
 ".qr.p{flex-direction:column;align-items:stretch;gap:10px;padding:12px 14px;min-height:0}.qr.p .l1{display:flex;align-items:center;gap:12px}.qr.p .lu-hold{width:100%;height:44px}.qr.p .qn{font-size:15px;white-space:nowrap}"
 ".bsheet{position:absolute;left:0;right:0;bottom:0;top:0}")
HOLD = Q0.HOLD
EMPTY = Q0.EMPTY
LIVE = Q0.LIVE

def desktop(view, form, fname, frank, fcat, cid, ttl, strip_on):
    left = T('<div style="padding:20px"><sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="qr {{q.selCls}}" onClick="{{q.select}}"><span class="lu-quest__rk">{{q.rank}}</span><div style="flex:1;min-width:0"><div class="qn {{q.nameCls}}" style="font-size:16px">{{q.name}}</div><div class="meta">{{q.cat}}  ·  {{q.statusLabel}}</div></div>'
             '<span class="xv" style="width:76px;text-align:right">{{q.xpLabel}}</span>@@hold@@</div></sc-for>@@foot@@</sc-if>@@empty@@</div>', hold=HOLD.replace("width:200px", ""), foot=Q0.FOOT, empty=EMPTY)
    sub = Q0.SUBROW.replace('<button class="lu-btn lu-btn--sm lu-btn--secondary">New daily quest</button>', '<button class="lu-btn lu-btn--sm lu-btn--secondary" onClick="{{openForm}}">New daily quest</button>')
    inner = (sub + '<div class="fu">' + window(80, 160, 760, 650, "DAILY QUESTS", left) + window(880, 160, 480, 650, "QUEST DETAIL", DETAIL()) + '</div>' + LIVE +
             '<div style="position:absolute;left:0;top:0;right:0;bottom:0;pointer-events:none"><div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:auto">' + FORM(False) + '</div></div>' + (strip("views", "PREVIEW STATE (CANVAS ONLY)", 3) if strip_on else ""))
    P = json.dumps({"view": view, "sel": "", "form": form, "detail": False, "fname": fname, "frank": frank, "fcat": fcat})
    return doc(ttl, 1440, 900, CSS, page_shell(inner, cid, top=topbar("quests")), T(DLOGIC, P=P))

def phone(view, form, detail, fname, frank, fcat, cid, ttl):
    qlist = T('<div style="padding:12px"><sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{quests}}" as="q" hint-placeholder-count="4"><div class="qr p {{q.selCls}}"><div class="l1" onClick="{{q.select}}"><span class="lu-quest__rk">{{q.rank}}</span><div style="flex:1;min-width:0"><div class="qn {{q.nameCls}}">{{q.name}}</div><div class="meta">{{q.cat}}  ·  {{q.statusLabel}}</div></div><span class="xv">{{q.xpLabel}}</span></div>@@hold@@</div></sc-for></sc-if>@@empty@@</div>',
              hold=HOLD, empty=EMPTY.replace('padding:72px 24px', 'padding:40px 8px'))
    sub = ('<div style="position:absolute;left:16px;right:16px;top:116px;display:flex;align-items:center;justify-content:space-between"><div class="lu-sub" role="tablist"><button role="tab" aria-selected="true">Daily</button><button role="tab" aria-selected="false">Special</button></div>'
           '<button class="lu-icobtn" aria-label="New daily quest" onClick="{{openForm}}" style="border-color:#4676AB;color:#00D9FF">' + lic("plus", 22) + '</button></div>') if "plus" in LUC_ else ''
    cnt = '<div class="cap" style="position:absolute;left:16px;right:16px;top:172px;display:flex;justify-content:space-between"><span>{{countLabel}}</span><span>{{timeLabel}}</span></div>'
    sheet = T('<sc-if value="{{detailOpen}}" hint-placeholder-val="{{ false }}"><div class="lu-scrim" onClick="{{closeDetail}}"></div><aside class="lu-sheet lu-sheet--bottom" role="dialog" aria-modal="true" aria-labelledby="dh"><div class="lu-sheet__head"><span id="dh">Quest detail</span><button class="lu-icobtn" aria-label="Close" onClick="{{closeDetail}}">@@x@@</button></div><div class="lu-sheet__body" style="padding:0">@@d@@</div></aside></sc-if>', x=lic("x", 22), d=DETAIL())
    inner = sub + cnt + window(16, 200, 358, 616, "DAILY QUESTS", qlist) + LIVE + '<div style="position:absolute;left:0;top:0;width:390px;height:844px">' + sheet + FORM(True) + '</div>'
    top = phone_bar("quests")
    P = json.dumps({"view": view, "sel": "", "form": form, "detail": detail, "fname": fname, "frank": frank, "fcat": fcat})
    body = page_shell(inner, cid, W=390, H=844, top=top, scrimcss="rgba(2,8,23,.6)", mute=(8, 0))
    return doc(ttl, 390, 844, CSS, body, T(DLOGIC, P=P))

LUC_ = {"plus": 1}
from gen_p3b_home import LUC
LUC["plus"] = '<path d="M5 12h14"/><path d="M12 5v14"/>'

def build():
    f = {}
    f["R-E3-Daily-Desktop.dc.html"] = desktop("default", False, "", "", "", "hx-e31", "Quests: Daily · Desktop", True)
    f["R-E3-Daily-Form.dc.html"] = desktop("default", True, "Meditate 10 minutes", "E", "Health", "hx-e32", "Quests: Daily · New daily quest", False)
    f["R-E3-Daily-Empty.dc.html"] = desktop("empty", False, "", "", "", "hx-e33", "Quests: Daily · Empty", False)
    f["R-E3-Daily-Phone.dc.html"] = phone("default", False, False, "", "", "", "hx-e34", "Quests: Daily · Phone")
    f["R-E3-Daily-PhoneDetail.dc.html"] = phone("default", False, True, "", "", "", "hx-e35", "Quests: Daily · Phone detail")
    f["R-E3-Daily-PhoneForm.dc.html"] = phone("default", True, False, "Meditate 10 minutes", "E", "Health", "hx-e36", "Quests: Daily · Phone form")
    f["R-E3-Daily-PhoneEmpty.dc.html"] = phone("empty", False, False, "", "", "", "hx-e37", "Quests: Daily · Phone empty")
    return f

if __name__ == "__main__":
    for n, t in build().items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
