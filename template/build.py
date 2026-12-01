# -*- coding: utf-8 -*-
# shatwi-motion — Arabic "steps" motion video engine (HyperFrames + GSAP)
#   python build.py            → index.html + sfx.json   (run inside the project's hf/ folder)
# Inputs:
#   spec.json            beats (caption text + markers + one scene per beat) — see rules/spec.md
#   ../voice/timing.json (optional) real word timing {blocks:{<beat id>:{a,b,words:[{w,a,b}]}}}
#                        if missing → reading-pace timing (spec "pace" words/sec, default 2.2) — the default: no voice
# Caption markers inside "say":  |  = new caption chunk   *word* = accent word   word~3 = caption word covering 3 timed words
import json, sys, html, os, math
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass

V = 'main'
SPEC = json.load(open('spec.json', encoding='utf8'))
E = html.escape

# ---------------------------------------------------------------- beats + timing
beats = list(SPEC['beats'])
HANDLE = (SPEC.get('handle') or '').strip()
PACE = float(SPEC.get('pace', 2.2))   # words per second when there is no voice

def tokens(say):
    out = []
    for raw in say.split():
        if raw == '|': out.append('|'); continue
        acc = raw.startswith('*')
        raw = raw.replace('*', '')
        n = 1
        if '~' in raw:
            raw, n = raw.rsplit('~', 1); n = int(n)
        out.append((raw, acc, n))
    return out

def say_of(b):
    s = b['say']
    return s[V] if isinstance(s, dict) else s

TPATH = '../voice/timing.json'
if os.path.exists(TPATH):
    B = json.load(open(TPATH, encoding='utf8'))['blocks']
    SYN = False
else:                                   # reading-pace timing (no voice)
    B, t = {}, 0.4
    step = 1 / PACE
    for b in beats:
        ws = []; c0, cn = t, 0
        for tk in tokens(say_of(b)) + ['|']:
            if tk == '|':                 # a caption chunk stays readable: ≥ 0.5 s + 0.3 s per word
                if cn: t = max(t, c0 + .5 + .3 * cn)
                c0, cn = t, 0; continue
            cn += 1
            for _ in range(tk[2]):
                ws.append({'w': tk[0], 'a': round(t, 3), 'b': round(t + step * .85, 3)}); t += step
        B[b['id']] = {'a': ws[0]['a'], 'b': ws[-1]['b'], 'words': ws}
        t += b.get('hold', .6)          # extra seconds on screen after the last word
    SYN = True

DUR = round(B[beats[-1]['id']]['b'] + 1.4, 2)
H, js, sfx = [], [], []

def S(t, f, g=-16): sfx.append((round(t, 3), f, g))
def X(s): js.append(s)

def inn(sel, t, d=.34, frm='opacity:0,scale:.96,filter:"blur(8px)"', to='opacity:1,scale:1,filter:"blur(0px)"', ease='power3.out'):
    X(f'tl.set("{sel}",{{{frm}}},0);')
    X(f'tl.fromTo("{sel}",{{{frm}}},{{{to},duration:{d},ease:"{ease}",immediateRender:false}},{t:.3f});')

def whip(sel, t, dy=90, d=.36):      # fast entrance with motion blur
    inn(sel, t, d, f'opacity:0,y:{dy},scale:.92,filter:"blur(14px)"', 'opacity:1,y:0,scale:1,filter:"blur(0px)"', 'expo.out')

def pop(sel, t, d=.34):
    inn(sel, t, d, 'opacity:0,scale:.5', 'opacity:1,scale:1', 'back.out(1.7)')

def pulse(sel, t, s=1.08):
    X(f'tl.to("{sel}",{{scale:{s},duration:.12,ease:"power2.out",yoyo:true,repeat:1}},{t:.3f});')

SPARK = ('<svg viewBox="-50 -50 100 100" width="62%" height="62%"><g stroke="#fff" stroke-width="9" stroke-linecap="round">'
         + ''.join(f'<line x1="0" y1="0" x2="{40*math.cos(math.radians(a)):.1f}" y2="{40*math.sin(math.radians(a)):.1f}"/>' for a in range(0, 360, 45))
         + '</g><circle r="9" fill="#fff"/></svg>')
CHECK = '<svg viewBox="0 0 24 24" width="60%" height="60%"><path d="M5 12.5l4.5 4.5L19 7.5" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CURSOR = '<svg viewBox="0 0 24 24" width="64" height="64"><path d="M4 2l16 10-7 1.6L9.6 21z" fill="#1D130C" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>'
LOCK = '<svg viewBox="0 0 24 24" width="56%" height="56%"><rect x="5" y="10" width="14" height="11" rx="2.5" fill="#fff"/><path d="M8 10V7a4 4 0 018 0v3" stroke="#fff" stroke-width="2.4" fill="none"/></svg>'
SEND = '<svg viewBox="0 0 24 24" width="55%" height="55%"><path d="M12 19V5m0 0l-6 6m6-6l6 6" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
PLANE = '<svg viewBox="0 0 24 24" width="110" height="110"><path d="M2 11.5L22 3l-6.5 18-3.2-7.3z" fill="#F26A0C"/><path d="M12.3 13.7L22 3" stroke="#FFD2B0" stroke-width="1.2"/></svg>'

def appic(cls='appic', sid=''):
    return f'<div class="{cls}"{f" id={sid}" if sid else ""}>{SPARK}</div>'

def chrome(sid, step, a, dark):
    """step pill + ghost number, both entering first (the bridge between steps)"""
    if not step: return ''
    inn(f'#{sid}-g', a, .45, 'opacity:0,scale:1.25,filter:"blur(18px)"', f'opacity:{1 if dark else .75},scale:1,filter:"blur(0px)"', 'power3.out')
    whip(f'#{sid}-p', a + .08, -40, .3)
    S(a + .05, 'num.wav', -20)
    return (f'<div class="ghost" data-layout-ignore id="{sid}-g">{step:02d}</div>'
            f'<div class="pill" id="{sid}-p">الخطوة<b>{step}</b></div>')

def cursor_to(sid, t_click, x0, y0, x1, y1, t_in=None):
    t_in = t_in if t_in is not None else t_click - .7
    X(f'tl.set("#{sid}-cur",{{x:{x0},y:{y0},opacity:0}},0);')
    X(f'tl.to("#{sid}-cur",{{opacity:1,duration:.15}},{t_in:.3f});')
    X(f'tl.to("#{sid}-cur",{{x:{x1},y:{y1},duration:{max(.3, t_click - t_in - .08):.2f},ease:"power3.inOut"}},{t_in:.3f});')
    X(f'tl.to("#{sid}-cur",{{scale:.82,duration:.08,yoyo:true,repeat:1,transformOrigin:"0 0"}},{t_click:.3f});')
    S(t_click, 'tick.wav', -14)
    return f'<div class="cursor" id="{sid}-cur">{CURSOR}</div>'

# ---------------------------------------------------------------- scene kinds
def k_cover(sid, a, b, p, W, dark):
    tags = p.get('tags', [])[:4]
    pos = [(150, 680), (790, 680), (150, 1320), (790, 1320)]
    tg = ''.join(f'<div class="tag" id="{sid}-tg{i}" style="left:{x}px;top:{y}px">{E(t)}</div>' for i, (t, (x, y)) in enumerate(zip(tags, pos)))
    trk = ('<div class="trk" style="top:330px"><i style="width:22%;background:#F26A0C"></i><i style="width:14%;background:#FF9B4E"></i><i style="width:40%;background:#F6C7A3"></i></div>'
           '<div class="trk" style="top:380px"><i style="width:30%;background:#5A2A12"></i><i style="width:26%;background:#8A4A2A"></i><i style="width:20%;background:#5A2A12"></i></div>')
    X(f'tl.set("#{sid}-mon",{{rotationY:-16,rotationX:6,transformPerspective:1800}},0);')
    X(f'tl.to("#{sid}-mon",{{rotationY:10,rotationX:2,scale:1.05,duration:{b - a:.2f},ease:"sine.inOut"}},0);')
    X(f'tl.fromTo("#{sid}-ph",{{x:0}},{{x:330,duration:{b - a:.2f},ease:"none",immediateRender:false}},0);')
    for i in range(len(tags)):
        X(f'tl.fromTo("#{sid}-tg{i}",{{y:0}},{{y:{(-26, 22, -18, 26)[i % 4]},duration:{b - a:.2f},ease:"sine.inOut",immediateRender:false}},0);')
    pulse('#cv-t2', W(p.get('pulse', 1)), 1.06)
    return f'''<div class="stg">
<div id="{sid}-t1" style="position:absolute;inset:0"><div id="cv-t1">{p["t1"]}</div></div>
<div id="{sid}-t2" style="position:absolute;inset:0"><div id="cv-t2">{p["t2"]}</div></div>
<div id="cv-mon"><div id="{sid}-mon"><div class="scr"><div class="in">{appic()}<div class="nm">{E(p.get("app", ""))}</div>{trk}<div class="ph" id="{sid}-ph"></div></div></div>
<div class="neck"></div><div class="foot"></div></div></div>
{tg}{f'<div id="handle">{E(HANDLE)}</div>' if HANDLE else ""}</div>'''

def k_roadmap(sid, a, b, p, W, dark):
    labels = p['labels']; n = len(labels)
    y0, y1 = 1420, 780
    pts = [(540, y0)] + [((290 if i % 2 else 790), y0 - i * (y0 - y1) / n) for i in range(1, n + 1)]
    d = f'M{pts[0][0]} {pts[0][1]}'
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        dy = (ya - yb) * .55
        d += f' C{xa} {ya - dy:.0f} {xb} {yb + dy:.0f} {xb} {yb:.0f}'
    ms = ''
    for i, (x, y) in enumerate(pts[1:]):
        side = 'r' if x < 540 else 'l'
        ms += f'<div class="ms {side}" id="{sid}-m{i}" style="left:{x}px;top:{y:.0f}px"><i></i><span><b>{i + 1}</b>{E(labels[i])}</span></div>'
    fx, fy = pts[-1]
    flag = f'<svg id="{sid}-fl" class="flag" viewBox="0 0 90 140" style="position:absolute;left:{fx - 8}px;top:{fy - 150:.0f}px;width:90px;height:140px"><line x1="8" y1="0" x2="8" y2="140" stroke="#1D130C" stroke-width="6"/><path d="M11 4 L80 26 L11 50z" fill="#F26A0C"/></svg>'
    t0, td = a + .25, max(1.2, (b - a) - .7)
    X(f'tl.set("#{sid}-path",{{strokeDasharray:4000,strokeDashoffset:4000}},0);')
    X(f'tl.to("#{sid}-path",{{strokeDashoffset:0,duration:{td:.2f},ease:"power1.inOut"}},{t0:.3f});')
    X(f'tl.fromTo("#{sid}-cam",{{y:-220,scale:1.12}},{{y:0,scale:1,duration:{td + .3:.2f},ease:"power2.inOut",immediateRender:false}},{a:.3f});')
    for i in range(n):
        pop(f'#{sid}-m{i}', t0 + td * (i + 1) / (n + .4), .3)
    pop(f'#{sid}-fl', t0 + td - .1, .35)
    whip(f'#{sid}-t', a + .05, -50)
    S(t0 + td - .1, 'ding.wav', -18)
    return f'''<div class="stg"><div id="{sid}-t"><div id="rm-t">{p["title"]}</div></div>
<div id="{sid}-cam" style="position:absolute;inset:0"><svg id="rm-svg" viewBox="0 0 1080 1920"><path d="{d}" fill="none" stroke="#F8C39A" stroke-width="34" stroke-linecap="round" opacity=".45"/>
<path id="{sid}-path" d="{d}" fill="none" stroke="#F26A0C" stroke-width="16" stroke-linecap="round"/></svg>{ms}{flag}</div></div>'''

def k_window(sid, a, b, p, W, dark):
    tc = W(p.get('click', 2))
    whip(f'#{sid}-w', a + .2, 110)
    X(f'tl.to("#{sid}-btn",{{scale:.92,duration:.08,yoyo:true,repeat:1}},{tc:.3f});')
    X(f'tl.to("#{sid}-btn",{{opacity:0,duration:.15}},{tc + .2:.3f});')
    X(f'tl.to("#{sid}-pr,#{sid}-pc",{{opacity:1,duration:.15}},{tc + .25:.3f});')
    X(f'tl.set("#{sid}-pr b",{{scaleX:0}},0);')
    X(f'tl.to("#{sid}-pr b",{{scaleX:1,duration:.95,ease:"power1.inOut"}},{tc + .3:.3f});')
    X(f'const {sid}P={{v:0}};tl.fromTo({sid}P,{{v:0}},{{v:100,duration:.95,ease:"power1.inOut",immediateRender:false,onUpdate:()=>{{document.getElementById("{sid}-pc").textContent=Math.round({sid}P.v)+"%"}}}},{tc + .3:.3f});')
    tm = min(b - .55, tc + 1.4)
    X(f'tl.to("#{sid}-w",{{scale:.45,opacity:0,filter:"blur(10px)",duration:.3,ease:"power2.in"}},{tm:.3f});')
    X(f'tl.to("#{sid}-cur",{{opacity:0,duration:.15}},{tm:.3f});')
    inn(f'#{sid}-ic', tm + .18, .45, 'opacity:0,scale:.3', 'opacity:1,scale:1', 'back.out(1.5)')
    S(tc + 1.25, 'ding.wav', -20)
    return f'''<div class="stg">{chrome(sid, p.get("step"), a, dark)}
<div class="win" id="{sid}-w"><div class="bar"><i></i><i></i><i></i><span>{E(p.get("url", ""))}</span></div>
<div class="body">{appic()}<div class="nm">{E(p.get("app", ""))}</div><div class="btn" id="{sid}-btn">{E(p.get("btn", "تحميل"))}</div></div>
<div class="prog" id="{sid}-pr"><b></b></div><div class="pct" id="{sid}-pc">0%</div></div>
<div class="bigic">{appic(sid=f"{sid}-ic")}</div>
{cursor_to(sid, tc, 900, 1450, 560, 1105)}</div>'''

def k_terminal(sid, a, b, p, W, dark):
    txt = p['text']; t1 = a + .55; t2 = min(b - .8, W(p.get('done', -1)) if 'done' in p else b - .9)
    whip(f'#{sid}-tm', a + .2, 110)
    X(f'const {sid}T={json.dumps(txt)};const {sid}Q={{v:0}};tl.fromTo({sid}Q,{{v:0}},{{v:{len(txt)},duration:{t2 - t1:.2f},ease:"none",immediateRender:false,onUpdate:()=>{{document.getElementById("{sid}-tx").textContent={sid}T.slice(0,Math.round({sid}Q.v))}}}},{t1:.3f});')
    pop(f'#{sid}-k', t2 + .05, .3)
    X(f'tl.to("#{sid}-k",{{y:8,duration:.07,yoyo:true,repeat:1}},{t2 + .35:.3f});')
    S(t1, 'typing.wav', -20); S(t2 + .35, 'tick.wav', -16)
    return f'''<div class="stg">{chrome(sid, p.get("step"), a, dark)}
<div class="term" id="{sid}-tm"><div class="bar"><i></i><i></i><i></i><span>{E(p.get("title", "terminal"))}</span></div>
<div class="wel">✻ {E(p.get("welcome", "Welcome"))}</div><pre>&gt; <span id="{sid}-tx"></span><em></em></pre></div>
<div class="key" id="{sid}-k">return ↵</div></div>'''

def k_chips(sid, a, b, p, W, dark):
    items = p['items']
    ats = p.get('at')
    rows = ''.join(f'<div class="chip" id="{sid}-c{i}"><span>{E(t)}</span><div class="ck"><b id="{sid}-k{i}">{CHECK}</b></div></div>' for i, t in enumerate(items))
    X(f'tl.set("#{sid}-st",{{rotationX:24,rotationZ:-9,rotationY:-6,transformPerspective:1600}},0);')
    X(f'tl.fromTo("#{sid}-st",{{rotationZ:-9}},{{rotationZ:-5,duration:{b - a:.2f},ease:"sine.inOut",immediateRender:false}},{a:.3f});')
    for i in range(len(items)):
        t = W(ats[i]) - .05 if ats else a + .3 + i * .12
        inn(f'#{sid}-c{i}', t, .4, 'opacity:0,y:-160,filter:"blur(12px)"', 'opacity:1,y:0,filter:"blur(0px)"', 'expo.out')
        S(t, 'place.wav', -22)
    tk = W(p['check']) if 'check' in p else b - .9
    for i in range(len(items)):
        pop(f'#{sid}-k{i}', tk + i * .08, .25)
    S(tk, 'ding.wav', -20)
    return f'''<div class="stg">{chrome(sid, p.get("step"), a, dark)}<div class="chips" id="{sid}-st">{rows}</div></div>'''

def k_folder(sid, a, b, p, W, dark):
    items = p.get('items', [])
    n = len(items)
    xs = [540 - (n - 1) * 125 + i * 250 for i in range(n)]
    its = ''
    for i, (it, x) in enumerate(zip(items, xs)):
        rot = (-8, 4, -3, 7)[i % 4]
        its += f'<div class="item" id="{sid}-i{i}" style="left:{x - 105}px;top:560px"><div class="ic">{E(it.get("ic", "▶"))}</div><div class="tx">{E(it["tx"])}</div></div>'
        X(f'tl.set("#{sid}-i{i}",{{rotation:{rot}}},0);')
        t = W(it['at']) - .05 if 'at' in it else a + .35 + i * .1
        inn(f'#{sid}-i{i}', t, .38, 'opacity:0,y:-120,scale:.8,filter:"blur(10px)"', 'opacity:1,y:0,scale:1,filter:"blur(0px)"', 'back.out(1.3)')
        S(t, 'paper.wav', -22)
    tf = W(p['fold']) - .1 if 'fold' in p else a + .2
    whip(f'#{sid}-f', tf, 120)
    td = W(p['drop']) if 'drop' in p else b - 1.0
    for i, x in enumerate(xs):
        X(f'tl.to("#{sid}-i{i}",{{x:{540 - x},y:440,scale:.35,rotation:0,opacity:0,duration:.34,ease:"power2.in"}},{td + i * .06:.3f});')
    pulse(f'#{sid}-f', td + .3 + n * .06, 1.08)
    pop(f'#{sid}-ok', td + .4 + n * .06, .3)
    S(td + .35, 'place.wav', -18); S(td + .45 + n * .06, 'ding.wav', -20)
    return f'''<div class="stg">{chrome(sid, p.get("step"), a, dark)}{its}
<div class="fold" id="{sid}-f" style="left:390px;top:1010px"><div class="tab"></div><div class="bd">{E(p["label"])}</div><div class="badge"><div class="ok" id="{sid}-ok">{CHECK}</div></div></div></div>'''

def k_dialog(sid, a, b, p, W, dark):
    tc = W(p.get('click', 3))
    whip(f'#{sid}-f', a + .2, 80)
    whip(f'#{sid}-d', W(p.get('ask', 0)) if 'ask' in p else a + .6, 110)
    X(f'tl.to("#{sid}-yes",{{scale:.92,duration:.08,yoyo:true,repeat:1}},{tc:.3f});')
    X(f'tl.to("#{sid}-lk",{{scale:0,opacity:0,duration:.18,ease:"power2.in"}},{tc + .15:.3f});')
    pop(f'#{sid}-ok', tc + .3, .32)
    X(f'tl.to("#{sid}-d",{{y:60,opacity:0,filter:"blur(10px)",duration:.28,ease:"power2.in"}},{tc + .5:.3f});')
    X(f'tl.to("#{sid}-f",{{y:220,scale:1.25,duration:.45,ease:"power3.inOut"}},{tc + .55:.3f});')
    X(f'tl.to("#{sid}-cur",{{opacity:0,duration:.15}},{tc + .5:.3f});')
    S(tc + .3, 'ding.wav', -20)
    return f'''<div class="stg">{chrome(sid, p.get("step"), a, dark)}
<div class="fold" id="{sid}-f" style="left:390px;top:560px"><div class="tab"></div><div class="bd">{E(p["label"])}</div>
<div class="badge"><div class="lock" id="{sid}-lk">{LOCK}</div></div><div class="badge"><div class="ok" id="{sid}-ok">{CHECK}</div></div></div>
<div class="dlg" id="{sid}-d">{appic()}<h3>{p["title"]}</h3><p>{E(p.get("body", ""))}</p>
<div class="btns"><div class="no">{E(p.get("deny", "رفض"))}</div><div class="yes" id="{sid}-yes">{E(p.get("allow", "سماح"))}</div></div></div>
{cursor_to(sid, tc, 960, 1460, 720, 1235)}</div>'''

def k_trail(sid, a, b, p, W, dark):
    labels = p['labels']; n = len(labels)
    P0, P1, P2, P3 = (120, 1470), (420, 1420), (300, 900), (880, 640)
    def bez(t):
        u = 1 - t
        return tuple(u**3 * P0[k] + 3 * u * u * t * P1[k] + 3 * u * t * t * P2[k] + t**3 * P3[k] for k in (0, 1))
    tl_ = ''
    t0, t1 = a + .3, b - .5
    for i, lb in enumerate(labels):
        tt = (i + 1) / (n + .6)
        x, y = bez(tt)
        tl_ += f'<div class="tl" id="{sid}-l{i}" style="left:{x + 40:.0f}px;top:{y - 30:.0f}px">{E(lb)}</div>'
        at = W(p['at'][i]) if 'at' in p else t0 + (t1 - t0) * tt
        pop(f'#{sid}-l{i}', at, .3)
        S(at, 'light.wav', -24)
    X(f'''const {sid}B=[{P0[0]},{P0[1]},{P1[0]},{P1[1]},{P2[0]},{P2[1]},{P3[0]},{P3[1]}];const {sid}Q={{v:0}};
function {sid}U(){{const t={sid}Q.v,b={sid}B,L=(p,q,s)=>[p[0]+(q[0]-p[0])*s,p[1]+(q[1]-p[1])*s];
const A=[b[0],b[1]],B1=[b[2],b[3]],C=[b[4],b[5]],D=[b[6],b[7]];const ab=L(A,B1,t),bc=L(B1,C,t),cd=L(C,D,t),abc=L(ab,bc,t),bcd=L(bc,cd,t),P=L(abc,bcd,t);
document.getElementById("{sid}-pa").setAttribute("d",`M${{A[0]}} ${{A[1]}} C${{ab[0]}} ${{ab[1]}} ${{abc[0]}} ${{abc[1]}} ${{P[0]}} ${{P[1]}}`);
const d=document.getElementById("{sid}-dt");d.style.left=P[0]+"px";d.style.top=P[1]+"px";}}
tl.fromTo({sid}Q,{{v:0.001}},{{v:1,duration:{t1 - t0:.2f},ease:"power1.inOut",immediateRender:false,onUpdate:{sid}U}},{t0:.3f});
tl.set({sid}Q,{{v:0.001,onComplete:{sid}U}},0);''')
    inn(f'#{sid}-dt', a + .05, .3, 'opacity:0,scale:.2', 'opacity:1,scale:1')
    return f'''<div class="stg"><svg id="tr-svg" viewBox="0 0 1080 1920"><defs><linearGradient id="{sid}-gr" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#FFB070" stop-opacity="0"/><stop offset="1" stop-color="#FFE3CC"/></linearGradient></defs>
<path id="{sid}-pa" d="M{P0[0]} {P0[1]}" fill="none" stroke="url(#{sid}-gr)" stroke-width="7" stroke-linecap="round"/></svg>
<div class="dot" id="{sid}-dt" style="left:{P0[0]}px;top:{P0[1]}px"></div>{tl_}</div>'''

def k_hero(sid, a, b, p, W, dark):
    ky, wy = p.get('y', 640), p.get('y', 640) + 90
    out = ''
    if p.get('kicker'):
        out += f'<div class="hk" id="{sid}-k" style="top:{ky}px">{p["kicker"]}</div>'
        inn(f'#{sid}-k', W(p.get('kat', 0)) - .05, .3, 'opacity:0,y:30,filter:"blur(8px)"', 'opacity:1,y:0,filter:"blur(0px)"')
    out += f'<div class="hw" id="{sid}-w" style="top:{wy}px;font-size:{p.get("size", 290)}px">{p["word"]}</div>'
    tw = W(p.get('at', 0)) - .08
    inn(f'#{sid}-w', tw, .42, 'opacity:0,scale:1.6,filter:"blur(24px)"', 'opacity:1,scale:1,filter:"blur(0px)"', 'expo.out')
    if 'fill' in p:
        X(f'tl.to("#{sid}-w",{{color:"#F26A0C",duration:.3}},{W(p["fill"]):.3f});')
    if p.get('beam'):
        out += f'<div id="{sid}-bm" style="position:absolute;left:520px;top:0;width:40px;height:640px;background:linear-gradient(180deg,rgba(255,200,150,0),#FFB070 70%,#fff);clip-path:polygon(0 0,100% 0,55% 100%,45% 100%);filter:drop-shadow(0 0 24px #FF8A30)"></div>'
        X(f'tl.set("#{sid}-bm",{{scaleY:0,transformOrigin:"50% 0%"}},0);')
        X(f'tl.to("#{sid}-bm",{{scaleY:1,duration:.4,ease:"expo.out"}},{a + .05:.3f});')
        X(f'tl.to("#{sid}-bm",{{opacity:0,duration:.3}},{tw:.3f});')
    S(tw + .05, 'num.wav', -16)
    return f'<div class="stg">{chrome(sid, p.get("step"), a, dark)}{out}</div>'

def k_statement(sid, a, b, p, W, dark):
    out = f'<div style="position:absolute;left:425px;top:{p.get("iy", 580)}px">{appic(sid=f"{sid}-ic")}</div>'
    out += f'<div style="position:absolute;left:575px;top:{p.get("iy", 580) - 20}px"><div class="ok" id="{sid}-ok">{CHECK}</div></div>'
    out += f'<div class="hs" id="{sid}-t" style="top:{p.get("ty", 900)}px">{p["text"]}</div>'
    inn(f'#{sid}-ic', a + .15, .45, 'opacity:0,scale:.4,filter:"blur(10px)"', 'opacity:1,scale:1,filter:"blur(0px)"', 'back.out(1.5)')
    X(f'tl.fromTo("#{sid}-ic",{{boxShadow:"0 0 0 0px rgba(242,106,12,.35)"}},{{boxShadow:"0 0 0 60px rgba(242,106,12,0)",duration:.9,ease:"power2.out",immediateRender:false}},{a + .4:.3f});')
    pop(f'#{sid}-ok', W(p.get('ok', 1)), .3)
    whip(f'#{sid}-t', W(p.get('at', 1)) - .05, 70)
    S(W(p.get('ok', 1)), 'ding.wav', -20)
    return f'<div class="stg">{chrome(sid, p.get("step"), a, dark)}{out}</div>'

def k_timer(sid, a, b, p, W, dark):
    N = p.get('to', 30); ts = W(p.get('at', 0)); dd = p.get('dur', 1.6)
    whip(f'#{sid}-r', a + .1, 60)
    X(f'tl.set("#{sid}-arc",{{strokeDasharray:1257,strokeDashoffset:1257}},0);')
    X(f'tl.to("#{sid}-arc",{{strokeDashoffset:0,duration:{dd},ease:"power2.inOut"}},{ts:.3f});')
    X(f'const {sid}C={{v:0}};tl.fromTo({sid}C,{{v:0}},{{v:{N},duration:{dd},ease:"power2.inOut",immediateRender:false,onUpdate:()=>{{document.getElementById("{sid}-n").textContent=Math.round({sid}C.v)}}}},{ts:.3f});')
    pulse(f'#{sid}-r', ts + dd, 1.06)
    if p.get('note'): pop(f'#{sid}-no', ts + .2, .3)
    S(ts, 'tick.wav', -20); S(ts + dd, 'ding.wav', -18)
    nd = len(str(N)); tm_fs = f' style="font-size:{190 if nd <= 3 else 140 if nd == 4 else 110}px;top:{700 if nd <= 3 else 725 if nd == 4 else 745}px"' if nd > 3 else ''
    return f'''<div class="stg"><div id="{sid}-r" style="position:absolute;inset:0"><svg id="tm-svg" viewBox="0 0 500 500"><circle cx="250" cy="250" r="200" fill="none" stroke="rgba(255,255,255,.1)" stroke-width="22"/>
<circle id="{sid}-arc" cx="250" cy="250" r="200" fill="none" stroke="#F26A0C" stroke-width="22" stroke-linecap="round" transform="rotate(-90 250 250)" style="filter:drop-shadow(0 0 18px #FF7A20)"/></svg>
<div id="tm-n"{tm_fs}><span id="{sid}-n">0</span></div><div id="tm-u">{E(p.get("unit", "دقيقة"))}</div></div>
{f'<div id="{sid}-no"><div id="tm-note">{p["note"]}</div></div>' if p.get("note") else ""}</div>'''

def k_dm(sid, a, b, p, W, dark):
    bubs = ''.join(f'<div class="bub" id="{sid}-b{i}"><small>{E(x.get("sm", ""))}</small>{E(x["tx"])}</div>' for i, x in enumerate(p['items']))
    whip(f'#{sid}-c', a + .15, 100)
    for i, x in enumerate(p['items']):
        t = W(x['at']) - .05 if 'at' in x else a + .5 + i * .3
        inn(f'#{sid}-b{i}', t, .34, 'opacity:0,y:40,scale:.85', 'opacity:1,y:0,scale:1', 'back.out(1.5)')
        S(t, 'place.wav', -20)
    ts = W(p['send']) if 'send' in p else b - 1.0
    inn(f'#{sid}-pl', ts - .3, .2, 'opacity:0,scale:.6', 'opacity:1,scale:1')
    X(f'tl.to("#{sid}-pl",{{x:700,y:-620,rotation:-12,opacity:0,duration:.55,ease:"power2.in"}},{ts:.3f});')
    inn(f'#{sid}-s', ts + .4, .25, 'opacity:0,y:10', 'opacity:1,y:0')
    S(ts, 'send.wav', -16)
    return f'''<div class="stg"><div class="dm" id="{sid}-c"><div class="hd"><i></i>{E(p.get("title", "رسالة خاصة"))}</div>{bubs}
<div class="sent" id="{sid}-s">تم الإرسال ✓✓</div></div><div class="plane" id="{sid}-pl">{PLANE}</div></div>'''

def k_cta(sid, a, b, p, W, dark):
    # mode "comment": «اكتب» + keyword typed into a comment box   (keyword, at, fill, kicker)
    # mode "bio":     kicker + big boxed word                       (kicker, word, at)
    # mode "follow":  «تابعني» + the handle from spec               (kicker, at)
    mode = p.get('mode', 'comment')
    if mode == 'comment':
        kw = p['keyword']
        inn(f'#{sid}-k', a + .05, .3, 'opacity:0,y:30', 'opacity:1,y:0')
        inn(f'#{sid}-w', W(p.get('at', 1)) - .08, .42, 'opacity:0,scale:1.5,filter:"blur(22px)"', 'opacity:1,scale:1,filter:"blur(0px)"', 'expo.out')
        X(f'tl.to("#{sid}-w",{{color:"#F26A0C",duration:.35}},{W(p.get("fill", 2)):.3f});')
        whip(f'#{sid}-in', a + .25, 60)
        inn(f'#{sid}-tx', W(p.get('at', 1)) + .25, .2, 'opacity:0', 'opacity:1')
        pulse(f'#{sid}-sn', W(p.get('fill', 2)) + .2, 1.18)
        S(W(p.get('at', 1)), 'typing.wav', -22); S(W(p.get('fill', 2)) + .2, 'ding.wav', -16)
        return f'''<div class="stg"><div class="hk" id="{sid}-k" style="top:560px">{E(p.get("kicker", "اكتب"))}</div>
<div class="hw" id="{sid}-w" style="top:640px">{E(kw)}</div>
<div class="inp" id="{sid}-in"><div class="snd" id="{sid}-sn">{SEND}</div><div class="tx"><span id="{sid}-tx">{E(kw)}</span><span class="car"></span></div></div></div>'''
    word = (HANDLE or p.get('word', 'للمزيد')) if mode == 'follow' else p.get('word', 'في البايو')
    kick = p.get('kicker', 'تابعني' if mode == 'follow' else 'الرابط')
    inn(f'#{sid}-k', a + .05, .3, 'opacity:0,y:30', 'opacity:1,y:0')
    inn(f'#{sid}-w', W(p.get('at', 1)) - .08, .42, 'opacity:0,scale:1.4,filter:"blur(20px)"', 'opacity:1,scale:1,filter:"blur(0px)"', 'expo.out')
    S(W(p.get('at', 1)), 'ding.wav', -16)
    fs = 150 if mode == 'bio' else 110
    return f'''<div class="stg"><div class="hk" id="{sid}-k" style="top:600px">{E(kick)}</div>
<div class="hs" id="{sid}-w" style="top:720px;font-size:{fs}px"><span class="box{" ltr" if mode == "follow" and HANDLE else ""}">{E(word)}</span></div></div>'''

KINDS = {k[2:]: f for k, f in globals().items() if k.startswith('k_')}

# ---------------------------------------------------------------- scenes
starts = [0.0] + [B[bt['id']]['a'] - .12 for bt in beats[1:]]
cur_dark = None
for i, bt in enumerate(beats):
    sid = f's{i}'
    a = starts[i]
    nxt = starts[i + 1] if i + 1 < len(beats) else DUR
    b = min(DUR, nxt + (.18 if i + 1 < len(beats) else 0))
    ws = B[bt['id']]['words']
    W = (lambda ws: lambda k: ws[k]['a'] if k >= 0 else ws[-1]['a'])(ws)
    dark = bt.get('theme', 'light') == 'dark'
    sc = dict(bt['scene']); kind = sc.pop('kind')
    if 'step' in bt: sc['step'] = bt['step']
    inner = KINDS[kind](sid, a, b, sc, W, dark)
    H.append(f'<div id="{sid}" class="clip{" dkS" if dark else ""}" data-start="{a:.2f}" data-duration="{b - a:.2f}" style="z-index:{10 + i}">{inner}</div>')
    if dark != cur_dark:
        X(f'tl.to("#bgD",{{opacity:{1 if dark else 0},duration:{.01 if i == 0 else .4},ease:"power2.inOut"}},{max(0, a - .05):.3f});')
        cur_dark = dark
    if i + 1 < len(beats):   # soft exit: scale up + blur (no hard cut anywhere)
        X(f'tl.to("#{sid} > .stg",{{opacity:0,scale:1.07,filter:"blur(14px)",duration:.22,ease:"power2.in"}},{b - .22:.3f});')

# ---------------------------------------------------------------- captions (karaoke, word by word)
items = []
for bt in beats:
    if bt.get('cap') is False: continue
    ws = B[bt['id']]['words']; j = 0; cur = []
    dk = bt.get('theme') == 'dark'
    for tk in tokens(say_of(bt)) + ['|']:
        if tk == '|':
            if cur: items.append((cur, dk)); cur = []
            continue
        w, acc, n = tk
        cur.append((w, acc, ws[j]['a'], ws[j + n - 1]['b'])); j += n
    assert j == len(ws), (bt['id'], j, len(ws))
caps = []
for n, (ch, dk) in enumerate(items):
    st = max(0, ch[0][2] - .08)
    en = items[n + 1][0][0][2] - .08 if n + 1 < len(items) else DUR
    en = min(en, ch[-1][3] + .7)
    sp = ''.join(f'<span class="cw{" k" if acc else ""}{" ltr" if w.isascii() else ""}" id="cw{n}_{k}">{E(w)}</span> ' for k, (w, acc, a_, b_) in enumerate(ch))
    caps.append(f'<div class="cap clip{" dk" if dk else ""}" id="cap{n}" data-start="{st:.2f}" data-duration="{en - st:.2f}"><div class="capin" id="ci{n}">{sp}</div></div>')
    X(f'tl.fromTo("#ci{n}",{{opacity:0,y:16,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.16,ease:"power3.out",immediateRender:false}},{st:.3f});')
    for k, (w, acc, a_, b_) in enumerate(ch):
        X(f'tl.to("#cw{n}_{k}",{{opacity:1,duration:.1}},{a_:.3f});')
H.append(f'<div id="caps" style="position:absolute;inset:0;z-index:90">{"".join(caps)}</div>')

js.insert(0, f'tl.fromTo("#glowL",{{x:-120,y:0}},{{x:140,y:-80,duration:{DUR},ease:"sine.inOut"}},0);'
             f'tl.fromTo("#glowD",{{x:0,y:0}},{{x:260,y:180,duration:{DUR},ease:"sine.inOut"}},0);')

FONT = SPEC.get('font', 'Alexandria')
FONTS = {'Alexandria': 'Alexandria.ttf', 'Cairo': 'Cairo.ttf'}
FONTCSS = f'@font-face {{ font-family:"Main"; src:url("assets/fonts/{FONTS.get(FONT, "Alexandria.ttf")}"); font-weight:100 1000; }}'
page = f'''<!doctype html>
<html lang="ar" dir="rtl" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
{FONTCSS}
{open('style.css', encoding='utf8').read()}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
  <div id="bg"><div id="bgL"><div id="glowL"></div></div><div id="bgD"><div id="glowD"></div><div id="hz" data-layout-allow-overflow></div></div></div>
  {chr(10).join(H)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
</script>
</body>
</html>'''
# ---------------------------------------------------------------- palette (any color, same motion)
# spec.json  "palette": {"acc": "#2F80ED"}            → every warm tone rotates to that hue (light bg, dark bg, glows, path…)
#            "palette": {"acc": "#2F80ED", "sat": 0.8} → also scale saturation (0.6 = calmer, 1.2 = punchier)
# Neutrals (white/gray) and the mac window dots stay as they are. No palette → the original orange look.
import re, colorsys
PAL = SPEC.get('palette') or {}
if PAL.get('acc'):
    def _hls(r, g, b): return colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    a = PAL['acc'].lstrip('#')
    th, tl_, ts = _hls(*(int(a[i:i + 2], 16) for i in (0, 2, 4)))
    sh = th - _hls(0xF2, 0x6A, 0x0C)[0]
    SK = PAL.get('sat', 1.0)
    KEEP = {'FF5F57', 'FEBC2E', '28C840'}
    def shift(r, g, b):
        h, l, s = _hls(r, g, b)
        if s < 0.12 or l > 0.97 or l < 0.03: return r, g, b
        r2, g2, b2 = colorsys.hls_to_rgb((h + sh) % 1, l, min(1, s * SK))
        return round(r2 * 255), round(g2 * 255), round(b2 * 255)
    def hexsub(m):
        x = m.group(1)
        if len(x) == 3: x = ''.join(c * 2 for c in x)
        if x.upper() in KEEP: return m.group(0)
        return '#%02X%02X%02X' % shift(*(int(x[i:i + 2], 16) for i in (0, 2, 4)))
    page = re.sub(r'#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b(?![0-9A-Fa-f])', hexsub, page)
    page = re.sub(r'rgba?\((\d+),\s*(\d+),\s*(\d+)',
                  lambda m: m.group(0).split('(')[0] + '(%d,%d,%d' % shift(*map(int, m.groups())), page)
open('index.html', 'w', encoding='utf8').write(page)
json.dump(dict(dur=DUR, sfx=sorted(sfx)), open('sfx.json', 'w', encoding='utf8'), indent=1)
print('DUR', DUR, 'scenes', len(beats), 'caps', len(items), 'sfx', len(sfx), '(reading pace, no voice)' if SYN else '(voice timing)')
