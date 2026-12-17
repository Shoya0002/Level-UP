"""Phase 3b · Round E.3 — Quests: Special (list, create form, contract modal, overdue, abandon confirm; desktop + phone)."""
import json, os
from gen_p3b_app import *
import gen_p3b_quests as Q0
from gen_p3b_home import LUC
LUC["plus"] = '<path d="M5 12h14"/><path d="M12 5v14"/>'
LUC["lock"] = '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>'

SLOGIC = """const SQ = [
  { id: 's1', name: 'Launch the side project', rank: 'B', cat: 'Career', status: 'active', cd: '01H 40M', warn: true, xp: 300, pen: 150, chest: '200–400', dur: '14 days' },
  { id: 's2', name: 'Run a half marathon', rank: 'A', cat: 'Health', status: 'active', cd: '12D 04H', challenge: true, xp: 900, pen: 450, chest: '600–1,200', dur: '30 days' },
  { id: 's3', name: 'Save 2,000 Drachmae', rank: 'C', cat: 'Career', status: 'inactive', cd: '', xp: 150, pen: 75, chest: '100–250', dur: '30 days' }
];
const OVER = { id: 's4', name: 'Finish the course', rank: 'C', cat: 'Studies', status: 'overdue', cd: '02H 10M', xp: 150, pen: 75, chest: '100–250', dur: '14 days' };
const RWD = { E: [40, 20, '20–60'], D: [80, 40, '50–120'], C: [150, 75, '100–250'], B: [300, 150, '200–400'], A: [900, 450, '600–1,200'], S: [2000, 1000, '1,500–3,000'] };
const OK = { E: 1, D: 1, C: 1 };
const CATS = ['Career', 'Health', 'Studies'];
const DURS = ['1 day', '3 days', '7 days', '14 days', '30 days', '60 days', '90 days'];
const P = @@P@@;
const V = { default: { label: 'DEFAULT' }, overdue: { label: 'OVERDUE', over: true }, empty: { label: 'EMPTY', none: true } };
class Component extends DCLogic {
  renderVals() {
    %s
    const s = this.state || {};
    const g = (k) => (s[k] !== undefined ? s[k] : P[k]);
    const view = g('view'); const v = V[view];
    const acc = s.acc || {}; const gone = s.gone || {}; const added = s.added || [];
    const modal = g('modal'), target = g('target');
    let list = (v.none ? [] : SQ.concat(v.over ? [OVER] : [])).concat(added).filter((q) => !gone[q.id]);
    list = list.map((q) => (acc[q.id] ? Object.assign({}, q, { status: 'active', cd: q.dur === '14 days' ? '14D 00H' : '30D 00H' }) : q));
    const mk = (q) => ({
      id: q.id, name: q.name, rank: q.rank, cat: q.cat.toUpperCase(), isActive: q.status === 'active', isInactive: q.status === 'inactive', isOver: q.status === 'overdue',
      cd: q.cd, cdCls: q.status === 'overdue' ? 'is-over' : (q.warn ? 'is-warn' : ''), cdText: q.status === 'overdue' ? 'late' : 'left',
      xpLabel: '+' + q.xp + ' XP', penLabel: '−' + q.pen + ' XP', chest: q.chest, challenge: !!q.challenge, dur: q.dur,
      rowCls: q.status === 'inactive' ? 'in' : q.status === 'overdue' ? 'ov' : '',
      accept: () => this.setState({ modal: 'contract', target: q.id }), abandon: () => this.setState({ modal: 'abandon', target: q.id }),
      complete: () => { const x = Object.assign({}, (this.state && this.state.gone) || {}); x[q.id] = 1; this.setState({ gone: x, live: q.name + ' complete. Chest reveal follows.' }); }
    });
    const qs = list.map(mk);
    const groups = [
      { title: 'EXPIRED  ·  PENALTY APPLIED', cls: 'r', quests: qs.filter((q) => q.isOver) },
      { title: 'ACTIVE', cls: '', quests: qs.filter((q) => q.isActive) },
      { title: 'INACTIVE', cls: '', quests: qs.filter((q) => q.isInactive) }
    ].filter((x) => x.quests.length);
    const tq = SQ.concat([OVER]).concat(added).find((q) => q.id === target) || SQ[2];
    const sname = g('sname'), scat = g('scat'), srank = g('srank'), sdur = g('sdur');
    const nameShort = sname.length > 0 && sname.trim().length < 2;
    const valid = sname.trim().length >= 2 && !!scat && !!srank && !!sdur;
    const rw = RWD[srank] || null;
    const closeM = () => this.setState({ modal: '' });
    return {
      %s,
      groups, none: !qs.length, hasQuests: qs.length > 0,
      countLabel: qs.filter((q) => q.isActive).length + ' ACTIVE  ·  ' + qs.filter((q) => q.isInactive).length + ' INACTIVE',
      live: s.live || '',
      contractOpen: modal === 'contract', abandonOpen: modal === 'abandon', closeModal: closeM,
      mName: tq.name, mRank: tq.rank + (tq.challenge ? ' · CHALLENGE' : ''), mDur: tq.dur, mXp: '+' + tq.xp + ' XP', mPen: '−' + tq.pen + ' XP', mChest: tq.chest + ' DR',
      mAccept: () => { const a = Object.assign({}, (this.state && this.state.acc) || {}); a[tq.id] = 1; this.setState({ acc: a, modal: '', live: tq.name + ' accepted. The timer has started.' }); },
      mAbandon: () => { const x = Object.assign({}, (this.state && this.state.gone) || {}); x[tq.id] = 1; this.setState({ gone: x, modal: '', live: tq.name + ' abandoned. A penalty of ' + tq.pen + ' XP was applied.' }); },
      formOpen: !!g('form'), openForm: () => this.setState({ form: true, sname: '', scat: '', srank: '', sdur: '' }), closeForm: () => this.setState({ form: false }),
      sname, nameShort, nameInvalid: nameShort ? 'true' : 'false', nameCls: nameShort ? 'is-error' : '', onName: (e) => this.setState({ sname: e.target.value.slice(0, 40) }),
      cats: [{ v: '', label: 'Select a domain', sel: !scat }].concat(CATS.map((c) => ({ v: c, label: c, sel: scat === c }))), onCat: (e) => this.setState({ scat: e.target.value }),
      durs: [{ v: '', label: 'Select a duration', sel: !sdur }].concat(DURS.map((d) => ({ v: d, label: d, sel: sdur === d }))), onDur: (e) => this.setState({ sdur: e.target.value }),
      ranks: ['E', 'D', 'C', 'B', 'A', 'S'].map((r) => ({ label: r, pressed: srank === r ? 'true' : 'false', locked: !OK[r], pick: () => this.setState({ srank: r }) })),
      hasRank: !!rw, noRank: !rw, isChallenge: srank === 'C', fxp: rw ? '+' + rw[0] + ' XP' : '', fpen: rw ? '−' + rw[1] + ' XP' : '', fchest: rw ? rw[2] + ' DR' : '',
      canSave: !valid,
      save: () => { const id = 'n' + (added.length + 1); this.setState({ added: added.concat([{ id, name: sname.trim(), rank: srank, cat: scat, status: 'inactive', cd: '', xp: rw[0], pen: rw[1], chest: rw[2], dur: sdur, challenge: srank === 'C' }]), form: false, live: sname.trim() + ' saved as inactive. Accept it to start the timer.' }); },
      views: Object.keys(V).map((k) => ({ label: V[k].label, cls: k === view ? 'on' : '', pick: () => { clearTimeout(this._t); this.setState({ view: k, acc: {}, gone: {}, added: [], modal: '', form: false, live: '' }); } }))
    };
  }
}""" % (MUTE_JS, MUTE_VALS)

CSS = Q0.CSS + PHONE_TILE_CSS + (
 ".qr.sp{border-left-color:#B794F6;min-height:84px}.qr.sp.in{border-left-color:#2A4263}.qr.sp.ov{border-left-color:#FF6B6B;background:#FF6B6B24}.sp .lu-quest__rk{border-color:#B794F6;color:#B794F6}.sp.in .lu-quest__rk{border-color:#2A4263;color:#8FB4DB}.sp.ov .lu-quest__rk{border-color:#FF6B6B;color:#FF6B6B}"
 ".gt{margin:18px 0 10px;font:700 12px/1 'Space Grotesk',sans-serif;letter-spacing:.24em;color:#8FB4DB}.gt.r{color:#FF8E8E}.gt:first-child{margin-top:0}"
 ".bd{display:inline-flex;align-items:center;gap:6px}.ab{border-color:#FF6B6B!important;color:#FF8E8E!important}.ab:hover{background:#FF6B6B24!important}"
 ".qr.p{flex-direction:column;align-items:stretch;gap:10px;padding:12px 14px;min-height:0}.qr.p .l1{display:flex;align-items:center;gap:12px}.qr.p .acts{display:flex;gap:8px}.qr.p .acts .lu-btn{flex:1;padding:0 10px}"
 ".lu-chip.lk{position:relative}.lu-chip:disabled svg{margin-right:2px}")

COUNT = '<span class="lu-count {{q.cdCls}}">' + lic("clock", 14) + '<b>{{q.cd}}</b> {{q.cdText}}</span>'
META = lambda: ('<div class="meta" style="display:flex;align-items:center;gap:10px;flex-wrap:wrap"><span>{{q.cat}}</span>'
    '<sc-if value="{{q.isActive}}" hint-placeholder-val="{{ true }}"><span class="lu-badge lu-badge--special">Active</span></sc-if>'
    '<sc-if value="{{q.isInactive}}" hint-placeholder-val="{{ false }}"><span class="lu-badge lu-badge--neutral">Inactive</span></sc-if>'
    '<sc-if value="{{q.isOver}}" hint-placeholder-val="{{ false }}"><span class="lu-badge lu-badge--danger">' + svg("alert", 12) + ' Overdue</span></sc-if>'
    '<sc-if value="{{q.challenge}}" hint-placeholder-val="{{ false }}"><span class="lu-badge lu-badge--warning">Challenge</span></sc-if>'
    '<sc-if value="{{q.isInactive}}" hint-placeholder-val="{{ false }}"><span>{{q.dur}}</span></sc-if>'
    '<sc-if value="{{q.isActive}}" hint-placeholder-val="{{ true }}">' + COUNT + '</sc-if><sc-if value="{{q.isOver}}" hint-placeholder-val="{{ false }}">' + COUNT + '</sc-if></div>')
ACTS = ('<sc-if value="{{q.isActive}}" hint-placeholder-val="{{ true }}"><button class="lu-btn lu-btn--sm lu-btn--secondary" onClick="{{q.complete}}">Complete</button><button class="lu-btn lu-btn--sm lu-btn--secondary ab" onClick="{{q.abandon}}">Abandon</button></sc-if>'
        '<sc-if value="{{q.isInactive}}" hint-placeholder-val="{{ false }}"><button class="lu-btn lu-btn--sm" onClick="{{q.accept}}">Accept</button><button class="lu-btn lu-btn--sm lu-btn--secondary">Edit</button></sc-if>')
EMPTY = ('<sc-if value="{{none}}" hint-placeholder-val="{{ false }}"><div class="lu-empty" style="padding:72px 24px">' + lic("quests", 44, 1.25) + '<h3>No special quests</h3><p>Special quests are big, one-off goals with a deadline, a contract and a chest. Create one when you are ready for a challenge.</p><button class="lu-btn" onClick="{{openForm}}">New special quest</button></div></sc-if>')
LIVE = Q0.LIVE

def form(phone):
    return T('<sc-if value="{{formOpen}}" hint-placeholder-val="{{ true }}"><div class="lu-scrim"></div>'
      '<aside class="lu-sheet@@B@@" role="dialog" aria-modal="true" aria-labelledby="fh"><div class="lu-sheet__head"><span id="fh">New special quest</span><button class="lu-icobtn" aria-label="Close" onClick="{{closeForm}}">@@x@@</button></div>'
      '<div class="lu-sheet__body" style="display:flex;flex-direction:column;gap:18px">'
      '<div class="lu-field fw"><label class="lu-label" for="sn">Quest name</label><input id="sn" class="lu-input {{nameCls}}" value="{{sname}}" onInput="{{onName}}" aria-invalid="{{nameInvalid}}" placeholder="Enter a quest name" autocomplete="off"><sc-if value="{{nameShort}}" hint-placeholder-val="{{ false }}"><div class="lu-msg">@@a@@NAME IS TOO SHORT</div></sc-if></div>'
      '<div class="lu-field fw"><label class="lu-label" for="sc">Domain</label><div class="lu-selectwrap"><select id="sc" class="lu-select" onInput="{{onCat}}"><sc-for list="{{cats}}" as="c" hint-placeholder-count="4"><option value="{{c.v}}" selected="{{c.sel}}">{{c.label}}</option></sc-for></select>@@dn@@</div></div>'
      '<div class="lu-field fw"><span class="lu-label">Rank</span><div class="lu-chips" role="group" aria-label="Rank"><sc-for list="{{ranks}}" as="r" hint-placeholder-count="6"><button class="lu-chip" aria-pressed="{{r.pressed}}" disabled="{{r.locked}}" onClick="{{r.pick}}">{{r.label}}</button></sc-for></div>'
      '<div class="lu-help">E, D and C are open to you (Warrior). Higher ranks unlock as you rank up. C is one above your rank: a CHALLENGE. Rank can not be lowered after creation.</div>'
      '<sc-if value="{{isChallenge}}" hint-placeholder-val="{{ false }}"><span class="lu-badge lu-badge--warning" style="align-self:flex-start;margin-top:4px">Challenge · one above your rank</span></sc-if></div>'
      '<div class="lu-field fw"><label class="lu-label" for="sd">Duration</label><div class="lu-selectwrap"><select id="sd" class="lu-select" onInput="{{onDur}}"><sc-for list="{{durs}}" as="d" hint-placeholder-count="8"><option value="{{d.v}}" selected="{{d.sel}}">{{d.label}}</option></sc-for></select>@@dn@@</div></div>'
      '<div style="padding:14px 16px;border:1px solid #2F8CFF47;background:#0B234080"><div class="cap" style="margin-bottom:10px">SET BY THE SYSTEM</div>'
      '<sc-if value="{{hasRank}}" hint-placeholder-val="{{ true }}"><div style="display:flex;justify-content:space-between;gap:8px;font:700 13px/1.3 Orbitron,sans-serif;letter-spacing:.04em"><span>{{fxp}}</span><span style="color:#FF6B6B">{{fpen}} IF FAILED</span><span style="color:#B794F6">CHEST {{fchest}}</span></div></sc-if>'
      '<sc-if value="{{noRank}}" hint-placeholder-val="{{ false }}"><div class="lu-help">Choose a rank to see the reward, the penalty and the chest.</div></sc-if></div>'
      '<div class="cap" style="letter-spacing:.14em;line-height:18px">SAVED AS INACTIVE. THE TIMER STARTS ONLY WHEN YOU ACCEPT THE CONTRACT.</div></div>'
      '<div class="lu-sheet__foot"><button class="lu-btn lu-btn--sm" style="flex:1" disabled="{{canSave}}" onClick="{{save}}">Save quest</button><button class="lu-btn lu-btn--sm lu-btn--secondary" onClick="{{closeForm}}">Cancel</button></div></aside></sc-if>',
      B=" lu-sheet--bottom" if phone else "", x=lic("x", 22), a=svg("alert", 16),
      dn='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>')

def modals(phone):
    w = "calc(100% - 32px)" if phone else "520px"
    shell = lambda cond, wid, inner: ('<sc-if value="{{%s}}" hint-placeholder-val="{{ false }}"><div class="lu-scrim"></div><div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center">'
        '<div class="lu-window lu-window--hero lu-modal" role="%s" aria-modal="true" aria-labelledby="mt" style="width:%s;height:auto"><div class="lu-window__in" style="height:auto"><div class="lu-window__bar"><span>[ System ]</span></div><div class="lu-window__body">%s</div></div></div></div></sc-if>'
        % (cond, "dialog" if cond == "contractOpen" else "alertdialog", w, inner))
    contract = ('<h2 class="lu-modal__title" id="mt">Special quest contract</h2><dl class="lu-modal__rows"><dt>Quest</dt><dd>{{mName}}</dd><dt>Rank</dt><dd>{{mRank}}</dd><dt>Duration</dt><dd>{{mDur}}</dd><dt>Reward</dt><dd>{{mXp}}</dd><dt>Penalty</dt><dd style="color:#FF6B6B">{{mPen}}</dd><dt>Chest</dt><dd style="color:#B794F6">{{mChest}}</dd></dl>'
                '<p class="lu-modal__warn">' + svg("alert", 18) + 'Failure will damage progression.</p><div class="lu-modal__actions"><button class="lu-btn lu-btn--sm" style="flex:1" onClick="{{mAccept}}">Accept quest</button><button class="lu-btn lu-btn--sm lu-btn--secondary" style="flex:1" onClick="{{closeModal}}">Cancel</button></div>')
    abandon = ('<h2 class="lu-modal__title" id="mt">Abandon quest?</h2><dl class="lu-modal__rows"><dt>Quest</dt><dd>{{mName}}</dd><dt>Penalty</dt><dd style="color:#FF6B6B">{{mPen}}</dd></dl>'
               '<p class="lu-modal__warn">' + svg("alert", 18) + 'This counts as failure. It can not be undone.</p><div class="lu-modal__actions"><button class="lu-btn lu-btn--sm" style="flex:1" onClick="{{closeModal}}" autofocus>Keep quest</button><button class="lu-btn lu-btn--sm lu-btn--secondary ab" style="flex:1" onClick="{{mAbandon}}">Abandon quest</button></div>')
    return shell("contractOpen", w, contract) + shell("abandonOpen", w, abandon)

def listwin(phone):
    if phone:
        rows = ('<sc-for list="{{g.quests}}" as="q" hint-placeholder-count="2"><div class="qr sp p {{q.rowCls}}"><div class="l1"><span class="lu-quest__rk">{{q.rank}}</span><div style="flex:1;min-width:0"><div class="qn">{{q.name}}</div>' + META() + '</div></div>'
                '<div style="display:flex;justify-content:space-between;font:700 13px/1 Orbitron,sans-serif"><span>{{q.xpLabel}}</span><span style="color:#FF8E8E">{{q.penLabel}}</span><span style="color:#B794F6">{{q.chest}} DR</span></div><div class="acts">' + ACTS + '</div></div></sc-for>')
        body = '<div style="padding:12px"><sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{groups}}" as="g" hint-placeholder-count="3"><div><div class="gt {{g.cls}}">{{g.title}}</div>' + rows + '</div></sc-for></sc-if>' + EMPTY.replace('padding:72px 24px', 'padding:32px 8px') + '</div>'
        return window(16, 200, 358, 616, "SPECIAL QUESTS", body)
    rows = ('<sc-for list="{{g.quests}}" as="q" hint-placeholder-count="2"><div class="qr sp {{q.rowCls}}"><span class="lu-quest__rk">{{q.rank}}</span><div style="flex:1;min-width:0"><div class="qn">{{q.name}}</div>' + META() + '</div>'
            '<div style="width:190px"><div style="display:flex;gap:14px;font:700 15px/1 Orbitron,sans-serif"><span>{{q.xpLabel}}</span><span style="color:#FF8E8E">{{q.penLabel}}</span></div><div class="meta" style="color:#B794F6;margin-top:8px">CHEST {{q.chest}} DR</div></div>'
            '<div style="display:flex;gap:8px;width:250px;justify-content:flex-end">' + ACTS + '</div></div></sc-for>')
    body = ('<div style="padding:24px"><sc-if value="{{hasQuests}}" hint-placeholder-val="{{ true }}"><sc-for list="{{groups}}" as="g" hint-placeholder-count="3"><div><div class="gt {{g.cls}}">{{g.title}}</div>' + rows + '</div></sc-for>'
            '<div class="cap" style="margin-top:16px;letter-spacing:.14em">SPECIAL QUESTS CAN NOT BE EDITED AFTER ACCEPTANCE. ABANDONING COUNTS AS FAILURE.</div></sc-if>' + EMPTY + '</div>')
    return window(80, 160, 1280, 650, "SPECIAL QUESTS", body)

def page(phone, view, modal, target, frm, extra, cid, ttl, strip_on):
    P = json.dumps({"view": view, "modal": modal, "target": target, "form": frm, "sname": extra[0], "scat": extra[1], "srank": extra[2], "sdur": extra[3]})
    if phone:
        sub = ('<div style="position:absolute;left:16px;right:16px;top:116px;display:flex;align-items:center;justify-content:space-between"><div class="lu-sub" role="tablist"><button role="tab" aria-selected="false">Daily</button><button class="is-special" role="tab" aria-selected="true">Special</button></div>'
               '<button class="lu-icobtn" aria-label="New special quest" onClick="{{openForm}}" style="border-color:#4676AB;color:#B794F6">' + lic("plus", 22) + '</button></div><div class="cap" style="position:absolute;left:16px;top:172px">{{countLabel}}</div>')
        inner = sub + listwin(True) + LIVE + '<div style="position:absolute;left:0;top:0;width:390px;height:844px">' + form(True) + modals(True) + '</div>'
        body = page_shell(inner, cid, W=390, H=844, top=phone_bar("quests"), scrimcss="rgba(2,8,23,.6)", mute=(8, 0))
        return doc(ttl, 390, 844, CSS, body, T(SLOGIC, P=P))
    sub = ('<div style="position:absolute;left:80px;right:80px;top:92px;display:flex;align-items:center;justify-content:space-between"><div style="display:flex;align-items:center;gap:32px"><div class="lu-sub" role="tablist"><button role="tab" aria-selected="false">Daily</button><button class="is-special" role="tab" aria-selected="true">Special</button></div>'
           '<span class="cap">{{countLabel}}</span></div><button class="lu-btn lu-btn--sm lu-btn--secondary" onClick="{{openForm}}">New special quest</button></div>')
    inner = sub + '<div class="fu">' + listwin(False) + '</div>' + LIVE + '<div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:none"><div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:auto">' + form(False) + modals(False) + '</div></div>' + (strip("views", "PREVIEW STATE (CANVAS ONLY)", 3) if strip_on else "")
    return doc(ttl, 1440, 900, CSS, page_shell(inner, cid, top=topbar("quests")), T(SLOGIC, P=P))

E = ("", "", "", "")
def build():
    f, B = {}, []
    spec = [
     ("R-E4-Special-Desktop.dc.html", False, "default", "", "s3", False, E, "Special · list (try it)", True, True),
     ("R-E4-Special-Form.dc.html", False, "default", "", "s3", True, ("Run a half marathon", "Health", "C", "30 days"), "Special · create form", False, False),
     ("R-E4-Special-Contract.dc.html", False, "default", "contract", "s3", False, E, "Special · contract", False, False),
     ("R-E4-Special-Overdue.dc.html", False, "overdue", "", "s3", False, E, "Special · overdue", False, False),
     ("R-E4-Special-Abandon.dc.html", False, "default", "abandon", "s1", False, E, "Special · abandon confirm", False, False),
     ("R-E4-Special-Empty.dc.html", False, "empty", "", "s3", False, E, "Special · empty", False, False),
     ("R-E4-Special-Phone.dc.html", True, "default", "", "s3", False, E, "Special · phone (try it)", False, True),
     ("R-E4-Special-PhoneForm.dc.html", True, "default", "", "s3", True, ("Run a half marathon", "Health", "C", "30 days"), "Special · phone form", False, False),
     ("R-E4-Special-PhoneContract.dc.html", True, "default", "contract", "s3", False, E, "Special · phone contract", False, False),
     ("R-E4-Special-PhoneOverdue.dc.html", True, "overdue", "", "s3", False, E, "Special · phone overdue", False, False),
    ]
    for i, (fn, ph, view, modal, tgt, frm, ex, title, strip_on, inter) in enumerate(spec):
        f[fn] = page(ph, view, modal, tgt, frm, ex, "hx-e4%d" % i, title.replace("Special", "Quests: Special"), strip_on)
        B.append((fn, ph, title, inter))
    return f, B

if __name__ == "__main__":
    f, B = build()
    for n, t in f.items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
