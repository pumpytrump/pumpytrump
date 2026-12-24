"""Folge 2: Der Frosch laeuft ein. Each shot builds its set and returns update(T), T = absolute seconds."""
import shots as F1
from shots import *
from sets2 import *
C = json.load(open(os.path.join(HERE, '../folge2/cues.json')))
ORDER = ['sprung', 'muell', 'riecht', 'nurk', 'ausrede', 'suess', 'salon', 'etikett', 'neunzig', 'rennt', 'bus', 'zuspaet', 'hamsterl', 'spiel', 'klar', 'daheim', 'splitL', 'splitR']
FROM = dict(sprung='start', muell='landet', riecht='grosser', nurk='nurkostuem', ausrede='ausrede', suess='suess', salon='salon', etikett='etikett', neunzig='neunzig', rennt='rennt', bus='bus', zuspaet='zuspaet', hamsterl='hamster', spiel='spiel', klar='morgen', daheim='siebzehn', splitL='ziehen', splitR='ziehen')
def span(n):
    i = ORDER.index(n); a = C[FROM[n]]
    return a, (C['fin'] if i >= len(ORDER)-2 else C[FROM[ORDER[i+1]]])
def vis(o, v): [setattr(q, 'hide_render', not v) for q in [o]+list(o.children_recursive)]
def frogman():
    """Torben wearing only the frog head"""
    t = Human('torben', **TO); H = froghead(t.root, .92); H.location = (0, 0, 1.27); vis(t.head, False); return t, H
def body(t, c, lean, yaw=0, h=.95, **k):
    """place the figure by its centre, tilted sideways"""
    R = Euler((0, lean, yaw)).to_matrix(); t.pose(V(c)-R @ V((0, 0, h)), yaw, lean=(0, lean), **k)
def behead(f): vis(f.head, False); ball(.17, mat('#1b1622', .9), f.root, (0, 0, 1.40), (1, .8, .12)); return f

def sprung(a, b):
    alley(); dumpster(); t0, H = frogman(); c = Cam(); j0 = C['springt']+.12; j1 = b-.05
    def u(T):
        k = min(1, max(0, (T-j0)/(j1-j0))); w = math.sin(T*(5 if k == 0 else 17)); cr = ease(T, j0-.3, j0)*(k == 0); z = 4.57+1.7*k-5.6*k*k-.08*cr
        body(t0, (.0, lerp(.12, -.5, ease(k, 0, .35)), z), 1.5*ease(k, .1, .95), lh=lerp((-.44, .16, 1.3+.02*w), (-.5, -.1, 1.45+.12*w), ease(k, 0, .15)), rh=lerp((.44, .16, 1.34), (.5, -.1, 1.45-.12*w), ease(k, 0, .15)), ldir=(-.3, 0, 1), rdir=(.3, 0, 1), curl=(.3, .3), lf=(-.22, .05+.12*w, .22), rf=(.28, .05-.12*w, .30), lknee=(-.6, -1, 0), rknee=(.6, -1, 0)); H.rotation_euler = (.1+.05*w, .08*w, .15*math.sin(T*3)*(k == 0))
        y = max(z-4.57, -4)*ease(k, 0, .35); c.set((-.1, -3.5-1.2*ease(k, .2, .9), 4.5+y*.72), (.02, .1, 4.4+y*.82), 34)
    return u
def stinks(parent, n=4): return [tube([(0, 0, 0), (.03, 0, .09), (-.03, 0, .18), (.01, 0, .27)], [.004, .009, .009, .003], mat('#a6c93a', .6, emit=.5), parent, 8) for _ in range(n)]
def muell(a, b):
    alley(False); dumpster(.31, .9); t0, H = frogman(); c = Cam(); peel(H, (-.05, -.04, .50), 1.25); G = stinks(None, 5); up = a+.75; st = C['stinkt']; F = [empty(), empty()]; W = [fly(q) for q in F]; random.seed(4)
    D = [(ball(random.uniform(.06, .12), mat(random.choice(['#2b2833', '#f1ede2', '#c99a63', '#e8551a']), .6, .5, 9), nu=12) if i % 3 else cheese(None, (0, 0, 0)), random.uniform(-1.5, 1.5), random.uniform(2.6, 4.2), random.uniform(-9, 9)) for i in range(14)]
    def u(T):
        t = T-a; root = V((-.02, -.45, lerp(-1.0, .26, pop(T, up, .3)))); w = math.sin(T*3); s = ease(T, st-.05, st+.35)
        t0.pose(root, 0, lh=lerp((-.3, -.1, 1.5), (-.42, -.42, .98), ease(T, up+.2, up+.5)), rh=lerp((.3, -.1, 1.5), (.42, -.42, .98), ease(T, up+.2, up+.5)), curl=(.6, .6)); H.rotation_euler = (.12*s, .16*w*(1-s)+.12*math.sin(T*14)*ease(T, st+.3, st+.4)*(1-ease(T, st+.8, st+1)), .1*w); vis(t0.root, T > up-.02); vis(t0.head, False)
        for q, vx, vz, r in D: z = 1.2+vz*t-4.9*t*t; q.location = (vx*t*.8, -.5-.35*abs(vx)*t, max(z, .05)); q.rotation_euler = (r*min(t, 1), r*min(t, 1), 0); vis(q, z > .92 or t < .3)   # was zurueckfaellt, verschwindet im Container
        for i, g in enumerate(G): p = (T*.5+i*.23) % 1; g.location = ((-.66, -.46, .0, .48, .68)[i], -.62, (1.35, 1.6, 2.12, 1.55, 1.3)[i]+.5*p); g.scale = (max(.001, 1.5*math.sin(p*math.pi)*s),)*3
        for i, q in enumerate(F): q.location = (.55*math.cos(T*3.4+i*3), -.55+.3*math.sin(T*3.4+i*3), 2.32+.07*math.sin(T*6+i*2)); q.rotation_euler = (.5, 0, T*4+i*3+math.pi); q.scale = (max(.001, 1.2*s),)*3; [setattr(x, 'rotation_euler', (0, (-1)**n*.7*math.sin(T*70), 0)) for n, x in enumerate(W[i])]
        q = ease(T, st-.3, b); c.set((lerp(-.25, .0, q), lerp(-4.4, -3.0, q), lerp(1.7, 1.75, q)), (0, -.3, lerp(1.25, 1.55, q)), 36)
    return u
def _room(): s = apartment(); behead(s['frog']); return s, Human('mila', **MI), Cam()
def riecht(a, b):
    s, m, c = _room(); G = stinks(None, 5); k0 = C['kaese']
    def u(T):
        s['upd'](T); k = ease(T, k0-.1, k0+.2); sn = abs(math.sin((T-k0)*9))*k*(T < k0+.7)
        m.pose((lerp(-.35, .05, ease(T, a, a+.6)), .2, .02*abs(math.sin(T*9))*(1-k)), .15, lh=lerp((-.22, -.1, .85), (-.05, -.24, 1.36), k), ldir=(.6, .0, .8) if k > .4 else None, rh=lerp((.3, -.2, 1.15), (.30, -.14, 1.02), k), curl=(.5*k, .2), head=(-.10*sn+.02, .12*k, lerp(.6*math.sin((T-a)*4), .2, k)), look=(.4*math.sin(T*3), .1), brow=.6+.4*k, browtilt=-.2*k, blink=blink(T, .3)+.25*k, mouth=talk(T, a, a+.6)+talk(T, k0, b-.4), smile=.6*(1-k))
        for i, g in enumerate(G): p = (T*.45+i*.23) % 1; g.location = (-.7+.3*i, .55, .95+.8*p); g.scale = (1.5*math.sin(p*math.pi)+.01,)*3
        q = ease(T, a, b); c.set((lerp(-.15, .0, q), lerp(-2.7, -1.75, q), 1.42), (lerp(-.2, .02, q), .2, lerp(1.15, 1.32, q)), 35)
    return u
def nurk(a, b):
    s, m, c = _room(); f = s['frog']; o = C['ohne']; w = C['wokopf']; f.pose((.42, .55, 0), -.25, lh=(-.42, -.02, .62), rh=(.42, -.02, .62))
    def u(T):
        s['upd'](T); z = ease(T, o-.25, o+.1)*(1-ease(T, w-.15, w+.15)); k = ease(T, w-.1, w+.25)
        m.pose((-.42, .22, 0), lerp(.95, 1.25, k), lh=lerp((-.26, -.1, .9), (-.32, -.25, 1.25), k), rh=lerp((.28, -.22, 1.2), (.30, -.28, 1.28), k), ldir=(-.4, -.4, .6) if k > .5 else None, rdir=(.4, -.4, .6), curl=(.1, .1), head=(-.12, .15*k, .2*(1-k)-.35*k), look=(.1, .25), brow=1, browtilt=.25, mouth=max(.45*ease(T, o, o+.15)*(1-k), talk(T, w, b-.12)), blink=blink(T, 1.1)); f.root.rotation_euler = (0, .015*math.sin(T*2), -.25)
        q = ease(T, a, o); A, B = lerp((.0, -3.3, 1.35), (.0, -2.9, 1.35), q), lerp((.0, .3, 1.08), (.02, .3, 1.1), q); c.set(lerp(A, (.30, -1.45, 1.95), z), lerp(B, (.42, .5, 1.34), z), 35)
    return u
def ausrede(a, b):
    alley(False); dumpster(); t0 = Human('torben', **TO); H = froghead(None, .92); H.location = (.58, -.70, 1.25); H.rotation_euler = (.1, .12, .15); peel(t0.head, (.0, -.02, .335), .8); e = empty(); device(e); e.scale = (1.3,)*3; c = Cam(); so = C['sofort']; r = C['reinigung']; F = empty(); W = fly(F)
    def u(T):
        k = ease(T, r-.4, r-.08); x = ease(T, so-.05, so+.15)*(1-k); root = V((-.12, -.42, .30)); p = V(lerp((-.30, -.36, 1.10), (-.12, -.33, 1.33), k)); tk = talk(T, r, b-.1)
        t0.pose(root, 0, lh=p, rh=lerp((.30, -.36, .96), (.34, -.30, 1.02), k), ldir=(.35, -.1, 1), curl=(.8, .5), head=(.03-.06*k, .05*math.sin(T*3)+.1*k, .2*math.sin(T*3)*(1-k)+.02*math.sin(T*45)*x), look=(.55*math.sin(T*5)*(1-k), .1), brow=.7+.5*x, browtilt=.35*(1-k)-.25*k, blink=blink(T)+.3*k, mouth=.1+.45*x*(1-k)+tk, smile=.5*k)
        e.location = root+p+V((.05, -.06, .03)); e.rotation_euler = (0, .1, .1); H.rotation_euler = (.1, .12+.05*tk*math.sin(T*20), .15)
        F.location = (.28+.3*math.cos(T*4), -.7, 2.16+.05*math.sin(T*6)); F.scale = (1.1,)*3; F.rotation_euler = (.5, 0, T*4+math.pi); [setattr(q, 'rotation_euler', (0, (-1)**i*.7*math.sin(T*70), 0)) for i, q in enumerate(W)]
        q = ease(T, a, b); c.set((lerp(.32, .26, q), lerp(-3.4, -3.0, q), 1.72), (.25, -.4, lerp(1.46, 1.50, q)), 36)
    return u
def suess(a, b):
    s, m, c = _room(); f = s['frog']; w = C['wasche']; f.pose((.2, .55, 0), 0)
    def u(T):
        s['upd'](T); t = T-a; h = ease(T, a+.02, a+.36); sw = .03*math.sin(t*6); d = ease(T, w-.05, w+.3); f.pose((.24+sw, .5, 0), .1, lh=(-.42, -.12, .75), rh=(.42, -.05, .68), lean=(0, .04*math.sin(t*6)))
        m.pose((lerp(-.55, -.03, h)+sw, -.02, 0), lerp(.8, .55, h), lh=V(lerp((.20, -.03, 1.28), (-.25, -.11, .93), d))+V((0, -.16*math.sin(math.pi*d), 0)), rh=lerp((.40, -.06, 1.19), (.27, -.34, 1.50), d), ldir=lerp((.75, .1, .65), (.55, -.1, -.8), d), rdir=lerp((.35, -.1, .9), (.05, -.1, 1), d), curl=(.25, .25+.3*d), lhint=lerp((-.2, -1, -.6), (-1, -.1, 0), d), rhint=lerp((.5, -.6, -1), (.9, -.8, -.5), d), head=(0, .25*(1-d)+sw, -.15-.3*d), blink=(1-d)+blink(T, .2)*d, smile=1, mouth=talk(T, a, a+.6)+talk(T, w, b-.3), brow=.8)
        q = ease(T, a, b); c.set((.06, lerp(-2.3, -1.95, q), 1.4), (.05, .2, 1.28), 36)
    return u
def salon(a, b):
    W = laundromat(); m = Human('mila', **MI); B = bundle(); B.scale = (1.15,)*3; c = Cam(); dr = empty(None, (-.3, .84, .47)); torus(.23, .03, mat('#c9ccd4', .2, metal=.8), dr, (.24, 0, 0)); ball(.2, mat('#5f7a9a', .1), dr, (.24, 0, 0), (1, .2, 1)); dr.rotation_euler = (0, 0, -1.9); BB = [ball(.03+.015*(i % 3), mat('#eaf7ff', .1), nu=12) for i in range(9)]
    ball(.225, mat('#0c121c', .7), None, (0, .855, .47), (1, .05, 1))
    def u(T):
        t = T-a; k = ease(t, .25, 1.0); p = abs(math.sin(max(0, t-.9)*7))*.05*(t > .9); y = lerp(-.05, .80, k)-p*.6; z = lerp(1.0, .52, k); B.location = (.0, y, z); B.rotation_euler = (lerp(.5, 0, k), .04*math.sin(t*14), 0)
        root = V((-.50, .12, lerp(0, -.02, k))); yaw = lerp(2.0, 2.15, k); R = Matrix.Rotation(-yaw, 3, 'Z'); L = lambda q: tuple(R @ (V(q)-root))
        m.pose(root, yaw, lean=(0, 0), lh=L((.05, y-.05, z+.17)), rh=L((-.12, y-.12, z-.02)), head=(.28*k, .0, -.55+.25*math.sin(t*2)), look=(-.2, -.1), blink=blink(T, .7), smile=1, brow=.7, mouth=.12)
        for i, q in enumerate(BB): s = (T*.28+i*.113) % 1; q.location = (-1.1+i*.29+.05*math.sin(T*3+i), .35, .7+1.6*s); q.scale = (math.sin(s*math.pi),)*3
        q = ease(T, a, b); c.set((lerp(.75, .55, q), lerp(-3.5, -2.8, q), 1.4), (-.08, .5, lerp(1.12, .98, q)), 36)
    return u
def etikett(a, b):
    c = Cam(); g = C['dreissig']; mesh(*grid(lambda u, v: ((u-.5)*3.4, .06*math.sin(u*9+v*4)+.05*math.sin(v*11), (v-.5)*3.4), 60, 60, False), plush()); mesh(*grid(lambda u, v: ((u-.5)*3.4, -.05+.05*math.sin(u*9+v), .62+v*1.2), 60, 14, False), cloth('#6b2fb3')); mesh(*grid(lambda u, v: ((u-.5)*3.4, -.085+.05*math.sin(u*9), .56+v*.09), 60, 4, False), cloth('#ffc629'))
    L = empty(None, (0, -.185, .55)); L.rotation_mode = 'XYZ'; n = 14
    def art(d, im):
        K = '#2a2440'; q = lambda *p: [2*x for x in p]; T = lambda x, y, t, g, c, w='Black': d.text((2*x, 2*y), t, font=font(2*g, w), fill=c, anchor='mm')
        def L2(p, w):   # runde Ecken und Enden
            p = [(2*x, 2*y) for x, y in p]; d.line(p, fill=K, width=2*w, joint='curve'); [d.ellipse([x-w, y-w, x+w, y+w], fill=K) for x, y in p]
        d.rectangle(q(0, 0, 700, 980), fill='#fbf7ec'); d.rectangle(q(22, 22, 678, 958), outline='#c81f55', width=16); T(350, 100, 'FROSCH, KÖNIGLICH', 62, '#c81f55'); T(350, 165, 'GRÖSSE: 1,97 m', 48, K, 'Bold')
        L2([(110, 330), (165, 640), (535, 640), (590, 330)], 18); L2([(121+458*i/80, 360+16*math.sin(i*.475)) for i in range(81)], 18); T(350, 505, '30°', 210, '#1f6fd6')
        T(350, 735, 'NICHT HEISSER!', 82, '#e3173c'); T(350, 815, 'WIRKLICH NICHT.', 56, K, 'Bold'); T(350, 895, '100 % KÄSE-FREI (EIGENTLICH)', 38, '#7a748c', 'Bold')
    M = imgmat(paint(1400, 1960, art), alpha=False, rough=.8); o = mesh(*grid(lambda u, v: ((u-.5)*.62, -.035*math.sin(v*3.1), -.868*(1-v)), 10, n, False), M, L); uv = o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices: i = o.data.loops[li].vertex_index; uv.data[li].uv = ((i % 11)/10, (i//11)/n)
    for x in (-.24, -.08, .08, .24): rod((x-.03, -.012, -.02), (x+.03, -.012, -.02), .006, mat('#c81f55', .6), L)
    hd = Hand(empty(), skin(MI['skinc']), 2.6, mat(YE, .3)); arm = caps(.075, .06, 1.0, cloth('#6b2fb3'), None)
    world('#e6eef6', .5); light((-1.2, -2.2, 1.8), (0, 0, .1), 70, 1, '#fff0d8'); light((1.4, -1.6, .2), (0, 0, 0), 18, 1, '#cfe0ff')
    def u(T):
        k = ease(T, g-.15, g+.2); L.rotation_euler = (.04*math.sin(T*2.4), .03*math.sin(T*1.7), 0); h = V((lerp(.62, .30, ease(T, a, a+.35)), -.29, lerp(-.62, -.42, ease(T, a, a+.35))+.01*math.sin(T*3))); aim(arm, h+(V((1.15, -.55, -1.25))-h).normalized()*.98, h); hd.set(h, (-.75, .05, .7), .35, 0, -1)
        c.set((lerp(.05, .0, k), lerp(-2.04, -1.88, k), .10), (0, 0, lerp(-.03, .0, k)), 38)   # Text bleibt zwischen Anzeigen und Untertitel lesbar
    return u
def neunzig(a, b):
    c = Cam(); box((3, .3, 3), mat('#f3f1ec', .3), None, (0, .15, 0), bev=.03); box((1.5, .05, 1.25), mat('#33415c', .4), None, (0, -.02, .12), bev=.03); torus(.72, .06, mat('#c9ccd4', .2, metal=.8), None, (0, -.02, -1.35)); D = empty(None, (0, -.05, .02)); N = [(30, -2.2, '#7cc8ff'), (40, -1.35, '#7dff6a'), (60, -.5, '#ffd23c'), (90, .75, '#ff5a4a')]
    cyl(.27, .09, mat('#f7f4ec', .3), D, (0, -.045, 0), (math.pi/2, 0, 0), nu=96); box((.09, .07, .5), mat('#dfdcd2', .3), D, (0, -.115, 0), bev=.02); box((.025, .02, .14), mat('#e3173c', .4), D, (0, -.155, .16), bev=.004)
    for v, an, col in N: plane(.26, .16, sign([(f'{v}°', col, 1)], .26, .16, (0, 0, 0, 0)), None, (.47*math.sin(an), -.052, .02+.47*math.cos(an)))
    plane(.7, .14, sign([('TEMPERATUR', '#ffffff', 1)], .7, .14, (0, 0, 0, 0)), None, (0, -.052, .665)); LM = [ball(.03, mat('#ff2a1a', .3, emit=7), None, (x, -.06, -.40), nu=12) for x in (-.24, -.08, .08, .24)]
    hd = Hand(empty(), skin(MI['skinc']), 2.7, mat(YE, .3)); arm = caps(.085, .07, 1.1, cloth('#6b2fb3'), None); S = [ball(.07, mat('#ffffff', .9), nu=12) for _ in range(8)]
    world('#dfe8f2', .5); light((-1.2, -2.2, 1.8), (0, 0, .1), 70, 1, '#fff0d8'); rl = light((0, -1.2, .7), (0, 0, 0), .1, .5, '#ff3a1a'); z0 = C['neunzig']+.55
    def u(T):
        k = ease(T, z0, z0+.45); an = lerp(-2.2, .75, k)+.05*math.sin(T*40)*(k == 1)*(T < z0+.7); D.rotation_euler = (0, an, 0); rl.data.energy = .1+26*k*(.75+.25*math.sin(T*14)); [vis(o, k > .2+.2*i) for i, o in enumerate(LM)]
        off = ease(T, z0+.5, z0+.75); h = V((.26*math.sin(an*.5+.7)+.12+.15*(1-k)+.5*off, -.32-.1*off, -.17-.03*math.cos(an)-.3*off)); aim(arm, h+(V((.95+.3*off, -.75, -1.15))-h).normalized()*1.07, h); hd.set(h, (-.55, .35, .75), .55, lerp(-.3, .4, k), -1)
        for i, q in enumerate(S): s = (T*.7+i*.125) % 1; q.location = (-.62+i*.18, -.1, .72+.4*s); q.scale = (max(.001, 1.3*math.sin(s*math.pi)*ease(T, z0+.4, z0+.6)),)*3
        q = ease(T, a, b); sh = .008*math.sin(T*60)*(k > .95); c.set((sh, lerp(-2.25, -1.8, q), .14), (sh, 0, .08), 38)
    return u
def rennt(a, b):
    S, L = street(); t0, H = frogman(); c = Cam(); P = [ball(.09, mat('#e9e4da', .95), nu=12) for _ in range(7)]; peel(H, (-.05, -.04, .50), 1.25)
    def u(T):
        t = T-a; w = t*19; s = math.sin(w); co = math.cos(w)
        for e, x0 in S: e.location.x = 6-((x0+t*4.6+6) % 12.25)
        for i, q in enumerate(L): q.location.x = 6-((i*1.6+t*4.6) % 12.8)
        t0.pose((.05, -.35, .05+.09*abs(co)), 1.32, lean=(0, 0), lh=(-.30, -.32*s-.05, 1.12+.12*s), rh=(.30, .32*s-.05, 1.12-.12*s), curl=(.8, .8), lf=(-.09, .42*s, .05+.24*max(0, co)), rf=(.09, -.42*s, .05+.24*max(0, -co)), lknee=(0, -1, .1), rknee=(0, -1, .1)); H.rotation_euler = (.10+.06*co, .06*s, -.5)
        for i, q in enumerate(P): p = (t*1.8+i/7) % 1; q.location = (-.35-1.2*p, -.35+.1*math.sin(i*2), .07+.3*p); q.scale = ((.4+1.2*p*(1-p)*2)*sanft(p, .15, .8),)*3; vis(q, p < .8)
        c.set((.35+.02*s, -4.3, 1.35), (.05, 0, 1.12), 36)
    return u
def _sit(h, x, y, yaw=0, lean=0, **k): h.pose((x, y, -.27), yaw, lean=(0, lean), lf=(-.09, -.40, .33), rf=(.09, -.40, .33), lknee=(0, -.4, 1), rknee=(0, -.4, 1), **k)
def bus(a, b):
    import sets2; P = sets2.bus(); t0, H = frogman(); c = Cam(); peel(H, (-.05, -.04, .50), 1.25); n = C['niemand']; G = stinks(None, 4); X = []
    for i, (sk, hr, tp) in enumerate((('#f0c4a4', '#8d8778', '#3f7fe0'), ('#6b412b', '#17100e', '#e8a05a'), ('#e9b08c', '#a34a20', '#4fae3a'), ('#d8a07a', '#20140f', '#e8508a'))): X.append(Human('extra', sk, hr, top=tp, trim='#f2efe8', logo=False))   # Fremde ohne Teamzeichen
    pos = [(-.96, 1.5, 0, .02), (-.56, 1.46, 0, -.06), (-1.22, .95, .3, .05), (-.24, .98, .2, -.10)]
    def u(T):
        bp = .012*abs(math.sin(T*11))+.02*max(0, math.sin(T*3.1))**8; k = ease(T, n-.3, n+.15)
        for e, y in P: e.location.y = 3.6-((y+(T-a)*5) % 8)
        _sit(t0, .72, 1.52, lean=.03*math.sin(T*2.2), lh=(-.12, -.42, .78), rh=(.12, -.42, .78), curl=(.5, .5)); t0.root.location.z += bp; H.rotation_euler = (.05, .05*math.sin(T*2.2), lerp(-.05, .55, ease(T, n+.5, n+.8))*1.0*(-1))
        for i, h in enumerate(X):
            x, y, yaw, ln = pos[i]; kw = dict(look=(.75*k, 0), head=(.0, -.05, .35*k), brow=.4+.7*k, browtilt=.3*k, blink=blink(T, i*.5), mouth=.04+.16*k*(i % 2), lh=(-.16, -.2, 1.0), rh=(.05, -.24, 1.36) if i in (1, 3) and k > .5 else (.16, -.2, 1.0), rdir=(-.5, .1, 1) if i in (1, 3) and k > .5 else None)
            if i < 2: _sit(h, x, y, 0, ln, **kw); h.root.location.z += bp
            else: h.pose((x, y, bp), yaw*.5, lean=(0, ln*k), **kw)
        for i, g in enumerate(G): p = (T*.45+i*.27) % 1; g.location = (.5+.18*i, 1.0, 1.25+.55*p); g.scale = (1.4*math.sin(p*math.pi)+.01,)*3
        z = ease(T, a, n-.3); c.set(lerp(lerp((.6, -1.1, 1.3), (.62, -.75, 1.25), z), (.0, -2.75, 1.42), k), lerp((.72, 1.5, 1.05), (-.10, 1.5, 1.08), k), 33)
    return u
def zuspaet(a, b):
    W = laundromat(); m = Human('mila', **MI); f = tiny(.21); c = Cam(); g = C['eingelaufen']; t0, H = frogman(); peel(H, (-.05, -.04, .50), 1.25); ball(.225, mat('#0c121c', .7), None, (0, .855, .47), (1, .05, 1)); ST = [ball(.1, mat('#ffffff', .95), nu=14) for _ in range(9)]; dr = empty(None, (-.24, .82, .47)); torus(.23, .03, mat('#c9ccd4', .2, metal=.8), dr, (.24, 0, 0)); ball(.2, mat('#5f7a9a', .1), dr, (.24, 0, 0), (1, .2, 1)); dr.rotation_euler = (0, 0, -1.9)
    def u(T):
        t = T-a; k = ease(T, g-.35, g+.05); sl = ease(t, 0, .55); w = t*19; run = 1-sl
        t0.pose((lerp(2.0, .80, sl), .25, .05*abs(math.cos(w))*run), lerp(-1.3, -.55, sl), lh=(-.30, -.30*math.sin(w)*run-.08, 1.1-.1*sl), rh=(.30, .3*math.sin(w)*run-.08, 1.1-.1*sl), lf=(-.12, .3*math.sin(w)*run, .04+.15*max(0, math.cos(w))*run), rf=(.12, -.3*math.sin(w)*run, .04+.15*max(0, -math.cos(w))*run), curl=(.5, .5)); H.rotation_euler = (.12*sl+.05*math.sin(t*15)*sl, 0, .2)
        root = V((-.38, .02, 0)); yaw = lerp(1.9, .25, k); hx = lerp((.05, -.36, .82), (.02, -.44, 1.29), k); m.pose(root, yaw, lh=V(hx)+V((-.115, 0, .0)), rh=V(hx)+V((.115, 0, 0)), ldir=(.5, -.2, .9), rdir=(-.5, -.2, .9), curl=(.6, .6), head=(lerp(.3, .10, k), .05*math.sin(T*3)*k, lerp(-.4, .0, k)), look=(0, -.2), brow=1, browtilt=.3*k, mouth=.15+.25*k, blink=blink(T, .4))
        R = Matrix.Rotation(yaw, 3, 'Z'); f.root.location = root+R @ (V(hx)+V((0, -.03, -.24))); f.pose(None, None, lh=(-.50, -.04, 1.22), rh=(.50, -.04, 1.22), lf=(-.17, -.02+.1*math.sin(T*6), .06), rf=(.17, -.02-.1*math.sin(T*6), .06)); f.root.rotation_euler = (0, .06*math.sin(T*5), yaw)
        for i, q in enumerate(ST): s = (t*.6+i/9) % 1; q.location = (.10+.16*math.sin(i*2.4+t), .62-.12*math.cos(i*1.7), .55+1.5*s); q.scale = (max(.001, 1.0*math.sin(s*math.pi)*(1-ease(T, g, g+.7))),)*3
        c.set(lerp((.28, -3.8, 1.4), (-.26, -1.85, 1.40), k), lerp((.20, .4, 1.05), (-.24, 0, 1.24), k), 36)
    return u
def hamsterl(a, b):
    W = laundromat(); f = tiny(.21); H = hamster(f); c = Cam(); f.root.rotation_mode = 'XYZ'; f.scale = 1; NU = ball(.13, mat('#c98a4a', .7), f.root, (0, -.5, 1.25), (.8, .8, 1.1))
    def u(T):
        t = T-a; j = abs(math.sin(t*6))*.05*(1-ease(T, b-.6, b-.3)); y = 6.283*ease(t, .35, 1.0); z = max(.55, pop(t, -.08, .3)); f.root.scale = (.21, .21, .21*z); f.root.location = (0, 1.0, 1.015+j); f.pose(None, None, lh=(-.20, -.50, 1.15+.03*math.sin(t*25)), rh=(.20, -.50, 1.15-.03*math.sin(t*25)), lhint=(-1, 0, -.4), rhint=(1, 0, -.4)); f.root.rotation_euler = (0, .05*math.sin(t*8), y); H.rotation_euler = (.03*math.sin(t*25), .1*math.sin(t*5), .15*math.sin(t*3))
        q = ease(T, a, b); c.set((.04, lerp(-.25, -.05, q), 1.36), (0, 1.0, 1.255), 36)
    return u
def spiel(a, b):
    bob = arena(); f = tiny(.21); H = hamster(f); c = Cam()
    S = empty(None, (0, 3.2, 2.75)); box((2.3, .16, 1.35), mat('#2b2436', .5), S); box((2.4, .1, 1.45), mat(YE, .5), S, (0, .05, 0)); plane(2.2, 1.25, sign([('MORGEN', '#ffd23c', 1.4), ('DAS GROSSE SPIEL', '#ffffff', .9), ('AUSVERKAUFT', '#ff6a5a', .6)], 2.2, 1.25, '#241c33'), S, (0, -.09, 0)); [cyl(.03, 4, mat('#8d8aa0', .4, metal=.6), S, (x, .05, 2.6)) for x in (-.9, .9)]; light((0, -1.0, 4.5), (0, -1.6, 0), 160, .3, '#fff6d8')
    def u(T):
        bob(T); t = T-a; k = ease(t, .1, 1.5); f.root.location = (0, -1.6, .005+.04*abs(math.sin(t*9))); f.pose(None, 0, lh=(-.46, -.1, .72), rh=lerp((.46, -.1, .72), (.46, -.15, 1.75+.08*math.sin(t*16)), ease(t, .7, 1.0))); H.rotation_euler = (-.05, .08*math.sin(t*6), .5*math.sin(t*2.5)); c.set(lerp((.0, -2.6, .42), (.0, -5.4, .85), k), lerp((0, -1.6, .27), (0, .5, 1.85), k), 36)
    return u
def klar(a, b):
    W = laundromat(); m = Human('mila', **MI); K = cart(.62, .15); H = froghead(None, .92); peel(H, (-.05, -.04, .50), 1.25); c = Cam(); k0 = C['klar']
    def u(T):
        k = ease(T, k0-.15, k0+.05); H.location = (.60, .02, lerp(.80, .84, pop(T, a+.05, .3))+.01*math.sin(T*3)); H.rotation_euler = (.05+.05*k*math.sin(T*42), .05*math.sin(T*2)+.03*k*math.sin(T*55), -.45+.35*k)
        m.pose((-.42, .05, 0), lerp(1.05, .95, k), lh=(-.12, -.27, 1.12), rh=(.10, -.28, 1.13), ldir=(.6, -.2, .8), rdir=(-.6, -.2, .8), curl=(.6, .6), head=(.12, .14+.04*math.sin(T*4), -.35), look=(.1, -.15), smile=1, brow=.7, mouth=talk(T, a, a+.75)+talk(T, a+.8, k0-.25), blink=blink(T, .8))
        c.set(lerp((.16, -3.0, 1.45), (.52, -1.6, 1.25), k), lerp((.14, .1, 1.18), (.58, 0, 1.12), k), 36)
    return u
def daheim(a, b):
    s = apartment(False); t0 = Human('torben', **TO); f = tiny(.21); c = Cam(); kk = C['kein']; w = C['wastun']; vis(t0.karte, False)
    def u(T):
        s['upd'](T); k = ease(T, kk-.1, kk+.2); q = ease(T, w-.15, w+.15); sh = .006*math.sin(T*48)*k*(1-q); root = V((.12+sh, .2, 0)); hx = lerp((0, -.40, 1.21), (0, -.42, 1.17), q)
        t0.pose(root, 0, lh=V(hx)+V((-.12, 0, .0)), rh=V(hx)+V((.12, 0, 0)), ldir=(.5, -.2, .9), rdir=(-.5, -.2, .9), curl=(.6, .6), head=(.22*(1-k)-.05*k, .05*math.sin(T*3), .35*q*math.sin((T-w)*7)), look=(.3*q*math.sin((T-w)*7), -.35*(1-k)), brow=.7+.5*k, browtilt=.4, mouth=.08+.6*k*(1-q)+.12*q, blink=blink(T, .2)*(1-k))
        f.root.location = root+V(hx)+V((0, -.03, -.25)); f.pose(None, None, lh=(-.52, -.04, 1.22), rh=(.52, -.04, 1.22)); f.root.rotation_euler = (0, .05*math.sin(T*4), 0); z = ease(T, a, b); c.set((.1, lerp(-2.2, -1.75, z), 1.4), (.1, .1, lerp(1.18, 1.27, z)), 36)
    return u
def splitL(a, b):
    s = apartment(False); t0 = Human('torben', **TO); f = tiny(.21); c = Cam(); A = [caps(.023, .017, 1, plush(), None) for _ in range(2)]
    [vis(q, False) for g in f.arms for q in (g.a, g.b)]; [vis(g.h, False) for g in f.arms]; HB = [ball(.03, mat('#b8d957', .9, .6, 60)) for _ in range(2)]; vis(t0.karte, False)
    def u(T):
        s['upd'](T); p = .5+.5*math.sin(T*4.5); st = ease(p, .1, .9); r = lerp(.14, .255, st); root = V((-.18, .1, 0)); y, z = -.36, 1.17; hy, hz = -.345, 1.20   # Handgelenk hinter dem Aermel, Faust greift von hinten darueber
        le = .018*math.sin(T*2); M = Euler((0, le, 0)).to_matrix(); W = lambda *q: root+M @ V(q)   # das Kostuem schwankt mit Torben mit
        t0.pose(root, 0, lean=(0, le), lh=(-r, hy, hz), rh=(r, hy, hz), ldir=(0, -1, .05), rdir=(0, -1, .05), curl=(.9, .9), head=(.1, .05*math.sin(T*4.5), .02*math.sin(T*50)*st), look=(0, -.35), brow=.2-.3*st, browtilt=-.35*st, blink=.45*st, mouth=.12+.3*st, smile=.5*st)
        w = 1+.65*st; f.root.scale = (.21*w, .21, .21*(1-.12*st)); f.pose(None, 0); f.root.location = W(0, y-.02, z-.235); f.root.rotation_euler = (0, le, 0)
        for i, (o, h) in enumerate(zip(A, HB)): g = (-1, 1)[i]; p0 = W(g*.055*w, y-.02, z+.01); p1 = W(g*(r+.05), hy-.055, hz-.032); aim(o, p0, p1); o.scale = (1, 1, (p1-p0).length); h.location = W(g*(r+.07), hy-.055, hz-.032)
        c.set((-.185, -2.55, 1.35), (-.185, .1, 1.17), 33)
    return u
def splitR(a, b):
    s = apartment(False); g = Human('torben', skinc='#5fbf45', hair=TO['hair']); c = Cam(); GP = mat('#4fae3a', .25); br = empty(); rod((0, 0, -.12), (0, 0, .1), .016, mat('#c98a4a', .5), br); box((.075, .03, .05), mat('#c9ccd4', .3, metal=.7), br, (0, 0, .12)); box((.07, .028, .08), GP, br, (0, 0, .18), bev=.012)
    BK = empty(None, (.33, -.22, 0)); lathe([(0, .13), (.28, .16)], mat('#c9ccd4', .3, metal=.7), BK); cyl(.15, .02, GP, BK, (0, 0, .27)); torus(.155, .012, mat('#c9ccd4', .3), BK, (0, 0, .28), (math.pi/2, 0, 0)); plane(.2, .1, sign('GRÜN', .2, .1, '#f4f1ea', '#25a83c'), BK, (0, -.158, .15)); DR = [ball(.016, GP, nu=10) for _ in range(5)]
    for x, y, r in ((.1, -.35, .13), (.6, -.45, .09), (-.25, -.2, .1)): ball(r, GP, None, (x, y, .003), (1, .8, .04))
    for x, z, r in ((-.09, 1.08, .035), (.1, .95, .045), (.02, 1.15, .02)): ball(r, GP, g.root, (x, -.150, z), (1, .25, 1))
    def u(T):
        s['upd'](T); w = math.sin(T*6); root = V((.02, .15, 0)); h = V((.235, -.20, 1.33+.06*w)); g.pose(root, 0, rh=h, lh=(-.32, -.15, 1.12+.03*math.sin(T*3)), ldir=(-.4, -.4, .6), rdir=(-.5, .0, .85), curl=(.15, .8), rhint=(1, .1, -.3), head=(-.03, -.12+.05*w, .1), look=(.35, .1), brow=.9, browtilt=.3, mouth=.18, smile=.35, blink=blink(T, .6))
        br.location = root+h+V((-.03, -.045, .04)); br.rotation_euler = (0, -.62, 0)
        for i, q in enumerate(DR): p = (T*.9+i*.2) % 1; q.location = root+V((.17+.02*i, -.24, 1.3-1.25*p*p)); sg = sanft(p, .1, 2); q.scale = (.8*sg, .8*sg, 1.3*sg); vis(q, p < .95)
        c.set((.05, -2.35, 1.35), (.05, .1, 1.16), 33)
    return u
