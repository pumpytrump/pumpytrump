"""Folge 1. Each shot builds its set and returns update(T), T = absolute seconds."""
import json
from sets import *
C = json.load(open(os.path.join(HERE, '../folge1/cues.json')))
ORDER = ['kuss', 'kostuem', 'fallen', 'fangen', 'panik', 'saison', 'zeichnung', 'torben', 'verzerrer', 'stimmbruch', 'ameisen', 'foto', 'friseur', 'dreck', 'knuddel', 'flur', 'batterie', 'kopf', 'innen', 'werwar', 'splitL', 'splitR']
FROM = dict(kuss='start', kostuem='typ', fallen='wochen', fangen='fing', panik='heute', saison='ende', zeichnung='prinz', torben='torben', verzerrer='stimme', stimmbruch='hihi', ameisen='ameisen', foto='eltern', friseur='friseur', dreck='dreck', knuddel='knuddel', flur='grosser', batterie='batterie', kopf='woerter', innen='sekunde', werwar='werwar', splitL='tuer', splitR='tuer')
def span(n):
    i = ORDER.index(n); a = C[FROM[n]]
    return a, (C['fin'] if i >= len(ORDER)-2 else C[FROM[ORDER[i+1]]])
def talk(T, a, b): return 0 if T < a or T > b else .12+.55*abs(math.sin((T-a)*13))*(.6+.4*math.sin((T-a)*31))
def blink(T, o=0): x = (T+o) % 2.7; return max(0, 1-abs(x-.1)/.1) if x < .2 else 0
MI = dict(skinc='#b9764f', hair='#1d1420'); TO = dict(skinc='#f0bd9d', hair='#c4561f')
def cheerers(n):
    P = [('#f0c4a4', '#d9ad52'), ('#6b412b', '#17100e'), ('#e9b08c', '#a34a20'), ('#d8a07a', '#20140f'), ('#f0c4a4', '#5a3420')]
    out = []
    for k in range(n):
        h = Human('extra', *P[k % 5]); out.append(h)
        for a in h.arms: pom(a.h.e, k)
    return out
def pom(e, k=0):
    random.seed(k); b = empty(e, (0, 0, .09))
    for i in range(46):
        d = V((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized(); rod((0, 0, 0), d*random.uniform(.11, .15), .008, mat(YE if i % 3 else '#fff0a8', .4), b, .005, 5)

def kuss(a, b):
    bob = arena(); f = Frog(); m = Human('mila', **MI); c = Cam()
    def u(T):
        t = T-a; bob(T); k = ease(t, 0, .55); s = math.sin(t*3)*.02
        f.pose((.24, 0, 0), -.95, lh=(-.22, -.44, 1.02), rh=(.2, -.46, 1.02), head=(.10*k, .05*math.sin(t*2.4), .12), lhint=(-1, -.2, -.3), rhint=(1, -.2, -.3))
        z = lerp(.02, .42, k)+s; x = lerp(-.95, -.24, k)
        m.pose((x, -.18, z), 1.25, lean=(0, 0), lh=(-.10, -.52, 1.36), rh=(.13, -.50, 1.30), lf=(-.1, .30*k+.05, .32*k+.04), rf=(.1, .12*k, .14*k+.04), head=(-.05*k, .14*k, -.75*k), blink=k*.9, smile=.8, mouth=.12, brow=.7, lknee=(0, -1, -.2))
        z = ease(t, 0, b-a); c.set((-.25+.35*z, lerp(-4.7, -3.75, z), 1.25), (-.02, 0, 1.18), 36)
    return u
def kostuem(a, b):
    corridor(); t0 = Human('torben', **TO); c = Cam(); E = empty(None, (.42, .25, 0)); silhouette(E); n0 = set(E.children); stilts(E); ST = [o for o in E.children if o not in n0]
    for i in (-1, 1): rod((i*.36, .02, 1.22), (i*.52, .0, .72), .1, plush(), E, .085); ball(.09, plush(), E, (i*.53, 0, .66))
    hg = empty(E, (.4, 0, 0)); f = Frog(hg); f.root.scale = (1, .55, 1); f.pose((-.4, -.08, 0), 0)
    sh = empty(hg, (-.4, .07, 0)); sh.rotation_euler = (0, 0, math.pi); silhouette(sh)
    for z in (.95, 1.2): box((.09, .05, .08), mat('#e2b13c', .3, metal=.8), E, (.41, -.05, z))
    so, st = C['typ'], C['stelzen']; inner = [q for o in E.children if o != hg for q in [o]+list(o.children_recursive)]+list(sh.children_recursive); tk = list(t0.root.children_recursive)
    def u(T):
        o = ease(T, so+.35, so+.95)*(1-ease(T, b-.55, b-.15)); hg.rotation_euler = (0, 0, 2.35*o*-1 if False else o*1.9)
        for q in inner: q.hide_render = o < .06
        for q in ST: q.hide_render = o < .12  # sonst schauen die Stelzen kurz durchs Froschbein
        for q in tk: q.hide_render = T > b-.5 and o < .30
        j = ease(T, st+.1, st+.6); x = lerp(-.62, .42, j); z = .27*j+math.sin(j*math.pi)*.3; y = lerp(-.12, .10, j)
        w = pop(T, so+.1)*(1-j); t0.pose((x, y, z), 0, lh=lerp((-.21, -.05, .76), (-.32, -.1, 1.45), w), ldir=(0, 0, 1) if w > .5 else None, brow=.4, browtilt=.3, blink=blink(T), mouth=.05, smile=.4*w, lf=(-.17*j-.085*(1-j), 0, .04), rf=(.17*j+.085*(1-j), 0, .04), head=(0, .08*math.sin(T*5)*(1-j), 0))
        q = ease(T, a, b); c.set((.12, lerp(-4.5, -4.1, q), 1.25), (.16, .3, 1.12), 36)
    return u
def fallen(a, b):
    bob = arena(); c = Cam(); g = cheerers(6); m = Human('mila', **MI); f = Frog()
    for q in m.arms: pom(q.h.e, 9)
    def u(T):
        t = T-a; bob(T); sw = math.sin(t*9)*.02*ease(t, 0, 1)
        for i, (x, z) in enumerate(((-.62, 0), (0, 0), (.62, 0), (-.32, .62), (.32, .62))):
            g[i].pose((x-.45+sw*(1+z*2), .35, z-.38), 0, lh=(-.25, -.42, .45), rh=(.25, -.42, .45), lean=(.0, 0), lf=(-.12, .42, .42), rf=(.12, .42, .42), lknee=(0, -1, -.6), rknee=(0, -1, -.6), brow=.8, mouth=.3, smile=.5, head=(-.1, 0, 0))
        g[5].pose((3, 4, -3), 0)
        d = ease(t, (b-a)*.55, (b-a)*1.02); x = lerp(-.45, .22, d); z = lerp(.98, 1.0, d)+math.sin(d*math.pi)*.35
        m.pose((x+sw*4, .1-.85*ease(d, 0, .6), z-.12*d), 0, lean=(0, 1.35*d), lh=(-.42, -.1, 1.62-.2*d), rh=(.42, -.1, 1.62), ldir=(-.3, 0, 1), rdir=(.3, 0, 1), mouth=.25+.75*ease(t, (b-a)*.5, (b-a)*.6), smile=.6*(1-d), brow=1)
        f.pose((1.12, .1, 0), -.35, lh=lerp((-.46, -.1, .72), (-.35, -.55, .92), d), rh=lerp((.46, -.1, .72), (.3, -.58, .92), d)); c.set((.2, -5.6, 1.5), (.18, 0, 1.38), 36)
    return u
def fangen(a, b):
    bob = arena(); c = Cam(); g = cheerers(3); m = Human('mila', **MI); f = Frog()
    def u(T):
        t = T-a; bob(T); k = pop(t, 0, .35); y = -.12*(1-k)
        f.pose((0, .1, 0), 0, lh=(-.36, -.62, .80+y), rh=(.34, -.62, .84+y), head=(.12, .05*math.sin(t*4), .15), lhint=(-1, 0, -.4), rhint=(1, 0, -.4))
        m.pose((-.98, -.50, .92+y), 0, lean=(0, 1.38), lh=(-.12, .30, 1.42), rh=(.10, .34, 1.35), lf=(-.05, -.1, .12), rf=(.12, -.25, .3), head=(-.1, -.5, -.35), look=(.3, .3), brow=.9, smile=.9, mouth=.2, blink=blink(T))
        for i, (x, yy) in enumerate(((-.85, .7), (.85, .75), (.35, 1.25))): g[i].pose((x, yy, .1*abs(math.sin(t*8+i))), -x*.2, lh=(-.32, -.1, 1.6), rh=(.32, -.1, 1.6), ldir=(-.2, 0, 1), rdir=(.2, 0, 1), mouth=.6, smile=.8, brow=1)
        q = ease(t, 0, b-a); c.set((.1, lerp(-3.3, -2.9, q), 1.45), (.05, 0, 1.3), 36)
    return u
def panik(a, b):
    bob = arena(False); c = Cam(); f = Frog(); t0 = Human('torben', **TO); hd = Hand(empty(), skin(MI['skinc']), 1.9, mat(YE, .3)); arm = caps(.05, .045, .7, cloth('#6b2fb3'), None)
    for o in t0.root.children: 
        if o != t0.head: 
            for q in [o]+list(o.children_recursive): q.hide_render = True
    sw = [ball(.008, mat('#cfeaff', .05), t0.head, nu=10) for _ in range(6)]
    def u(T):
        t = T-a; bob(T); p = C['panik']; k = ease(t, .25, p-a-.1)*(1-.55*ease(T, b-.25, b)); sh = .006*math.sin(T*55)*ease(T, p-.1, p)
        f.pose((sh, 0, 0), 0); f.head.location = (sh, .05*k, 1.36+.25*k); f.head.rotation_euler = (-.22*k, 0, 0)
        lx = math.sin(T*7)*.5 if T > p-.2 else 0; w = ease(k, .1, .8); t0.pose((sh, lerp(0, -.085, w), lerp(.055, -.09, w)), 0, look=(lx, .1), brow=1.2, browtilt=.35, blink=0 if T > p-.4 else .3, mouth=.2)
        for q in t0.eyes: q[1].rotation_euler = (-1.0*ease(T, p-.4, p), 0, 0)
        for i, d in enumerate(sw): s = (T*.7+i*.37) % 1; d.location = ((-1)**i*(.03+.018*i), -.146, .30-.12*s); g = sanft(s); d.scale = (g, .6*g, 1.5*g)
        h = V((-.33, -.30, 1.42+.25*k)); aim(arm, (-.62, -.55, .8+.25*k), h); hd.set(h, (.5, .15, 1), .5, .4)
        q = ease(t, 0, b-a); c.set((.0, lerp(-2.2, -1.65, q), 1.42), (0, 0, lerp(1.6, 1.53, q)), 40)
    u.vorne = lambda T: (f.head, t0.head) if T > a+.5 else None
    u.sw = sw
    return u
def saison(a, b):
    bob = arena(); c = Cam(); f = Frog(); m = Human('mila', **MI); p = C['perfekt']
    S = empty(None, (-1.05, 2.4, 2.75)); box((1.9, .16, 1.35), mat('#2b2436', .5), S); box((2.0, .1, 1.45), mat(YE, .5), S, (0, .05, 0))
    plane(1.8, 1.25, sign([('UNI MOORSTADT', '#ffffff', .6), ('18 TAGE', '#ffd23c', 1.5), ('BIS SAISONENDE', '#ffffff', .55), ('HEIM 31 : 38 GAST', '#ff6a5a', .6)], 1.8, 1.25, '#241c33'), S, (0, -.09, 0))
    for x in (-.8, .8): cyl(.03, 4, mat('#8d8aa0', .4, metal=.6), S, (x, .05, 2.6))
    def u(T):
        bob(T); k = ease(T, p-.1, p+.35); sp = talk(T, a, p-.1)
        f.pose((.38, .1, 0), lerp(-.35, -.1, k), rh=lerp((.12, -.52, 1.0+.03*sp), (.46, -.08, .72), k), head=(.12*sp, .05*math.sin(T*5), -.1))
        j = abs(math.sin((T-p)*9))*.12*ease(T, p, p+.2)
        m.pose((-.55, -.35, j), lerp(2.2, 2.75, k), rh=lerp((.16, -.1, .92), (.34, -.25, 1.72), k), rdir=(.1, -.1, 1) if k > .5 else None, lh=(-.18, -.1, .94) , lhint=(-1, .3, 0), curl=(.3, .1), head=(-.1, .1*math.sin(T*8)*k, -.4+.3*k), mouth=talk(T, p, b), smile=.6)
        c.set(lerp((.1, -3.1, 1.45), (-.1, -5.1, 1.35), k), lerp((0, 0, 1.3), (-.1, .3, 1.6), k), 36)
    return u
def zeichnung(a, b):
    c = Cam(); m = Human('mila', **MI); W = mat('#4a8a86', .9)
    box((6, .1, 4), W, None, (0, 2.2, 1.5)); box((1.7, .1, 1.7), mat('#f0e8d8', .6), None, (-.1, 2.13, 1.9)); box((1.5, .11, 1.5), mat('#8fd0f5', .6, emit=1.3), None, (-.1, 2.12, 1.9)); box((.07, .13, 1.6), mat('#f0e8d8', .6), None, (-.1, 2.1, 1.9)); box((1.6, .15, .07), mat('#f0e8d8', .6), None, (-.1, 2.1, 1.9)); ball(.5, mat('#4d9a45', .9), None, (.35, 2.14, 1.2), (1, .05, .7))
    for x in (-1.05, .85): lathe([(.4, .2), (3, .17)], mat('#c9871f', .9), None, (x, 2.0, 0), sy=.4, ridges=9, amp=.14)
    for k in range(9): mesh([(-.13, 0, 0), (.13, 0, 0), (0, 0, -.26)], [(0, 1, 2)], mat([PU, YE, '#4fae3a'][k % 3], .8), None, (-1.3+k*.33, 1.9, 2.95-.1*math.sin(k/8*3.14)), False)
    box((3, .95, .07), mat('#c07c3f', .45, .2, 4, '#ad6c34', stretch=(.7, 7, 7)), None, (0, .1, .72), bev=.02)
    pad = empty(None, (-.32, .18, .77)); pad.rotation_euler = (-.12, 0, .1); box((.68, .025, .85), mat('#f3ead2', .9), pad, (0, .015, .425)); plane(.67, .84, prince_drawing(), pad, (0, -.002, .425)); box((.75, .14, .03), mat('#a4652f', .5), pad, (0, -.02, 0))
    for k in range(10): mesh(*grid(lambda u, v: (.004*math.cos(v*6.28), (.022+.004*math.cos(v*6.28))*math.cos(u*6.28), (.022)*math.sin(u*6.28)+.004*math.sin(v*6.28)), 14, 6), mat('#d8d6de', .3, metal=.7), pad, (-.29+k*.064, .012, .85))
    ab = box((.05, .008, .04), mat('#e0aa7c', .8), pad, (.17, -.004, .30), bev=.012); ab2 = box((.062, .004, .052), mat('#2a1a16', .8), pad, (.17, -.002, .30), bev=.012)
    pen = empty(); rod((0, 0, -.05), (0, 0, .1), .013, mat('#e8285a', .3), pen); rod((0, 0, -.085), (0, 0, -.05), .004, mat('#222222', .5), pen, .011)
    world('#e6cfa6', .45); light((-1.6, -2.2, 2.6), (0, .1, 1.1), 75, 1.2, '#ffe6c4'); light((.2, 1.8, 2.5), (0, 0, 1.2), 50, 1, '#cfe8ff')
    n = C['bauch']
    def u(T):
        t = T-a; k = ease(T, n+.1, n+1.0); g = pop(T, n+.75, .3); ab.scale = ab2.scale = (max(g, .001),)*3
        d = 1-ease(T, b-.65, b-.35); w = V((-.12+.05*math.sin(T*8)*(1-k)+.0*k, .13, 1.12+.06*math.cos(T*6)*(1-k)-.03*k)); w = V(lerp(w, (.10, -.05, 1.0), 1-d))
        root = V((.42, -.02, .0)); yaw = 1.05; R = Matrix.Rotation(-yaw, 3, 'Z')
        m.pose(root, yaw*-1 if False else -yaw, lh=Matrix.Rotation(yaw, 3, 'Z') @ (w-root)+V((0, 0, 0)), rh=(.12, -.28, .80), curl=(.75, .3), ldir=(-.1, -1, .15), head=(.05, 0, lerp(.0, .75, 1-d)), look=(-.15, -.1), mouth=.12+.1*(1-d), smile=.5+.5*(1-d), brow=.4+.5*(1-d), blink=blink(T, .5))
        pen.location = w+V((-.03, .06, .02)); pen.rotation_euler = (.9, .25, 0)
        q = ease(t, 0, b-a); c.set((lerp(-.03, -.08, q), lerp(-2.05, -1.75, q), 1.42), (-.07+.13*(1-d), .15, 1.22), 34)
    return u
def _flat(n=None, **k):
    s = apartment(**k); return s, Human('torben', **TO), Cam()
def device(e):
    box((.1, .035, .13), mat('#24222b', .4), e, bev=.008); plane(.092, .122, sign([('19,99€', '#ff9a2e', .8), ('ROBOTER', '#ffffff', .55), ('ALIEN', '#ffffff', .55), ('PRINZ  ◄', '#7dff6a', .65), ('AKKU LEER', '#ff4b4b', .8)], .092, .122, '#24222b'), e, (0, -.0185, 0)); cyl(.004, .08, mat('#c9c6d0', .3, metal=.8), e, (.04, 0, .1)); box((.104, .037, .014), mat('#b5b4ba', .4), e, (0, 0, .058), (0, .06, 0), .002)
def torben(a, b):
    s, t0, c = _flat(); w = C['achtzehn']
    def u(T):
        s['upd'](T); t = T-a; j = pop(T, a+.15); t0.pose((.12, .35, 0), .0, head=(0, .06*math.sin(T*2), .25*math.sin(T*1.3)), look=(.2*math.sin(T*1.7), 0), blink=blink(T, .4), brow=.2, browtilt=.3, mouth=.06, lh=(-.2, -.05, .76), rh=lerp((.2, -.05, .76), (.32, -.12, 1.35+.03*math.sin(T*14)), ease(T, b-1.6, b-1.2)), rdir=(0, 0, 1) if T > b-1.4 else None)
        k = ease(T, a, a+.5); q = ease(T, w, b); c.set(lerp(lerp((0, -1.6, 1.3), (-.25, -3.2, 1.45), k), (.25, -2.3, 1.25), q), lerp((-.15, .7, 1.15), (.1, .4, 1.15), q), lerp(28, 34, q))
    return u
def verzerrer(a, b):
    s, t0, c = _flat(); e = empty(); device(e); X = empty(); y = C['sechs']; h = C['schoen']
    box((.24, .09, .27), mat('#f2662a', .5), X); plane(.23, .26, sign([('STIMM-', '#ffe14a', 1), ('VERZERRER', '#ffe14a', 1), ('AB 6 JAHREN', '#ffffff', .8)], .23, .26, '#e2431f'), X, (0, -.047, 0))
    def u(T):
        s['upd'](T); k = ease(T, h-.45, h-.05); tk = talk(T, h, b-.05); hx = V((-.14, -.35, 1.12)); mx = V((-.075, -.27, 1.40)); p = lerp(hx, mx, k); q = lerp((.18, -.33, 1.13), (.27, -.18, .86), k); root = V((.12, .25, 0))
        t0.pose(root, 0, lh=V(p)+V((-.05, .04, -.05)), rh=V(q)+V((.10, .04, -.06)), ldir=(.35, -.1, 1), rdir=(-.6, -.1, 1), curl=(.8, .8), head=(-.05*k, .12*k, .1*k), brow=-.1+1.1*k, browtilt=-.25*k+.2*(1-k), blink=.45*k+blink(T), mouth=tk, smile=.5*k)
        e.location = root+V(p)+V((.02, -.05, .02)); e.rotation_euler = (0, .1, .1); X.location = root+V(q)+V((0, -.05, .02)); X.rotation_euler = (0, -.12+.1*math.sin(T*3), -.1)
        z = ease(T, a, y+.4); c.set(lerp(lerp((.12, -1.6, 1.3), (.12, -1.2, 1.3), z), (.1, -1.75, 1.42), k), lerp((.13, .1, 1.24), (.1, .3, 1.28), k), 36)
    return u
def stimmbruch(a, b):
    s, t0, c = _flat(); e = empty(); device(e); al = C['alter']; kr = C['bruch']
    def u(T):
        s['upd'](T); root = V((.12, .3, 0)); p = V((-.17, -.24, 1.02)); cr = ease(T, kr, kr+.1)*(1-ease(T, kr+.5, kr+.8))
        t0.pose(root, 0, lh=p, rh=(.2, -.05, .76), ldir=(.4, -.1, 1), curl=(.8, .4), mouth=talk(T, a, al-.15)*.7+.6*cr, brow=.9, browtilt=.35, look=(.35*math.sin(T*2.2), -.05), blink=blink(T, .9), head=(.06, .04*math.sin(T*3)+.05*cr*math.sin(T*50), 0))
        e.location = root+p+V((.05, -.05, .06)); q = ease(T, a, b); c.set((-.02, lerp(-2.9, -2.1, q), 1.4), (-.02, .4, lerp(1.12, 1.2, q)), 36)
    return u
def ameisen(a, b):
    s, t0, c = _flat(house=True); g = C['einzug']; S = sofa(s['box']); A = [ant(s['box'], .85) for _ in range(6)]; [setattr(o, 'hide_render', True) for q in s['ants'] for o in q.children_recursive]
    def u(T):
        t0.pose((-.15, .55, 0), -.5, lh=(-.32, -.38, .95), ldir=(-.2, -.8, -.4), curl=(.1, .3), head=(.25, 0, -.35), look=(-.2, -.4), brow=.8, browtilt=.3, blink=blink(T), mouth=.1); s['upd'](T)
        k = ease(T, g-.2, b); S.location = (lerp(.66, .43, k), -.08+.004*math.sin(T*20), .012+.008*abs(math.sin(T*14))); S.scale = (.9,)*3
        for i, q in enumerate(A): q.location = ((.615, .615, .86, 1.09, 1.32, 1.55)[i]+lerp(.23, 0, k), -.08+(-.085, .085, .0, -.05, .02, -.03)[i], .006*abs(math.sin(T*18+i))); q.rotation_euler = (0, 0, -math.pi/2+.12*math.sin(T*16+i*2))
        z = ease(T, g-.75, g-.1); c.set(lerp((.35, -3.0, 1.15), (.25, -1.32, .34), z), lerp((-.45, .3, .85), (-.52, -.45, .17), z), lerp(32, 32, z))
    return u
def foto(a, b):
    s, t0, c = _flat(house=True); n = C['nie']; P = empty(None, (1.02, -.95, 0)); P.rotation_euler = (0, 0, -.75)
    box((.95, .04, 1.5), mat('#cfe6f0', .8), P, (0, .3, .75)); box((.95, .7, .02), mat('#e8c89a', .4), P, (0, 0, .012)); box((.26, .02, .32), mat('#b5753a', .5), P, (-.15, .27, 1.12)); plane(.2, .26, mat('#f2a93c', .7), P, (-.15, .255, 1.12)); cyl(.13, .02, mat('#9a5c30', .5), P, (.2, .08, .42)); cyl(.015, .4, mat('#9a5c30', .5), P, (.2, .08, .21))
    lathe([(0, .11), (.13, .07)], mat('#fff1cf', .7, emit=2), P, (.2, .08, .60)); cyl(.03, .16, mat('#2a9d94', .3), P, (.2, .08, .51)); lathe([(0, .05), (.12, .07)], mat('#f4f1ea', .5), P, (-.3, .08, .02))
    for k in range(7): q = k*2.4; tube([(-.3, .08, .1), (-.3+.04*math.cos(q), .08+.04*math.sin(q), .3), (-.3+.09*math.cos(q), .08+.09*math.sin(q), .42)], [.012, .025, .003], mat('#3f9a3c', .5), P, 8)
    ph = empty(); box((.085, .012, .165), mat('#15131a', .3), ph, bev=.006)
    def sc(d, im):
        d.rectangle([0, 0, 500, 1000], fill='#1d1b26'); d.rectangle([0, 0, 500, 130], fill='#34303f'); d.ellipse([30, 30, 100, 100], fill='#e8508a'); d.text((65, 65), 'M', font=font(48), fill='white', anchor='mm'); d.text((130, 65), 'MAMA', font=font(62), fill='white', anchor='lm')
        d.rounded_rectangle([130, 170, 470, 560], 30, fill='#2f86e8'); d.rectangle([148, 188, 452, 542], fill='#cfe6f0'); d.rectangle([148, 480, 452, 542], fill='#e8c89a'); d.rectangle([190, 220, 280, 330], fill='#b5753a'); d.rectangle([203, 233, 267, 317], fill='#f2a93c'); d.polygon([(330, 390), (430, 390), (410, 310), (350, 310)], fill='#fff1cf'); d.rectangle([370, 390, 390, 480], fill='#2a9d94')
        for x in (180, 210, 240): d.polygon([(210, 490), (x-12, 400), (x+8, 390)], fill='#3f9a3c')
        d.rounded_rectangle([30, 610, 440, 790], 30, fill='#ffffff'); d.text((55, 655), 'So ordentlich!', font=font(54, 'Bold'), fill='#15131a', anchor='lm'); d.text((55, 735), 'Bin so stolz! ♥'.replace('♥', ''), font=font(54, 'Bold'), fill='#15131a', anchor='lm')
    pl = plane(.078, .156, imgmat(paint(500, 1000, sc), emit=1.0, alpha=False), ph, (0, -.0075, 0)); hh = [empty(), empty()]
    for h, i in zip(hh, (-1, 1)):
        ball(.07, t0.sk, h, (i*.03, .05, -.03), (1, .5, 1.3)); rod((i*.05, .05, -.1), (i*.21, .15, -.74), .042, t0.sk, h)
        for k in range(4): rod((i*.03, .012, -.045+k*.03), (-i*.012, -.022, -.045+k*.03), .0135, t0.sk, h)
    def u(T):
        s['upd'](T); k = T >= n-.05; root = V((-.02, -.5, 0)); yaw = .75; R = Matrix.Rotation(yaw, 3, 'Z')
        t0.pose(root, yaw, lh=(-.10, -.40, 1.32), rh=(.10, -.40, 1.32), ldir=(.2, -.1, 1), rdir=(-.2, -.1, 1), curl=(.7, .7), head=(-.05, 0, 0), smile=.8, brow=.5, mouth=.1)
        for h in hh: [setattr(o, 'hide_render', not k) for o in h.children_recursive]
        if not k:
            ph.scale = (1.3,)*3; ph.location = root+R @ V((0, -.44, 1.42)); ph.rotation_euler = (0, 0, yaw+math.pi); q = ease(T, a, n); 
            c.set(lerp((-.55, -3.3, 1.55), (-.45, -3.0, 1.4), q), lerp((-.45, .5, 1.45), (.42, -.75, 1.0), ease(T, a+.35, a+1.0)), 33)
        else:
            q = ease(T, n, b); t0.show(False); O = V((.35, -1.35, 1.35)); ph.scale = (2.2,)*3; ph.location = O; ph.rotation_euler = (-.05, .06, 0); c.set((.33, -2.2+.08*q, 1.30), O+V((0, 0, -.13)), 36)
            hh[0].location = O+V((-.10, 0, -.1)); hh[1].location = O+V((.10, 0, -.1))
    return u
def friseur(a, b):
    s, t0, c = _flat(); B = empty(); OR = mat('#ee7420', .35); o = lathe([(0, .232), (.07, .228), (.15, .185), (.195, .10), (.21, .08), (.23, .08)], OR, B); o.modifiers.new('t', 'SOLIDIFY').thickness = .01
    R = [mesh(*grid(lambda u, v: ((.02+.009*math.cos(v*6.28))*math.cos(u*6.28), (.02+.009*math.cos(v*6.28))*math.sin(u*6.28), .009*math.sin(v*6.28)), 14, 8), mat(['#f2b83a', '#e8d9a8', '#e8705a'][i % 3], .8)) for i in range(16)]
    MK = [ball(.013, mat('#f7f4ec', .3), nu=8) for i in range(6)]; random.seed(2); rr = [(random.uniform(-.2, .2), random.uniform(-.1, .12), random.uniform(0, .35), random.uniform(1, 6)) for _ in range(22)]; l0 = a+.55
    def u(T):
        s['upd'](T); k = ease(T, l0, l0+.45); root = V((.1, .1, 0)); z = 1.555+.24*k; B.location = root+V((0, .01, z)); B.rotation_euler = (.0, -.18*k, 0)
        t0.pose(root, 0, lh=(-.245, -.04, z+.02), rh=lerp((.245, -.04, z+.02), (.26, -.12, 1.25), k), ldir=(.3, 0, 1), rdir=(-.3, 0, 1) if k < .5 else (.1, -.2, 1), curl=(.3, .4), brow=-.1+.3*k, blink=.35, mouth=.05, look=(.1, .2*k), lhint=(-1, .1, 0), rhint=(1, .1, 0))
        for i, q in enumerate(R+MK): x, y, d, w = rr[i]; t = T-l0-d*.6; z1 = 1.72-2.6*t*t; q.hide_render = t < 0 or z1 > z+x*(.7+t)*math.sin(.18*k)-.03; q.location = root+V((x*(.7+t), y-.12-.15*t, max(z1, .02))); q.rotation_euler = (w*t*2, w+t*4, 0)
        q = ease(T, a, b); c.set((.02, lerp(-2.1, -1.45, q), 1.42), (.05, .1, lerp(1.25, 1.46, q)), 36)
    return u
def fly(e):
    B = mat('#15161c', .2); ball(.035, B, e, (0, 0, 0), (.8, 1.2, .8)); ball(.022, B, e, (0, -.045, .004))
    for i in (-1, 1): ball(.015, mat('#d8232a', .15), e, (i*.015, -.055, .012), nu=12)
    w = [empty(e, (0, .0, .025)) for _ in range(2)]
    for i, q in zip((-1, 1), w): ball(.05, mat('#dfeaf2', .1), q, (i*.035, .03, 0), (.5, 1, .05), (0, 0, -i*.5))
    return w
def dreck(a, b):
    s, t0, c = _flat(); F = empty(); F.scale = (1.1,)*3; W = fly(F); f = s['frog']; G = [tube([(0, 0, 0), (.03, 0, .09), (-.03, 0, .18), (.01, 0, .27)], [.004, .009, .009, .003], mat('#a6c93a', .6, emit=.5), None, 8) for _ in range(4)]
    CH = mat('#f0b51e', .25)
    f.pose((-.95, .55, 0), .25); tw = V((-.95, .55, 0))
    def u(T):
        s['upd'](T); k = ease(T, b-1.35, b-.85); sn = ease(T, a+.4, a+.9)
        t0.pose((-.1, .35, 0), lerp(-.6, -1.2, 0), lean=(0, 0), head=(.15, .0, -.35), brow=.5, browtilt=.4, mouth=.35*sn, blink=.8*sn, lh=lerp((-.2, -.05, .76), (-.05, -.2, 1.40), sn), ldir=(.3, .1, 1) if sn > .5 else None, curl=(.7, .3))
        for i, g in enumerate(G): p = (T*.45+i*.27) % 1; g.location = tw+V((-.3+.2*i, -.35, 1.0+.5*p+.2*(i % 2))); g.scale = (math.sin(p*math.pi)+.01,)*3
        F.location = tw+V((.12+.07*math.sin(T*6)*(1-k*.8), -.52, 1.12+.06*math.cos(T*8)*(1-k*.8))); F.rotation_euler = (1.2, 0, .3*math.sin(T*5)); [setattr(w, 'rotation_euler', (0, (-1)**i*.7*math.sin(T*70), 0)) for i, w in enumerate(W)]
        c.set(lerp((-.4, -2.3, 1.35), (-.78, -.72, 1.12), k), lerp((-.55, .5, 1.2), (-.93, .5, 1.08), k), 36)
    return u
def knuddel(a, b):
    bob = arena(False); c = Cam(); f = Frog(dirty=True); m = Human('mila', **MI); F = empty(); W = fly(F)
    def u(T):
        t = T-a; bob(T); s = .03*math.sin(t*5); f.pose((.25, .1, 0), .1, lh=(-.36, -.45, 1.0), head=(.05, .05, 0), lhint=(-1, 0, 0))
        m.pose((-.02+s*.4, -.42, -.05), 2.35 if False else .55, lh=(.20, -.03, 1.33), rh=(.40, -.06, 1.24), ldir=(.75, .1, .65), rdir=(.35, -.1, .9), curl=(.25, .25), head=(.0, .38+s, -.1), blink=1, smile=1, mouth=.08, brow=.6, lhint=(-.2, -1, -.6), rhint=(.5, -.6, -1)); F.location = (.42+.04*math.sin(T*7), -.42, 1.38+.03*math.cos(T*9)); F.rotation_euler = (1.0, 0, .4); [setattr(w, 'rotation_euler', (0, (-1)**i*.7*math.sin(T*70), 0)) for i, w in enumerate(W)]
        c.set((.1, -1.9+.12*t, 1.42), (.13, 0, 1.36), 38)
    return u
def shake(e, col, x, h=.2, heart=False):
    lathe([(0, .036), (h, .05)], mat(col, .3), e, (x, 0, .015)); ball(.055, mat('#fffaf0', .7), e, (x, 0, h+.02), (1, 1, .75)); ball(.034, mat('#fffaf0', .7), e, (x, 0, h+.062)); rod((x+.015, 0, h+.05), (x+.04, 0, h+.18), .007, mat('#e8285a', .4), e); ball(.016, mat('#d8232a', .2), e, (x-.01, -.01, h+.1), nu=12)
    plane(.05, .05, sign([('Q', '#ffffff', 1)], .05, .05, (0, 0, 0, 0)), e, (x, -.052, h*.62))
def flur(a, b):
    hallway(); c = Cam(); m = Human('mila', **MI); tr = empty(); box((.3, .17, .025), mat('#c99a63', .7), tr); shake(tr, '#59b23f', -.07, .22); shake(tr, YE, .07, .17); n = C['ichbin']
    def u(T):
        t = T-a; kn = math.sin(t*14)*.04*(1-ease(T, n-.2, n)); root = V((-.28, .2, 0)); k = ease(T, n, n+.4); yaw = lerp(1.15, .45, k*.6)
        R = Matrix.Rotation(yaw, 3, 'Z'); p = V((-.10, -.33, 1.02)); hand = lerp((.20, -.42+kn, 1.42), (.24, -.22, 1.42), k)
        m.pose(root, yaw, lh=p+V((0, .06, -.02)), rh=hand, ldir=(.5, -.6, .3), rdir=(0, -.5, 1), curl=(.2, .6-.45*k), head=(.16*k, .12, .2*k), look=(.2-.3*k, -.4*k), mouth=talk(T, a, n-.25)+talk(T, n, b-.1), smile=.7, brow=.8, blink=blink(T, 1))
        tr.location = root+R @ (p+V((.04, -.1, .02))); tr.rotation_euler = (0, 0, .15); q = ease(T, a, b); c.set((lerp(-.1, -.05, q), lerp(-3.4, -2.4, q), lerp(1.35, 1.45, q)), (.08, .4, lerp(1.02, 1.2, q)), 36)
    return u
def _headgear(t0): 
    f = froghead(t0.root, .92); f.rotation_mode = 'XYZ'; return f
def batterie(a, b):
    s, t0, c = _flat(); e = empty(); device(e); e.scale = (1.35,)*3; L = ball(.012, mat('#ff2a2a', .2, emit=12), e, (.035, -.022, .045), nu=10)
    def u(T):
        s['upd'](T); root = V((.12, .25, 0)); p = V((-.13, -.36, 1.03)); L.hide_render = (T*5) % 1 < .5
        t0.pose(root, 0, lh=p, rh=(.12, -.30, .98), ldir=(.3, -.1, 1), rdir=(-.5, -.2, 1), curl=(.8, .8), brow=1.1, browtilt=.35, look=(-.15, -.45+.3*math.sin(T*9)), mouth=.35, head=(.14, .03*math.sin(T*20), 0)); e.location = root+p+V((.08, -.07, .05))
        q = ease(T, a, b); c.set((.1, lerp(-1.7, -1.35, q), 1.4), (.1, .1, 1.32), 36)
    return u
def kopf(a, b):
    s, t0, c = _flat(); s['frog'].head.location.z = -9; e = empty(); device(e); H = _headgear(t0); z = C['zwei']; n = C['nureine']; kids = [t0.head]+list(t0.head.children_recursive)
    def u(T):
        s['upd'](T); root = V((.12, .25, 0)); k = ease(T, a+.35, a+1.0); d = ease(T, n-.3, n)
        H.location = lerp(lerp((-.50, -.22, .85), (-.02, -.12, 1.66), ease(T, a+.25, a+.7)), (0, 0, 1.27), ease(T, a+.65, a+1.0)); H.rotation_euler = (.05*talk(T, n, b), lerp(-.5, .06*math.sin(T*3), k), 0)
        for o in kids: o.hide_render = k > .96
        g = ease(T, a+1.05, a+1.4); p = V(lerp((.24, -.16, 1.0), (.17, -.42, 1.33), d)); t0.pose(root, 0, lh=lerp(tuple(H.location+V((-.30 if k > .3 else .12, -.12, .12))), (-.24, -.05, .85), g), rh=p, rdir=(-.3, -.1, 1), curl=(.3, .8), lhint=(-1, .2, 0), look=(-.4, -.2), brow=1, browtilt=.3)
        e.location = root+p+V((-.05, -.05, .06)); q = ease(T, z-.3, b); c.set((lerp(-.05, .1, q), lerp(-2.7, -1.75, q), 1.45), (.08, .3, lerp(1.2, 1.4, q)), 36)
    return u
def innen(a, b):
    c = Cam(); t0 = Human('torben', **TO); world('#120d08', .15); ball(.75, mat('#4a3c30', .95, .9, 14, '#6b5846', kind='voronoi'), None, (0, .2, 1.5), cut=(.0, 1)).scale = (1, 1.9, 1); [setattr(q, 'hide_render', True) for o in t0.root.children if o not in (t0.head, t0.neck) for q in [o]+list(o.children_recursive)]; light((0, -.75, 1.12), (0, -.1, 1.5), 9, .3, '#ffc98a'); light((.5, -.5, 1.9), (0, 0, 1.5), 3, .3, '#9cc7ff')
    rod((-.5, -.22, 1.225), (.5, -.22, 1.225), .055, mat('#3d7a30', .95, .9, 55)); sw = [ball(.009, mat('#dff2ff', .05), t0.head, nu=10) for _ in range(8)]
    def u(T):
        t = T-a; k = pop(t, .1, .25); t0.pose((.006*math.sin(T*50), 0, 0), 0, look=(.35*math.sin(t*9), .05), brow=1.3, browtilt=.4, mouth=talk(T, a+.05, b-.15)+.25, head=(0, .04*math.sin(T*18), 0))
        for q in t0.eyes: q[1].rotation_euler = (-1.0, 0, 0)
        for i, d in enumerate(sw): s = (T*.8+i*.31) % 1; x = (-1)**i*(.02+.014*i); d.location = (x, -.14*math.sqrt(max(.1, 1-(x/.16)**2))-.004, .30-.2*s); g = sanft(s); d.scale = (g, .6*g, 1.5*g)
        c.set((0, -.98+.05*k, 1.49), (0, 0, 1.5), 40)
    u.sw = sw
    return u
def werwar(a, b):
    s, t0, c = _flat(); s['frog'].head.location.z = -9; e = empty(); device(e); H = _headgear(t0); [setattr(o, 'hide_render', True) for o in [t0.head]+list(t0.head.children_recursive)]; H.location = (0, 0, 1.27); f = C['finden']; w = C['wastun']
    box((.3, 1.2, .02), mat('#ffe9b0', .5, emit=5), None, (-2.2, .47, .0)); 
    def u(T):
        s['upd'](T); root = V((-.15, .1, 0)); d = ease(T, f-.1, f+.25); k = ease(T, w-.1, w+.2); yaw = lerp(-1.1, .1, d)+k*1.0*math.sin((T-w)*7)*.7
        p = V((.2, -.3, 1.08)); t0.pose(root, yaw, rh=p, lh=lerp((-.22, -.1, .85), (-.42, -.2, 1.15), d*(1-k)), ldir=(-.6, -.3, .5) if d > .5 else None, curl=(.1, .8), rdir=(-.3, -.1, 1)); H.rotation_euler = (0, .1*math.sin(T*9)*k, 0); e.location = root+Matrix.Rotation(yaw, 3, 'Z') @ (p+V((-.05, -.05, .06))); e.rotation_euler = (0, 0, yaw)
        sh = math.sin((T-a)*30)*.012*(T < a+.7); s['doorframe'].location.x = -2.1+sh
        q = ease(T, a, b); c.set((lerp(.75, .55, q), lerp(-3.1, -2.7, q), 1.5), (-.55, .35, 1.08), 34)
    return u
def splitL(a, b):
    s, t0, c = _flat(); s['frog'].head.location.z = -9; H = _headgear(t0); [setattr(o, 'hide_render', True) for o in [t0.head]+list(t0.head.children_recursive)]; H.location = (0, 0, 1.27); m = Human('mila', **MI); tr = empty(); box((.3, .17, .025), mat('#c99a63', .7), tr); shake(tr, '#59b23f', -.07, .22); shake(tr, YE, .07, .17)
    box((.1, 6, 4), mat('#d4a753', .9), None, (-3.7, 0, 1.5)); light((-2.7, -.2, 2.4), (-2.5, .5, 1), 25, .5, '#ffe9c6')
    def u(T):
        s['upd'](T); k = ease(T, a+.1, a+.8); s['doorframe'].scale = (-1, 1, 1); s['door'].rotation_euler = (0, 0, -1.05*k-.05*math.sin(T*3)*k); root = V((-1.05, .42, 0)); t0.pose(root, .1, lh=(-.40, -.02, 1.0), rh=(.24, .02, .85), lean=(0, 0)); H.rotation_euler = (0, .08*math.sin(T*6), -.25+.3*math.sin(T*2))
        m.pose((-2.36, .52, 0), .9, lh=(-.1, -.3, 1.02), rh=(.12, -.3, 1.02), head=(0, .1, 0), smile=.8, mouth=.2, brow=.8, blink=blink(T)); tr.location = (-2.12, .28, 1.06); tr.rotation_euler = (0, 0, .9)
        c.set((.75, -2.75, 1.5), (-1.60, .4, 1.06), 25)
    return u
def splitR(a, b):
    c = Cam(); BR = ['#a4482f', '#b25538', '#96402a', '#bb6242']; random.seed(3)
    box((5, .1, 7), mat('#cdbda4', .9), None, (0, .55, 1.5))
    for k in range(48):
        for i in range(13):
            x, z = -1.7+i*.27+(.135 if k % 2 else 0), -1.2+k*.1
            if abs(x-.0) < .55 and 1.0 < z < 2.35: continue
            box((.255, .08, .088), mat(random.choice(BR), .85), None, (x, .5, z), bev=.008)
    WH = mat('#efe7d8', .6); box((1.0, .1, 1.3), mat('#2a4560', .6), None, (0, .62, 1.68)); 
    for x in (-.5, .5): box((.1, .16, 1.4), WH, None, (x, .47, 1.68))
    box((1.14, .2, .12), WH, None, (0, .47, 2.35)); box((1.25, .3, .09), WH, None, (0, .42, .98)); box((3.6, .16, .14), WH, None, (0, .44, -.35)); cyl(.055, 7, mat('#6f8f9c', .4, metal=.5), None, (1.05, .38, 1.5))
    for z in (.3, 1.9): cyl(.07, .08, mat('#56727e', .4, metal=.5), None, (1.05, .38, z))
    t0 = Human('torben', **TO); H = _headgear(t0); [setattr(o, 'hide_render', True) for o in [t0.head]+list(t0.head.children_recursive)]; H.location = (0, 0, 1.27)
    world('#a9c4e8', .6); light((-2.5, -3.5, 4), (0, .3, 1.2), 260, 1.2, '#ffe9c8')
    def u(T):
        w = math.sin(T*5); t0.pose((0, .12, .62), 0, lean=(0, .05*w), lh=(-.44, .16, 1.28+.02*w), rh=(.44, .16, 1.34), ldir=(-.2, .2, 1), rdir=(.2, .2, 1), curl=(.5, .5), lf=(-.22, .05+.12*w, .22), rf=(.28, .05-.12*w, .30), lknee=(-.6, -1, 0), rknee=(.6, -1, 0)); H.rotation_euler = (.12+.05*w, .08*math.sin(T*7), .2*math.sin(T*2.3)); c.set((-.1, -3.2, 1.35), (.02, .2, 1.22), 34)
    return u
