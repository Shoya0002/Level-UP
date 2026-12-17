import json, re, os
SP = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SP, "canvas", "project")
tok = json.load(open(SP + r"\ds\project\tokens.json", encoding="utf-8"))
M = {}
for fam in ("color", "spacing", "radius", "shadow", "duration", "easing"):
    for t in tok[fam]["tokens"]:
        M[t["name"]] = t["value"]
M["font-display"] = "Orbitron,'Space Grotesk',sans-serif"
M["font-body"] = "'Space Grotesk',system-ui,sans-serif"
css = open(SP + r"\ds\project\components\bundle.css", encoding="utf-8").read()
css = re.sub(r"@import[^\n]*\n", "", css)
css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
css = re.sub(r"var\(--([a-z0-9-]+)\)", lambda m: M.get(m.group(1), m.group(0)), css)
css = "\n".join(l for l in css.split("\n") if l.strip())
FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Space+Grotesk:wght@400;500;600&display=swap">'

ICON = {
 "vol": '<path d="M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z"/><path d="M16 9a5 5 0 0 1 0 6"/><path d="M19.364 18.364a9 9 0 0 0 0-12.728"/>',
 "volx": '<path d="M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z"/><line x1="22" x2="16" y1="9" y2="15"/><line x1="16" x2="22" y1="9" y2="15"/>',
 "alert": '<circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/>',
 "minus": '<path d="M5 12h14"/>', "plus": '<path d="M5 12h14"/><path d="M12 5v14"/>', "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
}
def svg(n, s=20, sw=1.75):
    return '<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % (s, s, sw, ICON[n])

MUTE_BTN = lambda right, top: ('<button class="mute lu-mute {{muteClass}}" onClick="{{toggleMute}}" aria-pressed="{{pressed}}" aria-label="Mute sound" style="position:absolute;right:%dpx;top:%dpx">'
  '<sc-if value="{{isOn}}" hint-placeholder-val="{{ true }}">%s</sc-if><sc-if value="{{isMuted}}" hint-placeholder-val="{{ false }}">%s</sc-if></button>') % (right, top, svg("vol", 22), svg("volx", 22))
MUTE_JS = "const muted = !!(this.state && this.state.muted);"
MUTE_VALS = "isMuted: muted, isOn: !muted, pressed: muted ? 'true' : 'false', muteClass: muted ? 'off' : '', toggleMute: () => this.setState({ muted: !muted })"

BASE_CSS = ("body{margin:0;background:#020817}" + css +
 ".lu-mute.off{color:#8FB4DB}.lu-field.fw{width:100%}"
 "@keyframes fu{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}@keyframes pd{0%,100%{box-shadow:0 0 0 0 rgba(0,217,255,.5)}50%{box-shadow:0 0 0 6px rgba(0,217,255,0)}}"
 ".fu{animation:fu .7s ease-out both}.dot{animation:pd 2.4s ease-out infinite}"
 "@media (prefers-reduced-motion:reduce){.fu,.dot{animation:none!important}}")

def doc(title, w, h, style, body, script_logic, props='"$preview":{"width":%d,"height":%d}'):
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>%s</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>\n%s\n<style>\n%s\n</style>\n</helmet>\n%s\n</x-dc>\n'
            '<script type="text/x-dc" data-dc-script data-props=\'{%s}\'>\n%s\n</script>\n</body>\n</html>\n') % (title, FONT, style, body, props % (w, h), script_logic)

def hex_import(cid, w, h, extra=""):
    r = ' r="34"' if w < 600 else ""
    return '<div style="position:absolute;left:0;top:0"><dc-import name="HexBg" w="%d" h="%d"%s cid="%s" %s hint-size="%dpx,%dpx"></dc-import></div>' % (w, h, r, cid, extra, w, h)

def scrim(phone):
    if phone: return '<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:linear-gradient(180deg,rgba(2,8,23,.6) 0%,rgba(2,8,23,.85) 45%,rgba(2,8,23,.92) 100%);pointer-events:none"></div>'
    return '<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:linear-gradient(90deg,rgba(2,8,23,.94) 0%,rgba(2,8,23,.72) 40%,rgba(2,8,23,0) 72%);pointer-events:none"></div>'

def FOOTER(inner):
    return '<div style="position:absolute;left:0;right:0;bottom:0;padding:24px 24px 24px;background:linear-gradient(180deg,rgba(2,8,23,0),#020817 38%%);display:flex;gap:12px;align-items:center">%s</div>' % inner

def step_meter(n):
    segs = ""
    for i in range(1, 4):
        on = i <= n
        segs += '<i style="display:block;width:40px;height:6px;background:%s;border:1px solid %s"></i>' % ("#00D9FF" if on else "#0B2340", "#00D9FF" if on else "#2A4263")
    return ('<div class="fu" style="display:flex;align-items:center;gap:16px"><div style="display:flex;gap:6px">%s</div>'
            '<span style="font:500 13px/18px \'Space Grotesk\',sans-serif;letter-spacing:.2em;color:#8FB4DB">STEP %d / 3</span></div>') % (segs, n)

# =================================================================== 5.1 BOOT
def pct(t): return round(t / 5.0 * 100, 3)
def kf(name, stops):  # stops: list of (t_seconds, css)
    return "@keyframes %s{%s}" % (name, "".join("%s%%{%s}" % (pct(t), c) for t, c in stops))

def boot(phone, reduced, cid, title):
    W, H = (390, 844) if phone else (1440, 900)
    ttl = 17 if phone else 40; tls = ".1em" if phone else ".12em"
    onl = 24 if phone else 64
    segw, segh, gap = (16, 12, 4) if phone else (24, 16, 6)
    logf = 12 if phone else 15
    style = BASE_CSS
    log_lines = ["LOADING PLAYER DATA…", "SYNCING DOMAINS…", "CALIBRATING RANK…"]
    if not reduced:
        style += kf("bk", [(0, "opacity:1"), (0.6, "opacity:0"), (4.7, "opacity:0"), (5, "opacity:1")])
        style += kf("cp", [(0, "opacity:0"), (0.15, "opacity:1"), (0.5, "opacity:1"), (0.62, "opacity:0"), (5, "opacity:0")])
        style += kf("ti", [(0, "opacity:0"), (0.6, "opacity:0"), (0.9, "opacity:1"), (2.7, "opacity:1"), (3.1, "opacity:0"), (5, "opacity:0")])
        style += kf("on", [(0, "opacity:0;letter-spacing:.5em"), (3.75, "opacity:0;letter-spacing:.5em"), (4.2, "opacity:1;letter-spacing:.2em"), (4.65, "opacity:1;letter-spacing:.2em"), (5, "opacity:1;letter-spacing:.2em")])
        style += kf("fl", [(0, "opacity:0"), (3.8, "opacity:0"), (3.95, "opacity:.9"), (4.5, "opacity:0"), (5, "opacity:0")])
        segs = ""
        for i in range(12):
            ti = 0.7 + (i + 1) * (2.0 / 12)
            style += kf("sg%d" % i, [(0, "background:#0B2340"), (ti - 0.01, "background:#0B2340"), (ti, "background:#00D9FF"), (5, "background:#00D9FF")])
            segs += '<i style="display:block;width:%dpx;height:%dpx;border:1px solid #2A4263;animation:sg%d 5s linear infinite"></i>' % (segw, segh, i)
        logs = ""
        for i, l in enumerate(log_lines):
            tl = 1.0 + i * 0.6
            style += kf("lg%d" % i, [(0, "opacity:0"), (tl - 0.01, "opacity:0"), (tl, "opacity:1"), (5, "opacity:1")])
            logs += '<div style="animation:lg%d 5s linear infinite">%s</div>' % (i, l)
        hexbg = hex_import(cid, W, H, 'boot="1" ox="0.5" oy="0.5"')
        init_anim = "animation:ti 5s linear infinite"; on_anim = "animation:on 5s linear infinite"
        extra = ('<div style="position:absolute;left:0;top:0;width:%dpx;height:%dpx;background:radial-gradient(circle at 50%% 50%%,rgba(0,217,255,.55),rgba(0,217,255,0) 45%%);animation:fl 5s linear infinite;pointer-events:none"></div>' % (W, H) +
                 '<div style="position:absolute;left:%dpx;top:%dpx;width:10px;height:10px;background:#00D9FF;box-shadow:0 0 24px 6px rgba(0,217,255,.6);animation:cp 5s linear infinite"></div>' % (W // 2 - 5, H // 2 - 5) +
                 '<div style="position:absolute;left:0;top:0;width:%dpx;height:%dpx;background:#000;animation:bk 5s linear infinite;pointer-events:none"></div>' % (W, H))
    else:
        style += kf("ti", [(0, "opacity:0"), (0.5, "opacity:1"), (2.0, "opacity:1"), (2.5, "opacity:0"), (5, "opacity:0")])
        style += kf("on", [(0, "opacity:0"), (2.5, "opacity:0"), (3.0, "opacity:1"), (4.5, "opacity:1"), (5, "opacity:0")])
        segs = "".join('<i style="display:block;width:%dpx;height:%dpx;border:1px solid #2A4263;background:#00D9FF"></i>' % (segw, segh) for _ in range(12))
        logs = "".join("<div>%s</div>" % l for l in log_lines)
        hexbg = hex_import(cid, W, H, 'still="1" ox="0.5" oy="0.5"')
        init_anim = "animation:ti 5s linear infinite"; on_anim = "animation:on 5s linear infinite"
        extra = ""
    style += "@media (prefers-reduced-motion:reduce){.lg *{animation:none!important}}"
    # text stack: INITIALIZING block and ONLINE share the centre
    initblock = ('<div style="position:absolute;left:0;width:%dpx;top:%dpx;display:flex;flex-direction:column;align-items:center;%s">'
                 '<div style="font-family:Orbitron,\'Space Grotesk\',sans-serif;font-weight:700;font-size:%dpx;letter-spacing:%s;color:#EAF4FF;text-align:center">SYSTEM INITIALIZING</div>'
                 '<div style="display:flex;gap:%dpx;margin-top:%dpx" aria-hidden="true">%s</div>'
                 '<div class="lg" style="margin-top:%dpx;display:flex;flex-direction:column;align-items:center;gap:6px;font:400 %dpx/20px \'Space Grotesk\',sans-serif;letter-spacing:.1em;color:#8FB4DB;height:72px">%s</div></div>'
                 % (W, H // 2 - (70 if not phone else 60), init_anim, ttl, tls, gap, 28 if not phone else 20, segs, 28 if not phone else 22, logf, logs))
    onblock = ('<div style="position:absolute;left:0;width:%dpx;top:%dpx;text-align:center;font-family:Orbitron,\'Space Grotesk\',sans-serif;font-weight:900;font-size:%dpx;letter-spacing:.2em;padding-left:.2em;color:#EAF4FF;text-shadow:0 0 36px rgba(0,217,255,.5);%s">SYSTEM ONLINE</div>'
               % (W, H // 2 - onl // 2 - 8, onl, on_anim))
    body = ('<div style="position:relative;width:%dpx;height:%dpx;overflow:hidden;background:#020817;font-family:\'Space Grotesk\',system-ui,sans-serif;color:#EAF4FF">%s%s%s%s%s%s</div>'
            % (W, H, hexbg, initblock, onblock, extra, MUTE_BTN(20 if phone else 40, 20 if phone else 36), ""))
    logic = "class Component extends DCLogic {\n  renderVals() {\n    %s\n    return { %s };\n  }\n}" % (MUTE_JS, MUTE_VALS)
    return doc(title, W, H, style, body, logic)

# =================================================================== 5.2 BASIC DETAILS
PRESETS = {
 "live":    {"name": "", "dob": "", "gender": "", "weight": "", "height": "", "focus": ""},
 "empty":   {"name": "", "dob": "", "gender": "", "weight": "", "height": "", "focus": ""},
 "focused": {"name": "Sung J", "dob": "", "gender": "", "weight": "", "height": "", "focus": "name"},
 "filled":  {"name": "Sung Jin", "dob": "1998-04-12", "gender": "Male", "weight": "", "height": "", "focus": "weight"},
 "error":   {"name": "Sung Jin", "dob": "2031-01-01", "gender": "Male", "weight": "72", "height": "178", "focus": ""},
 "valid":   {"name": "Sung Jin", "dob": "1998-04-12", "gender": "Male", "weight": "72", "height": "178", "focus": ""},
}
def details(phone, preset, cid, title):
    W, H = (390, 844) if phone else (1440, 900)
    left = "24px" if phone else "140px"
    mainw = "calc(100% - 48px)" if phone else "640px"
    h1 = "24px" if phone else "32px"
    P = json.dumps(PRESETS[preset])
    style = BASE_CSS
    main_pos = ("top:84px;bottom:96px;overflow-y:auto;justify-content:flex-start;padding-top:8px" if phone else "top:0;bottom:0;justify-content:center")
    gap = "20px" if phone else "24px"
    reg = '<button class="lu-btn lu-btn--block" disabled="{{regDisabled}}"%s>Register</button>'
    btn_in = "" if phone else reg % ' style="margin-top:28px"'
    footer = FOOTER(reg % '') if phone else ""
    msg = lambda v: '<sc-if value="{{ %s }}" hint-placeholder-val="{{ false }}"><div class="lu-msg">%s{{ %s }}</div></sc-if>' % (v, svg("alert", 16), v)
    body = ('<div style="position:relative;width:%dpx;height:%dpx;overflow:hidden;background:#020817;font-family:\'Space Grotesk\',system-ui,sans-serif;color:#EAF4FF">'
            '%s%s%s'
            '<main style="position:absolute;left:%s;width:%s;%s;display:flex;flex-direction:column">'
            '%s'
            '<h1 class="fu" style="margin:16px 0 0;font-family:Orbitron,\'Space Grotesk\',sans-serif;font-weight:700;font-size:%s;line-height:1.25;letter-spacing:.08em;color:#EAF4FF;animation-delay:.1s">PLAYER REGISTRATION</h1>'
            '<p class="fu" style="margin:10px 0 %s;font:400 14px/20px \'Space Grotesk\',sans-serif;letter-spacing:.12em;color:#8FB4DB;animation-delay:.2s">ALL FIELDS ARE REQUIRED</p>'
            '<div style="display:flex;flex-direction:column;gap:%s">'
            '<div class="lu-field fw"><label class="lu-label" for="nm">Real name</label><input id="nm" class="lu-input {{nameCls}}" value="{{name}}" onInput="{{onName}}" aria-invalid="{{nameInvalid}}" placeholder="Enter your name" autocomplete="off">%s</div>'
            '<div class="lu-field fw"><label class="lu-label" for="db">Date of birth</label><input id="db" type="date" class="lu-input {{dobCls}}" value="{{dob}}" onInput="{{onDob}}" aria-invalid="{{dobInvalid}}">%s</div>'
            '<div class="lu-field fw"><span class="lu-label" id="gl">Gender</span><div class="lu-seg" role="radiogroup" aria-labelledby="gl" style="display:flex;width:100%%"><sc-for list="{{genders}}" as="g" hint-placeholder-count="3"><button role="radio" aria-checked="{{g.checked}}" onClick="{{g.pick}}" style="flex:1;padding:0 4px">{{g.label}}</button></sc-for></div></div>'
            '<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:%s">'
            '<div class="lu-field fw"><label class="lu-label" for="wt">Weight</label><div class="lu-affix {{wtAff}}"><input id="wt" class="lu-input {{wtCls}}" inputmode="decimal" value="{{weight}}" onInput="{{onWeight}}" aria-invalid="{{wtInvalid}}" placeholder="0" aria-label="Weight in kilograms"><span class="lu-unit" aria-hidden="true">KG</span></div>%s</div>'
            '<div class="lu-field fw"><label class="lu-label" for="ht">Height</label><div class="lu-affix {{htAff}}"><input id="ht" class="lu-input {{htCls}}" inputmode="decimal" value="{{height}}" onInput="{{onHeight}}" aria-invalid="{{htInvalid}}" placeholder="0" aria-label="Height in centimetres"><span class="lu-unit" aria-hidden="true">CM</span></div>%s</div>'
            '</div></div>'
            '%s</main>%s%s</div>'
            ) % (W, H, hex_import(cid, W, H, 'ox="0.8" oy="0.25"'), scrim(phone), "", left, mainw, main_pos,
                 step_meter(1), h1, "28px" if not phone else "20px", gap, msg("errName"), msg("errDob"), "16px" if phone else "24px", msg("errWt"), msg("errHt"),
                 btn_in, footer, MUTE_BTN(20 if phone else 40, 20 if phone else 36))
    logic = """const P = %s;
class Component extends DCLogic {
  renderVals() {
    %s
    const s = this.state || {};
    const g = (k) => (s[k] !== undefined ? s[k] : P[k]);
    const name = g('name'), dob = g('dob'), gender = g('gender'), weight = g('weight'), height = g('height');
    const errName = name && !/^[\\p{L}][\\p{L} .'-]{1,39}$/u.test(name.trim()) ? 'INVALID NAME' : '';
    let errDob = '';
    if (dob) { const d = new Date(dob); errDob = (isNaN(d) || d > new Date() || d.getFullYear() < 1900) ? 'INVALID DATE' : ''; }
    const wn = parseFloat(weight), hn = parseFloat(height);
    const errWt = weight !== '' && weight !== undefined && !(wn >= 20 && wn <= 400) ? 'INVALID WEIGHT' : '';
    const errHt = height !== '' && height !== undefined && !(hn >= 80 && hn <= 260) ? 'INVALID HEIGHT' : '';
    const complete = !!(name && dob && gender && weight !== '' && height !== '');
    const valid = complete && !errName && !errDob && !errWt && !errHt;
    const foc = (k) => (P.focus === k ? ' is-focus' : '');
    const set = (k) => (e) => this.setState({ [k]: e.target.value });
    return {
      %s,
      name, dob, weight, height, errName, errDob, errWt, errHt,
      nameCls: (errName ? 'is-error' : '') + foc('name'), dobCls: (errDob ? 'is-error' : '') + foc('dob'),
      wtCls: (errWt ? 'is-error' : '') + foc('weight'), htCls: (errHt ? 'is-error' : '') + foc('height'),
      wtAff: (errWt ? 'is-error' : '') + foc('weight'), htAff: (errHt ? 'is-error' : '') + foc('height'),
      nameInvalid: errName ? 'true' : 'false', dobInvalid: errDob ? 'true' : 'false', wtInvalid: errWt ? 'true' : 'false', htInvalid: errHt ? 'true' : 'false',
      onName: set('name'), onDob: set('dob'), onWeight: set('weight'), onHeight: set('height'),
      genders: ['Male', 'Female', 'Transgender'].map((l) => ({ label: l, checked: gender === l ? 'true' : 'false', pick: () => this.setState({ gender: l }) })),
      regDisabled: !valid
    };
  }
}""" % (P, MUTE_JS, MUTE_VALS)
    return doc(title, W, H, style, body, logic)

# =================================================================== 5.3 DOMAIN SETUP
def domain(variant, cid, title):
    W, H = 1440, 900
    style = BASE_CSS + (
     ".row{display:flex;align-items:center;gap:16px;min-height:72px;padding:12px 16px 12px 20px;background:#061426;border:1px solid #2F8CFF47}"
     ".dn{flex:1;min-width:0;font:700 18px/28px Orbitron,'Space Grotesk',sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#EAF4FF;overflow:hidden;text-overflow:ellipsis}"
     ".xb{display:flex;align-items:center;justify-content:center;width:44px;height:44px;padding:0;background:transparent;border:1px solid transparent;color:#8FB4DB;cursor:pointer}.xb:hover{color:#FF6B6B;border-color:#FF6B6B}.xb:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
     ".val{font:700 20px/28px Orbitron,'Space Grotesk',sans-serif;width:44px;text-align:center;font-variant-numeric:tabular-nums;color:#EAF4FF}"
     ".pip{width:28px;height:36px;padding:0;background:#061426;border:1px solid #4676AB;cursor:pointer;transition:background 250ms}.pip.on{background:#00D9FF;border-color:#00D9FF}.pip:hover{border-color:#00D9FF}.pip:focus-visible{outline:2px solid #00D9FF;outline-offset:2px}"
     ".bar{height:10px;background:#0B2340;position:relative}.bar i{display:block;height:100%;background:#00D9FF;transition:width 400ms cubic-bezier(.2,.8,.2,1)}")
    stepper = lambda dec, inc, val: ('<div class="lu-step"><button aria-label="Decrease weight" onClick="{{%s}}">%s</button><output>{{%s}}</output><button aria-label="Increase weight" onClick="{{%s}}">%s</button></div>' % (dec, svg("minus"), val, inc, svg("plus")))
    if variant == "stepper":
        weight_ctl = '<div class="lu-step"><button aria-label="Decrease weight" onClick="{{d.dec}}">%s</button><output>{{d.w2}}</output><button aria-label="Increase weight" onClick="{{d.inc}}">%s</button></div>' % (svg("minus"), svg("plus"))
        newctl = stepper("newDec", "newInc", "newW2")
        rowmid = weight_ctl
    elif variant == "pips":
        rowmid = '<span class="val">{{d.w2}}</span><div class="lu-pips" style="gap:6px" role="radiogroup" aria-label="Weight"><sc-for list="{{d.pips}}" as="p" hint-placeholder-count="10"><button class="pip {{p.cls}}" role="radio" aria-label="{{p.label}}" aria-pressed="{{p.on}}" onClick="{{p.set}}"></button></sc-for></div>'
        newctl = '<span class="val">{{newW2}}</span><div style="display:flex;gap:6px" role="radiogroup" aria-label="Weight"><sc-for list="{{newPips}}" as="p" hint-placeholder-count="10"><button class="pip {{p.cls}}" role="radio" aria-label="{{p.label}}" aria-pressed="{{p.on}}" onClick="{{p.set}}"></button></sc-for></div>'
    else:  # slider + influence
        rowmid = '<input class="lu-range" type="range" min="1" max="10" step="1" value="{{d.w}}" style="--pct:{{d.fill}};width:200px" aria-label="Weight" onInput="{{d.slide}}"><span class="val">{{d.w2}}</span>'
        newctl = '<input class="lu-range" type="range" min="1" max="10" step="1" value="{{newW}}" style="--pct:{{newFill}};width:200px" aria-label="Weight" onInput="{{newSlide}}"><span class="val">{{newW2}}</span>'
    listw = "640px" if variant != "slider" else "620px"
    rows = ('<sc-for list="{{domains}}" as="d" hint-placeholder-count="3"><div class="row"><span class="dn">{{d.name}}</span>%s<button class="xb" aria-label="Remove {{d.name}}" onClick="{{d.remove}}">%s</button></div></sc-for>' % (rowmid, svg("x")))
    addrow = ('<sc-if value="{{adding}}" hint-placeholder-val="{{ false }}"><div class="row" style="border-color:#00D9FF"><input class="lu-input" style="flex:1;height:48px" placeholder="Domain name" aria-label="Domain name" maxlength="24" value="{{newName}}" onInput="{{onNewName}}">%s'
              '<button class="lu-btn lu-btn--sm" onClick="{{confirmAdd}}" disabled="{{addDisabled}}">Add</button><button class="xb" aria-label="Cancel" onClick="{{toggleAdd}}">%s</button></div></sc-if>'
              '<sc-if value="{{notAdding}}" hint-placeholder-val="{{ true }}"><button class="lu-btn lu-btn--secondary lu-btn--sm" style="align-self:flex-start" onClick="{{toggleAdd}}">%s Add domain</button></sc-if>') % (newctl, svg("x"), svg("plus", 18))
    empty = '<sc-if value="{{isEmpty}}" hint-placeholder-val="{{ false }}"><div class="lu-msg" style="padding:8px 0">%s At least one domain required</div></sc-if>' % svg("alert", 16)
    preview = ""
    if variant == "slider":
        preview = ('<aside style="position:absolute;left:880px;top:0;bottom:0;width:380px;display:flex;flex-direction:column;justify-content:center">'
                   '<div style="padding:28px;background:#0B2340;border:1px solid #2F8CFF47;box-shadow:%s">'
                   '<div style="font:500 13px/18px \'Space Grotesk\',sans-serif;letter-spacing:.2em;color:#8FB4DB">INFLUENCE ON OVERALL LEVEL</div>'
                   '<div style="display:flex;flex-direction:column;gap:20px;margin-top:24px">'
                   '<sc-for list="{{domains}}" as="d" hint-placeholder-count="3"><div><div style="display:flex;justify-content:space-between;font:600 14px/20px \'Space Grotesk\',sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#C5DAF0;margin-bottom:8px"><span>{{d.name}}</span><span style="font-family:Orbitron,sans-serif;color:#EAF4FF">{{d.pct}}%%</span></div><div class="bar"><i style="width:{{d.pct}}%%"></i></div></div></sc-for>'
                   '<sc-if value="{{isEmpty}}" hint-placeholder-val="{{ false }}"><div style="font:400 14px/20px \'Space Grotesk\',sans-serif;color:#8FB4DB">NO DOMAINS TO SHOW</div></sc-if>'
                   '</div></div></aside>') % M["glow-none"]
    body = ('<div style="position:relative;width:1440px;height:900px;overflow:hidden;background:#020817;font-family:\'Space Grotesk\',system-ui,sans-serif;color:#EAF4FF">'
            '%s%s'
            '<main style="position:absolute;left:140px;width:%s;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center">'
            '%s'
            '<h1 class="fu" style="margin:16px 0 0;font-family:Orbitron,\'Space Grotesk\',sans-serif;font-weight:700;font-size:32px;line-height:1.25;letter-spacing:.08em;color:#EAF4FF">DOMAIN CONFIGURATION</h1>'
            '<p class="fu" style="margin:12px 0 28px;max-width:560px;font:400 16px/24px \'Space Grotesk\',sans-serif;color:#C5DAF0">Higher weight means a domain counts more toward your overall level.</p>'
            '<div style="display:flex;flex-direction:column;gap:12px">%s%s%s</div>'
            '<div style="display:flex;gap:16px;margin-top:32px"><button class="lu-btn lu-btn--secondary">Back</button><button class="lu-btn" style="flex:1" disabled="{{contDisabled}}">Continue</button></div>'
            '</main>%s%s</div>') % (hex_import(cid, W, H, 'ox="0.8" oy="0.25"'), scrim(False), listw, step_meter(2), rows, empty, addrow, preview, MUTE_BTN(40, 36))
    logic = """class Component extends DCLogic {
  renderVals() {
    %s
    const s = this.state || {};
    const domains0 = s.domains || [{ id: 1, name: 'Career', w: 7 }, { id: 2, name: 'Health', w: 5 }, { id: 3, name: 'Studies', w: 6 }];
    const adding = !!s.adding, newName = s.newName || '', newW = s.newW || 5;
    const clamp = (n) => Math.max(1, Math.min(10, n));
    const upd = (id, w) => this.setState({ domains: domains0.map((d) => (d.id === id ? { ...d, w: clamp(w) } : d)) });
    const total = domains0.reduce((a, d) => a + d.w, 0) || 1;
    const two = (n) => (n < 10 ? '0' + n : '' + n);
    const mkPips = (w, setter) => [1,2,3,4,5,6,7,8,9,10].map((i) => ({ cls: i <= w ? 'on' : '', on: i <= w ? 'true' : 'false', label: 'Weight ' + i, set: () => setter(i) }));
    const domains = domains0.map((d) => ({
      name: d.name, w: d.w, w2: two(d.w), pct: Math.round((d.w / total) * 100), fill: ((d.w - 1) / 9 * 100) + '%%',
      inc: () => upd(d.id, d.w + 1), dec: () => upd(d.id, d.w - 1), slide: (e) => upd(d.id, parseInt(e.target.value, 10)),
      pips: mkPips(d.w, (i) => upd(d.id, i)),
      remove: () => this.setState({ domains: domains0.filter((x) => x.id !== d.id) })
    }));
    return {
      %s,
      domains, adding, notAdding: !adding, isEmpty: domains0.length === 0, contDisabled: domains0.length === 0,
      newName, newW, newW2: two(newW), newFill: ((newW - 1) / 9 * 100) + '%%',
      newPips: mkPips(newW, (i) => this.setState({ domains: domains0, adding: true, newName, newW: i })),
      newInc: () => this.setState({ domains: domains0, newW: clamp(newW + 1) }), newDec: () => this.setState({ domains: domains0, newW: clamp(newW - 1) }),
      newSlide: (e) => this.setState({ domains: domains0, newW: parseInt(e.target.value, 10) }),
      onNewName: (e) => this.setState({ domains: domains0, newName: e.target.value }),
      toggleAdd: () => this.setState({ domains: domains0, adding: !adding, newName: '', newW: 5 }),
      addDisabled: !newName.trim(),
      confirmAdd: () => { if (!newName.trim()) return; this.setState({ domains: domains0.concat([{ id: Date.now(), name: newName.trim(), w: newW }]), adding: false, newName: '', newW: 5 }); }
    };
  }
}""" % (MUTE_JS, MUTE_VALS)
    return doc(title, W, H, style, body, logic)

if __name__ == '__main__':
    # =================================================================== write files
    files = {
     "R5-1-Boot-Desktop.dc.html": boot(False, False, "hx-b1", "Boot · Desktop"),
     "R5-1-Boot-Phone.dc.html": boot(True, False, "hx-b2", "Boot · Phone"),
     "R5-1-Boot-Reduced.dc.html": boot(False, True, "hx-b3", "Boot · Reduced motion"),
     "R5-2-Details-Desktop.dc.html": details(False, "live", "hx-d1", "Basic Details · Desktop"),
     "R5-2-Details-Phone.dc.html": details(True, "live", "hx-d2", "Basic Details · Phone"),
     "R5-2-State-Empty.dc.html": details(True, "empty", "hx-s1", "Basic Details · Empty"),
     "R5-2-State-Focused.dc.html": details(True, "focused", "hx-s2", "Basic Details · Focused"),
     "R5-2-State-Filled.dc.html": details(True, "filled", "hx-s3", "Basic Details · Filled"),
     "R5-2-State-Error.dc.html": details(True, "error", "hx-s4", "Basic Details · Error"),
     "R5-2-State-Valid.dc.html": details(True, "valid", "hx-s5", "Basic Details · Valid"),
     "R5-3-A-Stepper.dc.html": domain("stepper", "hx-e1", "Domain Setup · Stepper list"),
     "R5-3-B-Pips.dc.html": domain("pips", "hx-e2", "Domain Setup · Energy pips"),
     "R5-3-C-Influence.dc.html": domain("slider", "hx-e3", "Domain Setup · Live influence"),
    }
    for n, t in files.items():
        open(os.path.join(OUT, n), "w", encoding="utf-8", newline="\n").write(t)
        print(n, len(t))

    # canvas.json
    cv = json.load(open(OUT + r"\canvas.json", encoding="utf-8"))
    def board(f, x, y, w, h, title, inter=False):
        cv["boards"][f] = {"x": x, "y": y, "w": w, "h": h, "title": title}
        if inter: cv["boards"][f]["is_interactive"] = True
        if f not in cv["order"]: cv["order"].insert(len(cv["order"]) - 1 if "HexBg.dc.html" in cv["order"] else len(cv["order"]), f)
    Y1, Y2, Y3, Y4, YS = 3940, 5220, 6500, 7620, 8900
    board("R5-1-Boot-Desktop.dc.html", 0, Y1, 1440, 900, "Boot · Desktop (loops 5s)")
    board("R5-1-Boot-Phone.dc.html", 1520, Y1, 390, 844, "Boot · Phone")
    board("R5-1-Boot-Reduced.dc.html", 1990, Y1, 1440, 900, "Boot · Reduced motion")
    board("R5-2-Details-Desktop.dc.html", 0, Y2, 1440, 900, "Basic Details · Desktop (try it)", True)
    board("R5-2-Details-Phone.dc.html", 1520, Y2, 390, 844, "Basic Details · Phone (try it)", True)
    for i, (f, t) in enumerate([("Empty", "1 · Empty"), ("Focused", "2 · Focused"), ("Filled", "3 · Filled"), ("Error", "4 · Inline error"), ("Valid", "5 · All valid")]):
        board("R5-2-State-%s.dc.html" % f, i * 470, Y3, 390, 844, "Basic Details · " + t)
    board("R5-3-A-Stepper.dc.html", 0, Y4, 1440, 900, "A · Stepper list", True)
    board("R5-3-B-Pips.dc.html", 1520, Y4, 1440, 900, "B · Energy pips", True)
    board("R5-3-C-Influence.dc.html", 3040, Y4, 1440, 900, "C · Live influence", True)
    cv["boards"]["HexBg.dc.html"]["y"] = YS
    cv["notes"]["sh"]["y"] = YS - 260
    for k, y, tx in [("r51", Y1, "Round 5.1 · Boot animation"), ("r52", Y2, "Round 5.2 · Basic Details"), ("r52s", Y3, "Round 5.2 · Basic Details states (phone)"), ("r53", Y4, "Round 5.3 · Domain Setup · Variations")]:
        cv["notes"][k] = {"x": 0, "y": y - 260, "text": tx, "kind": "title1", "maxW": 4480}
    json.dump(cv, open(OUT + r"\canvas.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(len(cv["boards"]), "boards")
