"""Phase 3b · Round E.7 — Profile: one version, desktop + phone, live; delete-domain and delete-account dialogs; validation frame."""
import os, json, re
from gen_p3b_app import *
from gen_p3b_home import LUC, avatar
import gen_p3b_stats as S
from gen_p3b_stats import fwin, rank_if

LUC["trash"] = '<path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/><path d="M10 11v6"/><path d="M14 11v6"/>'
LUC["download"] = '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>'
LUC["file"] = '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8"/><path d="M16 17H8"/>'
LUC["bell"] = '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>'
LUC["lock"] = '<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>'
LUC["plus"] = LUC.get("plus", '<path d="M5 12h14"/><path d="M12 5v14"/>')
LUC["alert"] = '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>'

PLOGIC = """const BASE = [
  { n: 'Career', lvl: 18, w: 8 }, { n: 'Health', lvl: 12, w: 6 }, { n: 'Studies', lvl: 16, w: 7 },
  { n: 'Finance', lvl: 9, w: 4 }, { n: 'Creativity', lvl: 6, w: 2 }
];
const P = @@P@@;
const DAYENDS = ['9:00 PM', '10:00 PM', '11:00 PM', '12:00 AM', '1:00 AM', '2:00 AM', '3:00 AM', '4:00 AM'];
const GEN = ['Male', 'Female', 'Transgender'];
class Component extends DCLogic {
  renderVals() {
    @@MJ@@
    const s = this.state || {};
    const g = (k, d) => (s[k] !== undefined ? s[k] : (P[k] !== undefined ? P[k] : d));
    const set = (o) => this.setState(o);
    const view = g('view', 'default');
    const removed = g('removed', []); const added = g('added', []); const wt = g('wt', {});
    let list = BASE.filter((d) => removed.indexOf(d.n) < 0).concat(added);
    if (view === 'one' && s.removed === undefined) list = [BASE[0]];
    const wOf = (d) => (wt[d.n] !== undefined ? wt[d.n] : d.w);
    const overall = (arr) => { const tw = arr.reduce((a, d) => a + wOf(d), 0); return tw ? Math.round(arr.reduce((a, d) => a + wOf(d) * d.lvl, 0) / tw) : 1; };
    const baseOverall = Math.round(BASE.reduce((a, d) => a + d.w * d.lvl, 0) / BASE.reduce((a, d) => a + d.w, 0));
    const nowOverall = overall(list);
    const lastOne = list.length <= 1;
    const nick = g('nick', 'Nightwalker'); const rname = g('rname', view === 'error' ? 'Alex Morgan' : 'Alex Morgan'); const dob = g('dob', '14 / 08 / 1998');
    const gender = g('gender', 'Male'); const kg = g('kg', view === 'error' ? '5' : '72'); const cm = g('cm', '178');
    const nickBad = nick.trim().length === 0 || (view === 'error' && s.nick === undefined && false);
    const kgNum = Number(kg); const kgBad = !(kgNum >= 20 && kgNum <= 300); const cmNum = Number(cm); const cmBad = !(cmNum >= 80 && cmNum <= 250);
    const dirty = !!g('dirty', view === 'error'); const saved = !!g('saved', false);
    const canSave = dirty && !nickBad && !kgBad && !cmBad && rname.trim().length > 0;
    const perm = g('perm', view === 'blocked' ? 'blocked' : view === 'default-off' ? 'default' : (view === 'notset' ? 'default' : 'granted'));
    const remind = g('remind', true); const warnOn = g('warn', true);
    const dayEnd = g('dayEnd', '12:00 AM'); const locked = view === 'locked';
    const backup = g('backup', 'Never');
    const newDom = g('newDom', ''); const dupe = list.some((d) => d.n.toLowerCase() === newDom.trim().toLowerCase());
    const dlg = g('dlg', ''); const delIdx = g('delIdx', 3);
    const delD = list[Math.min(delIdx, list.length - 1)] || list[0];
    const afterDel = overall(list.filter((d) => d !== delD));
    const typed = g('typed', ''); const gone = !!g('gone', false);
    const doms = list.map((d, i) => { const w = wOf(d); return {
      name: d.n.toUpperCase(), lvl: d.lvl, w: w, wLabel: String(w),
      pips: Array.from({ length: 10 }, (_, k) => ({ cls: k < w ? 'on' : '', on: k < w ? 'true' : 'false', label: 'Weight ' + (k + 1), set: () => { const o = Object.assign({}, wt); o[d.n] = k + 1; set({ wt: o }); } })),
      delLabel: 'Delete ' + d.n, delDisabled: lastOne, del: () => set({ dlg: 'domain', delIdx: i, typed: '' }), ariaName: d.n + ' weight ' + w + ' of 10' }; });
    const row = (label, on, fn) => ({ label, pressed: on ? 'true' : 'false', on, off: !on, flip: fn });
    return {
      @@MV@@,
      nick, nickCls: nickBad ? 'is-error' : '', nickCount: nick.length + ' / 15', nickBad, onNick: (e) => set({ nick: e.target.value.slice(0, 15), dirty: true, saved: false }),
      rname, onName: (e) => set({ rname: e.target.value, dirty: true, saved: false }), dob, onDob: (e) => set({ dob: e.target.value, dirty: true, saved: false }),
      genders: GEN.map((x) => ({ label: x.toUpperCase(), checked: gender === x ? 'true' : 'false', pick: () => set({ gender: x, dirty: true, saved: false }) })),
      kg, cm, kgBad, cmBad, kgCls: kgBad ? 'is-error' : '', cmCls: cmBad ? 'is-error' : '', onKg: (e) => set({ kg: e.target.value, dirty: true, saved: false }), onCm: (e) => set({ cm: e.target.value, dirty: true, saved: false }),
      saveDisabled: !canSave, save: () => set({ dirty: false, saved: true }), saved, notSaved: !saved,
      rD: true, rA: false, rB: false, rC: false, rE: false, rS: false,
      overall: nowOverall, overallLabel: nowOverall !== baseOverall ? baseOverall + ' → ' + nowOverall : String(nowOverall),
      changed: nowOverall !== baseOverall, doms, domCount: list.length, lastOne,
      newDom, onNewDom: (e) => set({ newDom: e.target.value.slice(0, 20) }), addDisabled: newDom.trim().length === 0 || dupe, dupe,
      addDom: () => { if (newDom.trim() && !dupe) set({ added: added.concat([{ n: newDom.trim(), lvl: 1, w: 5 }]), newDom: '' }); },
      perm: perm, permDefault: perm === 'default', permGranted: perm === 'granted', permBlocked: perm === 'blocked', enablePerm: () => set({ perm: 'granted' }),
      toggles: [
        { id: 'tr', title: 'QUEST REMINDERS', desc: 'A reminder when daily quests are still pending before the day ends.', pressed: remind ? 'true' : 'false', flip: () => set({ remind: !remind }), on: remind, disabled: perm !== 'granted' },
        { id: 'tw', title: 'WARNINGS', desc: 'Alerts when XP is at risk or you are close to a level down.', pressed: warnOn ? 'true' : 'false', flip: () => set({ warn: !warnOn }), on: warnOn, disabled: perm !== 'granted' }
      ].map((t) => Object.assign(t, { cls: t.on ? 'on' : '', state: t.on ? 'ON' : 'OFF' })),
      dayLocked: locked, dayFree: !locked, dayEnds: DAYENDS.map((x) => ({ v: x, label: x === '12:00 AM' ? x + ' (default)' : x, sel: dayEnd === x })), onDayEnd: (e) => set({ dayEnd: e.target.value }), dayEnd,
      backup, doBackup: () => set({ backup: 'Today, just now' }), didBackup: backup !== 'Never',
      dlgDomain: dlg === 'domain', dlgAccount: dlg === 'account', closeDlg: () => set({ dlg: '', typed: '' }),
      openAccount: () => set({ dlg: 'account', typed: '' }),
      delName: delD.n.toUpperCase(), delLvl: delD.lvl, delW: wOf(delD), delFrom: nowOverall, delTo: afterDel,
      confirmDel: () => set({ removed: removed.concat([delD.n]), added: added.filter((d) => d.n !== delD.n), dlg: '' }),
      typed, onTyped: (e) => set({ typed: e.target.value }), canDeleteAcc: typed.trim().toUpperCase() !== 'DELETE', goneNote: gone, confirmAcc: () => set({ gone: true }), notGone: !gone,
      acctRank: 'WARRIOR', acctLevel: 14,
      views: [
        { label: 'DEFAULT', cls: view === 'default' ? 'on' : '', pick: () => set({ view: 'default', perm: 'granted', removed: [], added: [], wt: {}, dlg: '' }) },
        { label: 'NOT ENABLED', cls: view === 'notset' ? 'on' : '', pick: () => set({ view: 'notset', perm: 'default', dlg: '' }) },
        { label: 'BLOCKED', cls: view === 'blocked' ? 'on' : '', pick: () => set({ view: 'blocked', perm: 'blocked', dlg: '' }) },
        { label: 'ONE DOMAIN', cls: view === 'one' ? 'on' : '', pick: () => set({ view: 'one', removed: BASE.slice(1).map((d) => d.n), added: [], dlg: '' }) },
        { label: 'LAST HOUR', cls: view === 'locked' ? 'on' : '', pick: () => set({ view: 'locked', perm: 'granted', dlg: '' }) }
      ]
    };
  }
}""".replace("@@MJ@@", MUTE_JS).replace("@@MV@@", MUTE_VALS)

CSS = S.CSS + (
 ".sw{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:72px;border-bottom:1px solid #1B3556}.sw:last-child{border-bottom:0}"
 ".sw .tt{font:600 14px/20px 'Space Grotesk',sans-serif;letter-spacing:.14em}.sw .ds{font:400 13px/18px 'Space Grotesk',sans-serif;color:#8FB4DB;margin-top:2px;max-width:420px}"
 ".swb{display:flex;align-items:center;gap:12px;min-width:44px;height:44px;padding:0;background:transparent;border:0;color:#EAF4FF;cursor:pointer;font:600 12px/16px 'Space Grotesk',sans-serif;letter-spacing:.14em}"
 ".swb .tr{position:relative;width:52px;height:28px;border:1px solid #4676AB;background:#061426;transition:background 150ms,border-color 150ms}.swb .tr i{position:absolute;left:3px;top:3px;width:20px;height:20px;background:#8FB4DB;transition:left 150ms,background 150ms}"
 ".swb.on .tr{background:rgba(0,217,255,.16);border-color:#00D9FF}.swb.on .tr i{left:27px;background:#00D9FF}.swb:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}.swb:disabled{opacity:.45;cursor:not-allowed}"
 ".pip{width:28px;height:36px;padding:0;background:#061426;border:1px solid #4676AB;cursor:pointer;transition:background 250ms}.pip.on{background:#00D9FF;border-color:#00D9FF}.pip:hover{border-color:#00D9FF}.pip:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
 ".dr{display:flex;align-items:center;gap:20px;min-height:68px;padding:8px 0;border-bottom:1px solid #1B3556}.dr .nm{width:140px;font:700 14px/1 Orbitron,sans-serif;letter-spacing:.14em}.dr .wv{width:28px;text-align:right;font:700 16px/1 Orbitron,sans-serif}"
 ".trash{display:flex;align-items:center;justify-content:center;width:44px;height:44px;background:transparent;border:1px solid #2A4263;color:#FF6B6B;cursor:pointer}.trash:hover:not(:disabled){border-color:#FF6B6B;background:rgba(255,107,107,.12)}.trash:disabled{color:#4676AB;cursor:not-allowed}.trash:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
 ".bd{height:50px;padding:0 24px;font:700 14px/1 'Space Grotesk',sans-serif;letter-spacing:.14em;text-transform:uppercase;background:#FF6B6B;color:#020817;border:1px solid #FF6B6B;cursor:pointer}.bd:hover:not(:disabled){background:#FF8A8A}.bd:disabled{background:#2A4263;border-color:#2A4263;color:#8FB4DB;cursor:not-allowed}.bd:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
 ".bdo{height:50px;padding:0 24px;font:700 14px/1 'Space Grotesk',sans-serif;letter-spacing:.14em;text-transform:uppercase;background:transparent;color:#FF6B6B;border:1px solid #FF6B6B;cursor:pointer}.bdo:hover{background:rgba(255,107,107,.12)}.bdo:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
 ".wipe{margin:0 0 16px;padding:0;list-style:none;font:500 14px/20px 'Space Grotesk',sans-serif;letter-spacing:.08em;color:#C5DAF0}.wipe li{display:flex;gap:10px;padding:6px 0;border-top:1px solid #1B3556}.wipe li svg{flex:none;color:#FF6B6B;margin-top:2px}"
 ".gd{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 20px}.gd .full{grid-column:1/-1}"
 ".lu-select option{background:#061426;color:#EAF4FF}")

PHONE_CSS = (".gd{grid-template-columns:1fr}.gd .half{grid-column:auto}.dr{flex-wrap:wrap;gap:10px 12px}.dr .nm{flex:1;width:auto}.dr .pips{order:9;flex:1 1 100%;display:flex;gap:4px}.pip{flex:1;width:auto;height:32px}.sw{align-items:flex-start;flex-direction:column;gap:6px;padding:12px 0}"
             ".scr{top:104px;padding:12px 16px 72px}.lu-modal{width:358px}")

def field(label, fid, inner, help_=""):
    return '<div class="lu-field fw"><label class="lu-label" for="%s">%s</label>%s%s</div>' % (fid, label, inner, help_)

def player_win():
    body = ('<div style="padding:20px 24px 24px;display:flex;flex-direction:column;gap:18px"><div style="display:flex;align-items:center;gap:20px">' + avatar(104) +
            '<div style="display:flex;flex-direction:column;gap:10px"><button class="lu-btn lu-btn--sm lu-btn--secondary">Change avatar</button><span class="cap" style="letter-spacing:.12em">PNG OR JPG, CROPPED TO FIT</span></div></div>'
            + field("Nickname", "pn", '<input id="pn" class="lu-input {{nickCls}}" maxlength="15" value="{{nick}}" onInput="{{onNick}}" aria-invalid="{{nickBad}}" autocomplete="off"><div style="display:flex;justify-content:space-between"><sc-if value="{{nickBad}}" hint-placeholder-val="{{ false }}"><div class="lu-msg">' + svg("alert", 16) + 'ENTER A NICKNAME</div></sc-if><span class="cap" style="margin-left:auto">{{nickCount}}</span></div>')
            + '<div style="display:flex;align-items:center;gap:16px;padding:14px 16px;border:1px solid #2A4263;background:#06142680">' + rank_if("", 56) +
            '<div><div class="cap">RANK</div><div style="font:700 16px/1.3 Orbitron,sans-serif;letter-spacing:.12em;margin-top:4px">{{acctRank}} · LEVEL {{acctLevel}}</div><div class="cap" style="letter-spacing:.1em;margin-top:6px">COMES FROM YOUR LEVEL. NOT EDITABLE.</div></div></div></div>')
    return fwin("PLAYER", body)

def details_win():
    gender = '<div class="lu-field fw full"><span class="lu-label" id="gl">Gender</span><div class="lu-seg" role="radiogroup" aria-labelledby="gl" style="display:flex;width:100%"><sc-for list="{{genders}}" as="g" hint-placeholder-count="3"><button role="radio" aria-checked="{{g.checked}}" onClick="{{g.pick}}" style="flex:1;padding:0 4px">{{g.label}}</button></sc-for></div></div>'
    kg = field("Body weight", "pw", '<div class="lu-affix {{kgCls}}"><input id="pw" class="lu-input {{kgCls}}" inputmode="decimal" value="{{kg}}" onInput="{{onKg}}" aria-invalid="{{kgBad}}"><span class="lu-unit" aria-hidden="true">KG</span></div><sc-if value="{{kgBad}}" hint-placeholder-val="{{ false }}"><div class="lu-msg">' + svg("alert", 16) + 'ENTER 20 TO 300 KG</div></sc-if>')
    cm = field("Height", "ph", '<div class="lu-affix {{cmCls}}"><input id="ph" class="lu-input {{cmCls}}" inputmode="numeric" value="{{cm}}" onInput="{{onCm}}" aria-invalid="{{cmBad}}"><span class="lu-unit" aria-hidden="true">CM</span></div><sc-if value="{{cmBad}}" hint-placeholder-val="{{ false }}"><div class="lu-msg">' + svg("alert", 16) + 'ENTER 80 TO 250 CM</div></sc-if>')
    body = ('<div style="padding:20px 24px 24px"><div class="gd">'
            + field("Real name", "pr", '<input id="pr" class="lu-input" value="{{rname}}" onInput="{{onName}}" autocomplete="off">').replace('lu-field fw', 'lu-field fw half')
            + field("Date of birth", "pd", '<input id="pd" class="lu-input" value="{{dob}}" onInput="{{onDob}}" autocomplete="off">').replace('lu-field fw', 'lu-field fw half')
            + gender + kg.replace('lu-field fw', 'lu-field fw half') + cm.replace('lu-field fw', 'lu-field fw half') + '</div>'
            '<div style="display:flex;align-items:center;gap:16px;margin-top:22px"><button class="lu-btn lu-btn--sm" disabled="{{saveDisabled}}" onClick="{{save}}">Save changes</button>'
            '<sc-if value="{{saved}}" hint-placeholder-val="{{ false }}"><span role="status" style="display:flex;align-items:center;gap:8px;color:#34D399;font:600 13px/1 \'Space Grotesk\',sans-serif;letter-spacing:.14em">' + lic("check", 16, 2.25) + 'SAVED</span></sc-if></div></div>')
    return fwin("PERSONAL DETAILS", body)

def domains_win():
    rows = ('<sc-for list="{{doms}}" as="d" hint-placeholder-count="5"><div class="dr"><span class="nm">{{d.name}}</span><span class="cap" style="width:84px">LEVEL {{d.lvl}}</span>'
            '<div class="pips lu-pips" style="gap:6px;flex:1" role="radiogroup" aria-label="{{d.ariaName}}"><sc-for list="{{d.pips}}" as="p" hint-placeholder-count="10"><button class="pip {{p.cls}}" role="radio" aria-label="{{p.label}}" aria-checked="{{p.on}}" onClick="{{p.set}}"></button></sc-for></div>'
            '<span class="wv">{{d.wLabel}}</span><button class="trash" aria-label="{{d.delLabel}}" disabled="{{d.delDisabled}}" onClick="{{d.del}}">' + lic("trash", 20) + '</button></div></sc-for>')
    top = ('<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px 24px;padding-bottom:14px;border-bottom:1px solid #1B3556"><div class="cap" style="letter-spacing:.14em">WEIGHT 1 TO 10. HIGHER WEIGHT MOVES YOUR OVERALL LEVEL MORE.</div>'
           '<div style="display:flex;align-items:baseline;gap:12px"><span class="cap">OVERALL LEVEL</span><b role="status" style="font:900 28px/1 Orbitron,sans-serif;text-shadow:0 0 22px rgba(0,217,255,.4)">{{overallLabel}}</b></div></div>')
    add = ('<div style="display:flex;align-items:flex-end;gap:12px;flex-wrap:wrap;margin-top:18px"><div class="lu-field" style="flex:1;min-width:200px"><label class="lu-label" for="nd">New domain</label><input id="nd" class="lu-input" maxlength="20" value="{{newDom}}" onInput="{{onNewDom}}" placeholder="For example: Social" autocomplete="off"></div>'
           '<button class="lu-btn lu-btn--sm lu-btn--secondary" disabled="{{addDisabled}}" onClick="{{addDom}}">' + lic("plus", 18, 2) + ' Add domain</button></div>'
           '<sc-if value="{{dupe}}" hint-placeholder-val="{{ false }}"><div class="lu-msg" style="margin-top:8px">' + svg("alert", 16) + 'THAT DOMAIN ALREADY EXISTS</div></sc-if>'
           '<sc-if value="{{lastOne}}" hint-placeholder-val="{{ false }}"><p class="cap" style="margin:14px 0 0;letter-spacing:.14em">AT LEAST ONE DOMAIN IS REQUIRED, SO THE LAST ONE CAN NOT BE DELETED.</p></sc-if>')
    return fwin("DOMAINS", '<div style="padding:18px 24px 22px">' + top + rows + add + '</div>')

def prefs_win():
    tg = ('<sc-for list="{{toggles}}" as="t" hint-placeholder-count="2"><div class="sw"><div><div class="tt">{{t.title}}</div><div class="ds">{{t.desc}}</div></div>'
          '<button class="swb {{t.cls}}" role="switch" aria-checked="{{t.pressed}}" aria-label="{{t.title}}" disabled="{{t.disabled}}" onClick="{{t.flip}}"><span class="tr"><i></i></span><span style="width:24px">{{t.state}}</span></button></div></sc-for>')
    perm = ('<div style="display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding:14px 0;border-bottom:1px solid #1B3556"><div><div class="tt" style="font:600 14px/20px \'Space Grotesk\',sans-serif;letter-spacing:.14em">BROWSER NOTIFICATIONS</div>'
            '<sc-if value="{{permBlocked}}" hint-placeholder-val="{{ false }}"><div style="font:400 13px/18px \'Space Grotesk\',sans-serif;color:#FBBF24;margin-top:4px;max-width:420px">Blocked in your browser. Allow notifications for this site in the browser settings, then reload.</div></sc-if>'
            '<sc-if value="{{permDefault}}" hint-placeholder-val="{{ false }}"><div style="font:400 13px/18px \'Space Grotesk\',sans-serif;color:#8FB4DB;margin-top:4px;max-width:420px">Your browser asks for permission first. Nothing is sent until you allow it.</div></sc-if></div>'
            '<sc-if value="{{permGranted}}" hint-placeholder-val="{{ true }}"><span class="lu-badge lu-badge--success">Allowed</span></sc-if><sc-if value="{{permBlocked}}" hint-placeholder-val="{{ false }}"><span class="lu-badge lu-badge--warning">Blocked</span></sc-if>'
            '<sc-if value="{{permDefault}}" hint-placeholder-val="{{ false }}"><button class="lu-btn lu-btn--sm" onClick="{{enablePerm}}">Enable notifications</button></sc-if></div>')
    dn = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
    day = ('<div class="lu-field fw" style="margin-top:18px"><label class="lu-label" for="de">Day ends at</label><div class="lu-selectwrap"><select id="de" class="lu-select" disabled="{{dayLocked}}" onInput="{{onDayEnd}}"><sc-for list="{{dayEnds}}" as="o" hint-placeholder-count="8"><option value="{{o.v}}" selected="{{o.sel}}">{{o.label}}</option></sc-for></select>' + dn + '</div>'
           '<sc-if value="{{dayFree}}" hint-placeholder-val="{{ true }}"><div class="lu-help">Your day resets at this time. A change starts from the next day. It is locked during the last hour before the day ends.</div></sc-if>'
           '<sc-if value="{{dayLocked}}" hint-placeholder-val="{{ false }}"><p role="status" style="margin:10px 0 0;display:flex;align-items:flex-start;gap:8px;color:#FBBF24;font:500 13px/18px \'Space Grotesk\',sans-serif;letter-spacing:.08em">' + lic("lock", 16, 2) + '<span>LOCKED. YOUR DAY ENDS IN 42 MIN. YOU CAN CHANGE THIS AFTER THE DAY RESETS.</span></p></sc-if></div>')
    return fwin("NOTIFICATIONS AND DAY", '<div style="padding:8px 24px 22px">' + perm + tg + day + '</div>')

def data_win():
    body = ('<div style="padding:8px 24px 22px"><div class="sw"><div><div class="tt">BACK UP DATA</div><div class="ds">Saves a copy of your profile, domains, quests and history.</div><div class="cap" style="margin-top:8px;letter-spacing:.12em">LAST BACKUP: <b style="color:#EAF4FF;font-weight:600">{{backup}}</b></div></div>'
            '<button class="lu-btn lu-btn--sm lu-btn--secondary" onClick="{{doBackup}}">' + lic("download", 18, 2) + ' Back up now</button></div>'
            '<sc-if value="{{didBackup}}" hint-placeholder-val="{{ false }}"><p role="status" style="margin:8px 0 0;display:flex;align-items:center;gap:8px;color:#34D399;font:600 13px/1 \'Space Grotesk\',sans-serif;letter-spacing:.14em">' + lic("check", 16, 2.25) + 'BACKUP SAVED</p></sc-if>'
            '<div class="sw"><div><div class="tt" style="color:#8FB4DB">EXPORT DATA</div><div class="ds">Download your data as a file.</div></div><span style="display:flex;align-items:center;gap:12px"><span class="lu-badge lu-badge--neutral">Coming soon</span><button class="lu-btn lu-btn--sm lu-btn--secondary" disabled>Export</button></span></div></div>')
    return fwin("YOUR DATA", body)

def danger_win():
    body = ('<div style="padding:20px 24px 24px"><p style="margin:0 0 16px;font:400 15px/22px \'Space Grotesk\',sans-serif;color:#C5DAF0">Deleting your account wipes everything: your profile, domains, quests, stats, history, potions and Drachmae. This can not be undone.</p>'
            '<button class="bdo" onClick="{{openAccount}}">Delete account</button></div>')
    return fwin("DANGER ZONE", body).replace('<span>[ DANGER ZONE ]</span>', '<span style="color:#FF6B6B">[ DANGER ZONE ]</span>')

def about_win():
    body = ('<div style="padding:20px 24px 24px;display:flex;flex-direction:column;gap:14px"><div class="cap" style="letter-spacing:.14em;color:#EAF4FF">LEVELUP — V0.1 (LOCAL BUILD)</div>'
            '<a href="#" style="display:inline-flex;align-items:center;gap:10px;min-height:44px;color:#00D9FF;font:600 14px/1 \'Space Grotesk\',sans-serif;letter-spacing:.14em;text-transform:uppercase;text-decoration:none">' + lic("file", 18, 2) + 'Terms and conditions</a></div>')
    return fwin("ABOUT", body)

def li(t): return '<li>' + lic("x", 16, 2.25) + '<span>' + t + '</span></li>'

DLG_DOMAIN = ('<sc-if value="{{dlgDomain}}" hint-placeholder-val="{{ false }}"><div class="lu-scrim" onClick="{{closeDlg}}"></div><div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><div class="lu-window lu-modal" role="dialog" aria-modal="true" aria-labelledby="dd" style="height:auto"><div class="lu-window__in" style="height:auto"><div class="lu-window__bar"><span>[ Warning ]</span></div><div class="lu-window__body">'
    '<h2 class="lu-modal__title" id="dd">Delete domain</h2><dl class="lu-modal__rows"><dt>Domain</dt><dd>{{delName}}</dd><dt>Level</dt><dd>{{delLvl}}</dd><dt>Weight</dt><dd>{{delW}}</dd><dt>Overall level</dt><dd>{{delFrom}} → {{delTo}}</dd></dl>'
    '<p style="margin:0 0 8px;font:600 13px/18px \'Space Grotesk\',sans-serif;letter-spacing:.14em;color:#8FB4DB">THIS WIPES</p><ul class="wipe">' + li("Its XP and level") + li("Its daily and special quests") + li("Its stats and history") + li("Its special quest log entries") + '</ul>'
    '<p class="lu-modal__warn">' + svg("alert", 18) + '<span>This can not be undone.</span></p>'
    '<div class="lu-modal__actions"><button class="bd" style="flex:1" onClick="{{confirmDel}}">Delete domain</button><button class="lu-btn lu-btn--sm lu-btn--secondary" style="flex:1;height:50px" onClick="{{closeDlg}}">Cancel</button></div></div></div></div></div></sc-if>')

DLG_ACCOUNT = ('<sc-if value="{{dlgAccount}}" hint-placeholder-val="{{ false }}"><div class="lu-scrim" onClick="{{closeDlg}}"></div><div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><div class="lu-window lu-modal" role="dialog" aria-modal="true" aria-labelledby="da" style="height:auto"><div class="lu-window__in" style="height:auto"><div class="lu-window__bar"><span>[ Warning ]</span></div><div class="lu-window__body">'
    '<h2 class="lu-modal__title" id="da">Delete account</h2><dl class="lu-modal__rows"><dt>Player</dt><dd>{{nick}}</dd><dt>Rank</dt><dd>{{acctRank}}</dd><dt>Level</dt><dd>{{acctLevel}}</dd></dl>'
    '<p style="margin:0 0 8px;font:600 13px/18px \'Space Grotesk\',sans-serif;letter-spacing:.14em;color:#8FB4DB">THIS WIPES EVERYTHING</p><ul class="wipe">' + li("Your profile, avatar and personal details") + li("All domains, XP and levels") + li("All quests and your special quest log") + li("Stats, rank history and potions") + li("Your Drachmae balance") + '</ul>'
    '<sc-if value="{{notGone}}" hint-placeholder-val="{{ true }}"><div class="lu-field fw" style="margin-bottom:16px"><label class="lu-label" for="ty">Type DELETE to confirm</label><input id="ty" class="lu-input" value="{{typed}}" onInput="{{onTyped}}" autocomplete="off" placeholder="DELETE"></div>'
    '<p class="lu-modal__warn">' + svg("alert", 18) + '<span>This can not be undone.</span></p>'
    '<div class="lu-modal__actions"><button class="bd" style="flex:1" disabled="{{canDeleteAcc}}" onClick="{{confirmAcc}}">Delete account</button><button class="lu-btn lu-btn--sm lu-btn--secondary" style="flex:1;height:50px" onClick="{{closeDlg}}">Cancel</button></div></sc-if>'
    '<sc-if value="{{goneNote}}" hint-placeholder-val="{{ false }}"><p role="status" style="margin:0;color:#34D399;font:700 14px/20px Orbitron,sans-serif;letter-spacing:.12em">ACCOUNT DELETED. RETURNING TO WELCOME.</p></sc-if></div></div></div></div></sc-if>')

def page(phone, cid, ttl, view="default", dlg="", del_idx=3, typed="", strip_on=False, extra_state=None):
    st = {"view": view, "dlg": dlg, "delIdx": del_idx, "typed": typed}
    if extra_state: st.update(extra_state)
    P = json.dumps(st)
    logic = PLOGIC.replace("@@P@@", P)
    if phone:
        blocks = player_win() + details_win() + domains_win() + prefs_win() + data_win() + danger_win() + about_win()
        blocks = re.sub(r"padding:(\d+)px 24px", r"padding:\1px 14px", blocks)
        blocks = blocks.replace('<div class="lu-window__bar">', '<div class="lu-window__bar" style="padding:0 14px">')
        inner = '<div class="scr"><div style="display:flex;flex-direction:column;gap:16px">' + blocks + '</div></div>'
        inner += '<div style="position:absolute;left:0;top:0;width:390px;height:844px;pointer-events:none"><div style="position:absolute;left:0;top:0;width:390px;height:844px;pointer-events:auto">' + DLG_DOMAIN + DLG_ACCOUNT + '</div></div>'
        if strip_on: inner += strip("views", "STATE (CANVAS ONLY)", 5).replace("display:flex;justify-content:center", "display:flex;flex-wrap:wrap;justify-content:center")
        shell = page_shell(inner, cid, W=390, H=844, top=phone_bar("profile"), scrimcss="rgba(2,8,23,.6)", mute=(8, 0))
        return doc(ttl, 390, 844, CSS + PHONE_CSS, shell, logic)
    inner = ('<div class="scr"><div style="display:flex;flex-direction:column;gap:20px;max-width:1280px">'
             '<div style="display:flex;gap:20px;align-items:flex-start"><div style="width:440px;flex:none">' + player_win() + '</div><div style="flex:1;min-width:0">' + details_win() + '</div></div>'
             + domains_win() +
             '<div style="display:flex;gap:20px;align-items:flex-start"><div style="flex:1;min-width:0">' + prefs_win() + '</div><div style="flex:1;min-width:0">' + data_win() + '</div></div>'
             '<div style="display:flex;gap:20px;align-items:flex-start"><div style="flex:1;min-width:0">' + danger_win() + '</div><div style="width:440px;flex:none">' + about_win() + '</div></div></div></div>')
    inner += '<div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:none"><div style="position:absolute;left:0;top:0;width:1440px;height:900px;pointer-events:auto">' + DLG_DOMAIN + DLG_ACCOUNT + '</div></div>'
    if strip_on: inner += strip("views", "PREVIEW STATE (CANVAS ONLY)", 5)
    return doc(ttl, 1440, 900, CSS, page_shell(inner, cid, top=topbar("profile")), logic)

SPEC = [
 ("R-E8-Profile-Desktop.dc.html", lambda c: page(False, c, "Profile · Desktop", strip_on=True), "Profile · Desktop (try it: states at the bottom, change a weight, delete a domain)", True, 0, 0),
 ("R-E8-Profile-DelDomain.dc.html", lambda c: page(False, c, "Profile · Delete domain", dlg="domain", del_idx=3), "Delete domain · dialog", False, 1, 0),
 ("R-E8-Profile-DelAccount.dc.html", lambda c: page(False, c, "Profile · Delete account", dlg="account"), "Delete account · dialog (type DELETE)", False, 2, 0),
 ("R-E8-Profile-Errors.dc.html", lambda c: page(False, c, "Profile · Errors", view="error", extra_state={"nick": "", "dirty": True}), "Profile · Validation errors", False, 3, 0),
 ("R-E8-Profile-Phone.dc.html", lambda c: page(True, c, "Profile · Phone", strip_on=True), "Profile · Phone (try it)", True, 0, 1),
 ("R-E8-Profile-PhoneDelDomain.dc.html", lambda c: page(True, c, "Profile · Phone delete domain", dlg="domain", del_idx=3), "Profile · Phone · delete domain", False, 1, 1),
 ("R-E8-Profile-PhoneDelAccount.dc.html", lambda c: page(True, c, "Profile · Phone delete account", dlg="account"), "Profile · Phone · delete account", False, 2, 1),
]

def build():
    f = {}
    for i, (fn, fun, *_r) in enumerate(SPEC):
        f[fn] = fun("hx-e9%02d" % i)
    return f

if __name__ == "__main__":
    for n, t in build().items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t); print(n, len(t))
