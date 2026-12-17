import json, os, re
from gen_r5 import *   # helpers: doc, hex_import, scrim, step_meter, MUTE_*, BASE_CSS, M, svg, FOOTER, details, boot, domain, OUT, SP

ICON.update({
 "upload": '<path d="M12 3v12"/><path d="m17 8-5-5-5 5"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>',
 "user": '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
 "check": '<path d="M20 6 9 17l-5-5"/>',
})
PHOTO = '<svg viewBox="0 0 100 100" width="100%" height="100%" aria-hidden="true" style="display:block"><rect width="100" height="100" fill="#0B2340"/><circle cx="50" cy="40" r="17" fill="#4676AB"/><path d="M14 100c0-22 16-36 36-36s36 14 36 36z" fill="#4676AB"/></svg>'

# =================================================================== 5.3 picked: energy pips, desktop + phone + states
DPRESETS = {
 "live": {"domains": [{"id": 1, "name": "Career", "w": 7}, {"id": 2, "name": "Health", "w": 5}, {"id": 3, "name": "Studies", "w": 6}], "adding": False, "newName": "", "newW": 5},
 "default": None, "adding": {"adding": True, "newName": "Finance", "newW": 6},
 "custom": {"extra": {"id": 4, "name": "Finance", "w": 6}},
 "empty": {"domains": []},
}
def dpreset(k):
    base = json.loads(json.dumps(DPRESETS["live"]))
    if k in ("live", "default"): return base
    if k == "adding": base.update(DPRESETS["adding"]); return base
    if k == "custom": base["domains"].append(DPRESETS["custom"]["extra"]); return base
    if k == "empty": base["domains"] = []; return base

def domain2(phone, preset, cid, title):
    W, H = (390, 844) if phone else (1440, 900)
    P = json.dumps(dpreset(preset))
    pw = 24 if not phone else 0
    style = BASE_CSS + (
     ".row{background:#061426;border:1px solid #2F8CFF47}"
     ".rowd{display:flex;align-items:center;gap:16px;min-height:72px;padding:12px 12px 12px 20px}"
     ".rowp{display:flex;flex-direction:column;gap:8px;padding:12px 12px 12px 16px}"
     ".l1{display:flex;align-items:center;gap:12px}"
     ".dn{flex:1;min-width:0;font:700 18px/28px Orbitron,'Space Grotesk',sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#EAF4FF;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}"
     ".xb,.sb{display:flex;align-items:center;justify-content:center;width:44px;height:44px;padding:0;flex:none;cursor:pointer}"
     ".xb{background:transparent;border:1px solid transparent;color:#8FB4DB}.xb:hover{color:#FF6B6B;border-color:#FF6B6B}"
     ".sb{background:#061426;border:1px solid #4676AB;color:#EAF4FF}.sb:hover{border-color:#00D9FF;color:#00D9FF}"
     ".xb:focus-visible,.sb:focus-visible,.pip:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
     ".val{font:700 20px/28px Orbitron,'Space Grotesk',sans-serif;width:40px;text-align:center;font-variant-numeric:tabular-nums;color:#EAF4FF}"
     ".pips{display:flex;gap:4px}.pips.fl{flex:1}"
     ".pip{width:%dpx;height:36px;padding:0;background:#061426;border:1px solid #4676AB;cursor:pointer;transition:background 250ms,border-color 250ms}.pip.fl{flex:1;width:auto;min-width:0}"
     ".pip.on{background:#00D9FF;border-color:#00D9FF}.pip:hover{border-color:#00D9FF}"
     ".addbox{border-color:#00D9FF}" % (pw if pw else 20))
    ctl = lambda decv, incv, valv, pipsv, lbl: ('<div class="pips fl"><sc-for list="{{%s}}" as="p" hint-placeholder-count="10"><button class="pip fl {{p.cls}}" role="radio" aria-label="{{p.label}}" aria-pressed="{{p.on}}" onClick="{{p.set}}"></button></sc-for></div>' % pipsv)
    if phone:
        row = ('<div class="row rowp"><div class="l1"><span class="dn">{{d.name}}</span><span class="val">{{d.w2}}</span><button class="xb" aria-label="Remove {{d.name}}" onClick="{{d.remove}}">%s</button></div>'
               '<div class="l1"><button class="sb" aria-label="Decrease weight" onClick="{{d.dec}}">%s</button><div class="pips fl" role="radiogroup" aria-label="Weight"><sc-for list="{{d.pips}}" as="p" hint-placeholder-count="10"><button class="pip fl {{p.cls}}" role="radio" aria-label="{{p.label}}" aria-pressed="{{p.on}}" onClick="{{p.set}}"></button></sc-for></div><button class="sb" aria-label="Increase weight" onClick="{{d.inc}}">%s</button></div></div>') % (svg("x"), svg("minus"), svg("plus"))
        addbox = ('<sc-if value="{{adding}}" hint-placeholder-val="{{ false }}"><div class="row rowp addbox"><div class="l1"><input class="lu-input" style="flex:1;height:48px" placeholder="Domain name" aria-label="Domain name" maxlength="24" value="{{newName}}" onInput="{{onNewName}}"><button class="xb" aria-label="Cancel" onClick="{{toggleAdd}}">%s</button></div>'
                  '<div class="l1"><button class="sb" aria-label="Decrease weight" onClick="{{newDec}}">%s</button><div class="pips fl" role="radiogroup" aria-label="Weight"><sc-for list="{{newPips}}" as="p" hint-placeholder-count="10"><button class="pip fl {{p.cls}}" role="radio" aria-label="{{p.label}}" aria-pressed="{{p.on}}" onClick="{{p.set}}"></button></sc-for></div><button class="sb" aria-label="Increase weight" onClick="{{newInc}}">%s</button><span class="val">{{newW2}}</span></div>'
                  '<button class="lu-btn lu-btn--sm lu-btn--block" onClick="{{confirmAdd}}" disabled="{{addDisabled}}">Add domain</button></div></sc-if>') % (svg("x"), svg("minus"), svg("plus"))
    else:
        row = ('<div class="row rowd"><span class="dn">{{d.name}}</span><span class="val">{{d.w2}}</span><div class="pips" role="radiogroup" aria-label="Weight"><sc-for list="{{d.pips}}" as="p" hint-placeholder-count="10"><button class="pip {{p.cls}}" role="radio" aria-label="{{p.label}}" aria-pressed="{{p.on}}" onClick="{{p.set}}"></button></sc-for></div><button class="xb" aria-label="Remove {{d.name}}" onClick="{{d.remove}}">%s</button></div>') % svg("x")
        addbox = ('<sc-if value="{{adding}}" hint-placeholder-val="{{ false }}"><div class="row addbox" style="display:flex;flex-direction:column;gap:12px;padding:16px 12px 16px 20px"><div class="l1"><input class="lu-input" style="flex:1;height:48px" placeholder="Domain name" aria-label="Domain name" maxlength="24" value="{{newName}}" onInput="{{onNewName}}"><button class="lu-btn lu-btn--sm" onClick="{{confirmAdd}}" disabled="{{addDisabled}}">Add</button><button class="xb" aria-label="Cancel" onClick="{{toggleAdd}}">%s</button></div>'
                  '<div class="l1"><span class="val" style="text-align:left">{{newW2}}</span><div class="pips" role="radiogroup" aria-label="Weight"><sc-for list="{{newPips}}" as="p" hint-placeholder-count="10"><button class="pip {{p.cls}}" role="radio" aria-label="{{p.label}}" aria-pressed="{{p.on}}" onClick="{{p.set}}"></button></sc-for></div></div></div></sc-if>') % svg("x")
    addbtn = '<sc-if value="{{notAdding}}" hint-placeholder-val="{{ true }}"><button class="lu-btn lu-btn--secondary lu-btn--sm" style="align-self:flex-start" onClick="{{toggleAdd}}">%s Add domain</button></sc-if>' % svg("plus", 18)
    rows = '<sc-for list="{{domains}}" as="d" hint-placeholder-count="3">%s</sc-for>' % row
    empty = '<sc-if value="{{isEmpty}}" hint-placeholder-val="{{ false }}"><div class="lu-msg" style="padding:8px 0">%s At least one domain required</div></sc-if>' % svg("alert", 16)
    h1 = "24px" if phone else "32px"
    cont = '<button class="lu-btn" style="flex:1%s" disabled="{{contDisabled}}">Continue</button>' % (";padding:0 12px" if phone else "")
    back = '<button class="lu-btn lu-btn--secondary"%s>Back</button>' % (' style="padding:0 20px"' if phone else "")
    expl = "Higher weight means a domain counts more toward your overall level."
    mainpos = ("top:84px;bottom:96px;overflow-y:auto;justify-content:flex-start;padding-top:8px" if phone else "top:0;bottom:0;justify-content:center")
    body = ('<div class="dm" style="position:relative;width:%dpx;height:%dpx;overflow:hidden;background:#020817;font-family:\'Space Grotesk\',system-ui,sans-serif;color:#EAF4FF">'
            '%s%s'
            '<main style="position:absolute;left:%s;width:%s;%s;display:flex;flex-direction:column">'
            '%s<h1 class="fu" style="margin:16px 0 0;font-family:Orbitron,\'Space Grotesk\',sans-serif;font-weight:700;font-size:%s;line-height:1.25;letter-spacing:.08em;color:#EAF4FF">DOMAIN CONFIGURATION</h1>'
            '<p class="fu" style="margin:10px 0 %s;max-width:560px;font:400 %s/24px \'Space Grotesk\',sans-serif;color:#C5DAF0">%s</p>'
            '<div style="display:flex;flex-direction:column;gap:%s">%s%s%s%s</div>%s</main>%s%s</div>'
            ) % (W, H, hex_import(cid, W, H, 'ox="0.8" oy="0.25"'), scrim(phone),
                 "24px" if phone else "140px", "calc(100%% - 48px)" % () if phone else "640px", mainpos,
                 step_meter(2), h1, "20px" if phone else "28px", "15px" if phone else "16px", expl,
                 "10px" if phone else "12px", rows, empty, addbox, addbtn,
                 "" if phone else '<div style="display:flex;gap:16px;margin-top:32px">%s%s</div>' % (back, cont),
                 FOOTER(back + cont) if phone else "", MUTE_BTN(20 if phone else 40, 20 if phone else 36))
    logic = """const P = %s;
class Component extends DCLogic {
  renderVals() {
    %s
    const s = this.state || {};
    const g = (k) => (s[k] !== undefined ? s[k] : P[k]);
    const domains0 = g('domains'), adding = !!g('adding'), newName = g('newName') || '', newW = g('newW') || 5;
    const clamp = (n) => Math.max(1, Math.min(10, n));
    const keep = { domains: domains0, adding, newName, newW };
    const upd = (id, w) => this.setState({ ...keep, domains: domains0.map((d) => (d.id === id ? { ...d, w: clamp(w) } : d)) });
    const two = (n) => (n < 10 ? '0' + n : '' + n);
    const mkPips = (w, setter) => [1,2,3,4,5,6,7,8,9,10].map((i) => ({ cls: i <= w ? 'on' : '', on: i <= w ? 'true' : 'false', label: 'Weight ' + i, set: () => setter(i) }));
    const domains = domains0.map((d) => ({
      name: d.name, w2: two(d.w),
      inc: () => upd(d.id, d.w + 1), dec: () => upd(d.id, d.w - 1), pips: mkPips(d.w, (i) => upd(d.id, i)),
      remove: () => this.setState({ ...keep, domains: domains0.filter((x) => x.id !== d.id) })
    }));
    return {
      %s,
      domains, adding, notAdding: !adding, isEmpty: domains0.length === 0, contDisabled: domains0.length === 0,
      newName, newW2: two(newW), newPips: mkPips(newW, (i) => this.setState({ ...keep, newW: i })),
      newInc: () => this.setState({ ...keep, newW: clamp(newW + 1) }), newDec: () => this.setState({ ...keep, newW: clamp(newW - 1) }),
      onNewName: (e) => this.setState({ ...keep, newName: e.target.value }),
      toggleAdd: () => this.setState({ ...keep, adding: !adding, newName: '', newW: 5 }),
      addDisabled: !newName.trim(),
      confirmAdd: () => { if (!newName.trim()) return; this.setState({ domains: domains0.concat([{ id: Date.now(), name: newName.trim(), w: newW }]), adding: false, newName: '', newW: 5 }); }
    };
  }
}""" % (P, MUTE_JS, MUTE_VALS)
    return doc(title, W, H, style, body, logic)

# =================================================================== 5.4 PLAYER CREATION
PP = {
 "live": {"sel": "", "nick": "", "crop": False, "uploaded": False, "entered": False, "shape": "circle", "zoom": 140},
 "ready": {"sel": "3", "nick": "SungJin", "crop": False, "uploaded": False, "entered": False, "shape": "circle", "zoom": 140},
 "crop": {"sel": "", "nick": "", "crop": True, "uploaded": False, "entered": False, "shape": "circle", "zoom": 170},
 "uploaded": {"sel": "up", "nick": "SungJin", "crop": False, "uploaded": True, "entered": False, "shape": "circle", "zoom": 170},
 "welcome": {"sel": "3", "nick": "SungJin", "crop": False, "uploaded": False, "entered": True, "shape": "circle", "zoom": 140},
}
def player(phone, preset, cid, title):
    W, H = (390, 844) if phone else (1440, 900)
    P = json.dumps(PP[preset])
    style = BASE_CSS + (
     ".pc{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:%s}.pc .lu-card{width:100%%;height:%s;padding:%s;gap:%s;font-size:%s;letter-spacing:%s}.pc .lu-card__art{width:%s;height:%s;overflow:hidden}"
     "@keyframes rp{0%%{transform:scale(.2);opacity:.9}100%%{transform:scale(1);opacity:0}}.ring{position:absolute;border:1px solid #00D9FF;border-radius:50%%;animation:rp 2.4s ease-out infinite}"
     ) % (("8px", "104px", "8px", "8px", "12px", ".08em", "48px", "48px") if phone else ("16px", "164px", "16px", "12px", "14px", ".16em", "72px", "72px"))
    usz = 24 if phone else 32
    user = svg("user", usz, 1.5)
    cards = ('<div class="pc" role="group" aria-label="Avatar"><sc-for list="{{avatars}}" as="a" hint-placeholder-count="7"><button class="lu-card" aria-pressed="{{a.pressed}}" aria-label="Avatar {{a.label}}" onClick="{{a.pick}}"><span class="lu-card__check" aria-hidden="true">%s</span><span class="lu-card__art">%s</span>{{a.label}}</button></sc-for>'
             '<sc-if value="{{notUploaded}}" hint-placeholder-val="{{ true }}"><button class="lu-card" onClick="{{openCrop}}"><span class="lu-card__art">%s</span>Upload</button></sc-if>'
             '<sc-if value="{{uploaded}}" hint-placeholder-val="{{ false }}"><button class="lu-card" aria-pressed="{{upPressed}}" aria-label="Your photo" onClick="{{openCrop}}"><span class="lu-card__check" aria-hidden="true">%s</span><span class="lu-card__art" style="{{upShapeStyle}}">%s</span>You</button></sc-if></div>'
             ) % (svg("check", 14, 3), user, svg("upload", usz - 4, 1.5), svg("check", 14, 3), PHOTO)
    cw = 342 if phone else 520
    vp = 240 if phone else 280
    shape_btn = ('<div class="lu-seg" role="radiogroup" aria-label="Crop shape" style="display:flex;width:100%"><sc-for list="{{shapes}}" as="sh" hint-placeholder-count="2"><button role="radio" aria-checked="{{sh.checked}}" onClick="{{sh.pick}}" style="flex:1">{{sh.label}}</button></sc-for></div>')
    modal = ('<sc-if value="{{crop}}" hint-placeholder-val="{{ false }}"><div style="position:absolute;left:0;top:0;width:%dpx;height:%dpx;background:#020817E6;display:flex;align-items:center;justify-content:center">'
             '<div role="dialog" aria-label="Crop your photo" style="width:%dpx;max-width:calc(100%% - 32px);padding:%s;background:#0B2340;border:1px solid #2F8CFF47;box-shadow:%s;display:flex;flex-direction:column;gap:20px">'
             '<div style="display:flex;align-items:center;justify-content:space-between"><span style="font:700 18px/28px Orbitron,\'Space Grotesk\',sans-serif;letter-spacing:.1em;color:#EAF4FF">CROP YOUR PHOTO</span><button class="xb2" aria-label="Close" onClick="{{closeCrop}}" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;background:transparent;border:1px solid transparent;color:#8FB4DB;cursor:pointer">%s</button></div>'
             '<div style="position:relative;width:%dpx;height:%dpx;align-self:center;overflow:hidden;background:#061426;border:1px solid #2F8CFF47"><div style="position:absolute;left:0;top:0;width:100%%;height:100%%;transform:scale({{scale}});transform-origin:50%% 60%%">%s</div>'
             '<sc-if value="{{isCircle}}" hint-placeholder-val="{{ true }}"><div style="position:absolute;left:0;top:0;width:100%%;height:100%%;background:radial-gradient(circle at 50%% 50%%,rgba(2,8,23,0) 0,rgba(2,8,23,0) calc(50%% - 23px),rgba(2,8,23,.82) calc(50%% - 22px))"></div><div style="position:absolute;left:22px;top:22px;right:22px;bottom:22px;border:1px solid #00D9FF;border-radius:50%%"></div></sc-if>'
             '<sc-if value="{{isSquare}}" hint-placeholder-val="{{ false }}"><div style="position:absolute;left:22px;top:22px;right:22px;bottom:22px;border:1px solid #00D9FF;box-shadow:0 0 0 400px rgba(2,8,23,.82)"></div></sc-if></div>'
             '<div class="lu-field fw"><label class="lu-label" for="zm">Zoom</label><input id="zm" class="lu-range" type="range" min="100" max="300" step="10" value="{{zoom}}" style="--pct:{{zoomFill}};width:100%%" onInput="{{onZoom}}"></div>'
             '<div class="lu-field fw"><span class="lu-label">Shape</span>%s</div>'
             '<div style="display:flex;gap:12px"><button class="lu-btn lu-btn--secondary" style="flex:none;padding:0 20px" onClick="{{closeCrop}}">Cancel</button><button class="lu-btn" style="flex:1;padding:0 12px" onClick="{{useCrop}}">Use photo</button></div>'
             '</div></div></sc-if>') % (W, H, cw, "20px" if phone else "28px", M["glow-hero"], svg("x"), vp, vp, PHOTO, shape_btn)
    welcome = ('<sc-if value="{{entered}}" hint-placeholder-val="{{ false }}"><div style="position:absolute;left:0;top:0;width:%dpx;height:%dpx;background:#020817F2;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">'
               '<div style="position:absolute;left:50%%;top:50%%;width:0;height:0"><div class="ring" style="left:-%dpx;top:-%dpx;width:%dpx;height:%dpx"></div><div class="ring" style="left:-%dpx;top:-%dpx;width:%dpx;height:%dpx;animation-delay:.8s"></div></div>'
               '<div class="fu" style="font:500 14px/20px \'Space Grotesk\',sans-serif;letter-spacing:.24em;color:#9CC3EA;animation-delay:.3s">SYSTEM STATUS: ONLINE</div>'
               '<div class="fu" style="margin-top:20px;font:500 %dpx/28px Orbitron,\'Space Grotesk\',sans-serif;letter-spacing:.3em;color:#C5DAF0;animation-delay:.7s">WELCOME,</div>'
               '<div class="fu" style="margin-top:8px;max-width:%dpx;font:900 %dpx/1.1 Orbitron,\'Space Grotesk\',sans-serif;letter-spacing:.08em;color:#EAF4FF;text-shadow:0 0 36px rgba(0,217,255,.5);text-transform:uppercase;word-break:break-all;animation-delay:1.1s">{{nick}}</div>'
               '</div></sc-if>') % (W, H, (180 if phone else 260), (180 if phone else 260), (360 if phone else 520), (360 if phone else 520), (110 if phone else 160), (110 if phone else 160), (220 if phone else 320), (220 if phone else 320), 16 if phone else 20, W - 48, 36 if phone else 72)
    mainpos = ("top:84px;bottom:96px;overflow-y:auto;justify-content:flex-start;padding-top:8px" if phone else "top:0;bottom:0;justify-content:center")
    back = '<button class="lu-btn lu-btn--secondary"%s>Back</button>' % (' style="padding:0 20px"' if phone else "")
    enter = '<button class="lu-btn" style="flex:1%s" disabled="{{enterDisabled}}" onClick="{{enter}}">Enter the system</button>' % (";padding:0 8px;font-size:14px;letter-spacing:.14em" if phone else "")
    body = ('<div style="position:relative;width:%dpx;height:%dpx;overflow:hidden;background:#020817;font-family:\'Space Grotesk\',system-ui,sans-serif;color:#EAF4FF">'
            '%s%s'
            '<main style="position:absolute;left:%s;width:%s;%s;display:flex;flex-direction:column">'
            '%s<h1 class="fu" style="margin:16px 0 0;font-family:Orbitron,\'Space Grotesk\',sans-serif;font-weight:700;font-size:%s;line-height:1.25;letter-spacing:.08em;color:#EAF4FF">PLAYER CREATION</h1>'
            '<span class="lu-label" style="margin:%s 0 12px">Choose your avatar</span>%s'
            '<div class="lu-field fw" style="margin-top:%s"><label class="lu-label" for="nk">Nickname</label><input id="nk" class="lu-input" maxlength="15" value="{{nick}}" onInput="{{onNick}}" placeholder="Enter a nickname" autocomplete="off">'
            '<div class="lu-help lu-help--row"><span>This name will represent you inside the system.</span><span>{{count}}/15</span></div></div>'
            '%s</main>%s%s%s%s</div>'
            ) % (W, H, hex_import(cid, W, H, 'ox="0.8" oy="0.25"'), scrim(phone),
                 "24px" if phone else "140px", "calc(100% - 48px)" if phone else "640px", mainpos,
                 step_meter(3), "24px" if phone else "32px", "20px" if phone else "28px", cards, "20px" if phone else "24px",
                 "" if phone else '<div style="display:flex;gap:16px;margin-top:32px">%s%s</div>' % (back, enter),
                 FOOTER(back + enter) if phone else "", modal, welcome, MUTE_BTN(20 if phone else 40, 20 if phone else 36))
    logic = """const P = %s;
class Component extends DCLogic {
  renderVals() {
    %s
    const s = this.state || {};
    const g = (k) => (s[k] !== undefined ? s[k] : P[k]);
    const sel = g('sel'), nick = g('nick'), crop = !!g('crop'), uploaded = !!g('uploaded'), entered = !!g('entered'), shape = g('shape'), zoom = g('zoom');
    const avatars = ['1','2','3','4','5','6','7'].map((id) => ({ label: '0' + id, pressed: sel === id ? 'true' : 'false', pick: () => this.setState({ sel: id }) }));
    return {
      %s,
      avatars, crop, uploaded, notUploaded: !uploaded, entered, nick, count: nick.length,
      upPressed: sel === 'up' ? 'true' : 'false', upShapeStyle: shape === 'circle' ? '' : 'border-radius:0',
      isCircle: shape === 'circle', isSquare: shape === 'square', zoom, scale: zoom / 100, zoomFill: ((zoom - 100) / 200 * 100) + '%%',
      shapes: [['circle', 'Circle'], ['square', 'Square']].map(([id, l]) => ({ label: l, checked: shape === id ? 'true' : 'false', pick: () => this.setState({ shape: id }) })),
      onNick: (e) => this.setState({ nick: e.target.value.slice(0, 15) }),
      openCrop: () => this.setState({ crop: true }), closeCrop: () => this.setState({ crop: false }),
      onZoom: (e) => this.setState({ zoom: parseInt(e.target.value, 10) }),
      useCrop: () => this.setState({ crop: false, uploaded: true, sel: 'up' }),
      enterDisabled: !(sel && nick.trim()), enter: () => this.setState({ entered: true })
    };
  }
}""" % (P, MUTE_JS, MUTE_VALS)
    return doc(title, W, H, style, body, logic)

# =================================================================== approved copies (prototype links)
def read(f): return open(os.path.join(OUT, f), encoding="utf-8").read()
def must(s, old, new):
    assert old in s, old[:60]
    return s.replace(old, new, 1)

def build_all():
    files = {}
    # regenerate things changed by consistency fixes
    files["R5-2-Details-Desktop.dc.html"] = details(False, "live", "hx-d1", "Basic Details · Desktop")
    files["R5-2-Details-Phone.dc.html"] = details(True, "live", "hx-d2", "Basic Details · Phone")
    for k, i in [("empty", 1), ("focused", 2), ("filled", 3), ("error", 4), ("valid", 5)]:
        files["R5-2-State-%s.dc.html" % k.capitalize()] = details(True, k, "hx-s%d" % i, "Basic Details · " + k)
    files["R5-3-B-Pips.dc.html"] = domain2(False, "live", "hx-e2", "Domain Setup · Energy pips")
    files["R5-3-P-Phone.dc.html"] = domain2(True, "live", "hx-f0", "Domain Setup · Phone")
    for k, i in [("default", 1), ("adding", 2), ("custom", 3), ("empty", 4)]:
        files["R5-3-S-%s.dc.html" % k.capitalize()] = domain2(True, k, "hx-f%d" % i, "Domain Setup · " + k)
    files["R5-4-Player-Desktop.dc.html"] = player(False, "live", "hx-p1", "Player Creation · Desktop")
    files["R5-4-Player-Phone.dc.html"] = player(True, "live", "hx-p2", "Player Creation · Phone")
    files["R5-4-Phone-Crop.dc.html"] = player(True, "crop", "hx-p3", "Player Creation · Phone crop")
    files["R5-4-Phone-Welcome.dc.html"] = player(True, "welcome", "hx-p4", "Player Creation · Phone welcome")
    files["R5-4-S-Crop.dc.html"] = player(False, "crop", "hx-p5", "Player Creation · Crop")
    files["R5-4-S-Uploaded.dc.html"] = player(False, "uploaded", "hx-p6", "Player Creation · Uploaded")
    files["R5-4-S-Welcome.dc.html"] = player(False, "welcome", "hx-p7", "Player Creation · Welcome moment")
    # approved flow (static, clickable)
    a1 = read("R5-1-Boot-Desktop.dc.html").replace("hx-b1", "hx-ap1")
    a1 = must(a1, "</x-dc>", "")  # placeholder, replaced below
    a1 = read("R5-1-Boot-Desktop.dc.html").replace("hx-b1", "hx-ap1")
    a1 = must(a1, '<button class="mute', '<a href="Approved-2-Welcome.dc.html" aria-label="Continue to Welcome" style="position:absolute;left:0;top:0;width:1440px;height:900px;z-index:5"></a><button class="mute')
    files["Approved-1-Boot.dc.html"] = a1.replace("<title>Boot · Desktop</title>", "<title>Approved · 1 Boot</title>")
    a2 = read("R3-Desktop.dc.html").replace("hx-r3d", "hx-ap2")
    k = a2.rindex('<button class="btn fb"'); e = a2.index("</button>", k)
    blk = a2[k:e + len("</button>")].replace('<button class="btn fb" style="', '<a class="btn fb" href="Approved-3-Details.dc.html" style="text-decoration:none;box-sizing:border-box;').replace("</button>", "</a>")
    a2 = a2[:k] + blk + a2[e + len("</button>"):]
    files["Approved-2-Welcome.dc.html"] = a2.replace("<title>Welcome · Desktop</title>", "<title>Approved · 2 Welcome</title>")
    a3 = details(False, "valid", "hx-ap3", "Approved · 3 Basic Details")
    a3 = must(a3, '<button class="lu-btn lu-btn--block" disabled="{{regDisabled}}" style="margin-top:28px">Register</button>', '<a class="lu-btn lu-btn--block" href="Approved-4-Domains.dc.html" style="margin-top:28px;text-decoration:none;box-sizing:border-box">Register</a>')
    files["Approved-3-Details.dc.html"] = a3
    a4 = domain2(False, "default", "hx-ap4", "Approved · 4 Domain Setup")
    a4 = must(a4, '<button class="lu-btn" style="flex:1" disabled="{{contDisabled}}">Continue</button>', '<a class="lu-btn" href="Approved-5-Player.dc.html" style="flex:1;text-decoration:none;box-sizing:border-box">Continue</a>')
    files["Approved-4-Domains.dc.html"] = a4
    a5 = player(False, "ready", "hx-ap5", "Approved · 5 Player Creation")
    a5 = must(a5, '<button class="lu-btn" style="flex:1" disabled="{{enterDisabled}}" onClick="{{enter}}">Enter the system</button>', '<a class="lu-btn" href="Approved-6-Welcome.dc.html" style="flex:1;text-decoration:none;box-sizing:border-box">Enter the system</a>')
    files["Approved-5-Player.dc.html"] = a5
    files["Approved-6-Welcome-moment.dc.html"] = player(False, "welcome", "hx-ap6", "Approved · 6 Welcome moment")
    return files

if __name__ == "__main__":
    files = build_all()
    for n, t in files.items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t)
        print(n, len(t))
    cv = json.load(open(OUT + r"\canvas.json", encoding="utf-8"))
    def board(f, x, y, w, h, title, inter=False):
        cv["boards"][f] = {"x": x, "y": y, "w": w, "h": h, "title": title}
        if inter: cv["boards"][f]["is_interactive"] = True
        if f not in cv["order"]: cv["order"].insert(cv["order"].index("HexBg.dc.html"), f)
    Y5, Y6, Y7, Y8, YS = 8900, 10180, 11460, 12740, 14020
    cv["boards"]["R5-3-B-Pips.dc.html"]["title"] = "B · Energy pips · picked"
    board("R5-3-P-Phone.dc.html", 0, Y5, 390, 844, "Domain Setup · Phone (try it)", True)
    for i, (k, t) in enumerate([("Default", "1 · Default"), ("Adding", "2 · Adding a domain"), ("Custom", "3 · Custom added"), ("Empty", "4 · All removed")]):
        board("R5-3-S-%s.dc.html" % k, 470 * (i + 1), Y5, 390, 844, "Domain Setup · " + t)
    board("R5-4-Player-Desktop.dc.html", 0, Y6, 1440, 900, "Player Creation · Desktop (try it)", True)
    board("R5-4-Player-Phone.dc.html", 1520, Y6, 390, 844, "Player Creation · Phone (try it)", True)
    board("R5-4-Phone-Crop.dc.html", 1990, Y6, 390, 844, "Player Creation · Phone · crop")
    board("R5-4-Phone-Welcome.dc.html", 2460, Y6, 390, 844, "Player Creation · Phone · welcome")
    board("R5-4-S-Crop.dc.html", 0, Y7, 1440, 900, "Player Creation · Crop step")
    board("R5-4-S-Uploaded.dc.html", 1520, Y7, 1440, 900, "Player Creation · Uploaded, selected")
    board("R5-4-S-Welcome.dc.html", 3040, Y7, 1440, 900, "Player Creation · System online moment")
    xs = [0, 1520, 3040, 4560, 6080, 7600]
    for x, (f, t) in zip(xs, [("Approved-1-Boot", "1 · Boot"), ("Approved-2-Welcome", "2 · Welcome"), ("Approved-3-Details", "3 · Basic Details"), ("Approved-4-Domains", "4 · Domain Setup"), ("Approved-5-Player", "5 · Player Creation"), ("Approved-6-Welcome-moment", "6 · Welcome moment")]):
        board(f + ".dc.html", x, Y8, 1440, 900, t, True)
    cv["boards"]["HexBg.dc.html"]["y"] = YS
    cv["notes"]["sh"]["y"] = YS - 260
    for k, y, tx, mw in [("r53p", Y5, "Round 5.3 · Domain Setup (picked: B) · phone and states", 4480), ("r54", Y6, "Round 5.4 · Player Creation · desktop and phone", 4480), ("r54s", Y7, "Round 5.4 · Player Creation · states (desktop)", 4480), ("appr", Y8, "Approved screens · Boot → Welcome → Basic Details → Domain Setup → Player Creation (click the main button to follow the flow)", 8960)]:
        cv["notes"][k] = {"x": 0, "y": y - 260, "text": tx, "kind": "title1", "maxW": mw}
    json.dump(cv, open(OUT + r"\canvas.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(len(cv["boards"]), "boards")
