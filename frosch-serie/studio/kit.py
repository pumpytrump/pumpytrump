"""3D building kit: materials, primitives, characters. x=right, y=away from camera, z=up."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector as V, Matrix, Euler, noise
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.environ.get('TEXDIR', '/tmp/frosch_tex'); os.makedirs(TEX, exist_ok=True)
FONT = os.path.join(HERE, '../fonts/Barlow-%s.ttf')
def font(s, w='Black'): return ImageFont.truetype(FONT % w, s)
def hexc(h, a=1):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c)+(a,)

# ---------- materials ----------
_m = {}
def mat(col, rough=.6, bump=0, scale=30, col2=None, emit=0, metal=0, sss=0, kind='noise', stretch=None):
    k = (col, rough, bump, scale, col2, emit, metal, sss, kind, stretch)
    if k in _m: return _m[k]
    m = bpy.data.materials.new(col); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = hexc(col); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if sss: p.inputs['Coat Weight'].default_value = .08
    if emit:
        p.inputs['Emission Color'].default_value = hexc(col); p.inputs['Emission Strength'].default_value = emit
    if bump or col2:
        tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
        if stretch: mp.inputs['Scale'].default_value = stretch
        l.new(tc.outputs['Object'], mp.inputs['Vector'])
        if kind == 'brick':
            t = n.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value = scale
            t.inputs['Color1'].default_value = hexc(col); t.inputs['Color2'].default_value = hexc(col2)
            t.inputs['Mortar'].default_value = hexc('#cbbfae' if metal == 0 else col)
            t.inputs['Mortar Size'].default_value = .018
            l.new(t.outputs['Color'], p.inputs['Base Color']); fac = t.outputs['Fac']; bump = -bump
        else:
            t = n.new('ShaderNodeTexVoronoi' if kind == 'voronoi' else 'ShaderNodeTexNoise')
            t.inputs['Scale'].default_value = scale
            fac = t.outputs[0]
            if col2:
                r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexc(col); r.color_ramp.elements[1].color = hexc(col2)
                r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .65
                l.new(fac, r.inputs[0]); l.new(r.outputs[0], p.inputs['Base Color'])
        l.new(mp.outputs[0], t.inputs['Vector'])
        if bump:
            b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = abs(bump); b.inputs['Distance'].default_value = .02
            b.invert = bump < 0
            l.new(fac, b.inputs['Height']); l.new(b.outputs[0], p.inputs['Normal'])
    _m[k] = m; return m
def imgmat(path, emit=0, alpha=True, rough=.6):
    m = bpy.data.materials.new('img'); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    l.new(t.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    if alpha: l.new(t.outputs[1], p.inputs['Alpha'])
    if emit: l.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    return m
skin = lambda c: mat(c, .5, .12, 60, sss=1)
cloth = lambda c: mat(c, .8, .25, 140)

# ---------- objects ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()
def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def empty(parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new('e', None); o.location = loc; o.rotation_mode = 'XYZ'; return link(o, parent)
def mesh(verts, faces, m, parent=None, loc=(0, 0, 0), smooth=True, rot=(0, 0, 0), scale=(1, 1, 1)):
    me = bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in verts], [], faces)
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    me.materials.append(m)
    o = bpy.data.objects.new('o', me); o.location = loc; o.rotation_euler = rot; o.scale = scale
    return link(o, parent)
def grid(fn, nu, nv, wrap=True):
    vs = [fn(i/nu, j/nv) for j in range(nv+1) for i in range(nu if wrap else nu+1)]
    w = nu if wrap else nu+1
    fs = [(j*w+i, j*w+(i+1) % w, (j+1)*w+(i+1) % w, (j+1)*w+i) for j in range(nv) for i in range(nu)]
    return vs, fs
def ball(r, m, parent=None, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), nu=28, cut=None):
    lo, hi = cut or (0, 1)
    def f(u, v):
        a, b = u*2*math.pi, math.pi*(lo+(hi-lo)*v)
        return (r*math.sin(b)*math.cos(a), r*math.sin(b)*math.sin(a), r*math.cos(b))
    return mesh(*grid(f, nu, nu*2//3), m, parent, loc, True, rot, scale)
def lathe(prof, m, parent=None, loc=(0, 0, 0), sy=1, nu=36, ridges=0, amp=0, n=24, shift=None):
    """prof: [(z, r)...] smooth interpolated"""
    zs = np.array([p[0] for p in prof]); rs = np.array([p[1] for p in prof]); t = np.linspace(0, 1, len(prof))
    def f(u, v):
        s = v*v*(3-2*v)*0+v
        z = np.interp(s, t, zs); r = np.interp(s, t, rs); a = u*2*math.pi
        r *= 1+amp*math.sin(ridges*a)
        return (r*math.cos(a), r*math.sin(a)*sy, z)
    o = mesh(*grid(f, max(nu, ridges*4), n if n % (len(prof)-1) == 0 else (len(prof)-1)*max(1, round(n/(len(prof)-1)))), m, parent, loc)
    md = o.modifiers.new('s', 'SMOOTH'); md.iterations = 4; md.factor = .5
    return o
def box(size, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bev=.01):
    x, y, z = [s/2 for s in size]
    vs = [(a*x, b*y, c*z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(vs, fs, m, parent, loc, False, rot)
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(size)*.45); b.segments = 2
    return o
def cyl(r, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, nu=24):
    r2 = r if r2 is None else r2; e = min(r, h)*.12
    pr = [(-h/2, 0), (-h/2, r-e), (-h/2+e, r), (h/2-e, r2), (h/2, max(r2-e, 0)), (h/2, 0)]
    def f(u, v):
        z, q = pr[round(v*5)]; return (q*math.cos(u*2*math.pi), q*math.sin(u*2*math.pi), z)
    o = mesh(*grid(f, nu, 5), m, parent, loc, True, rot)
    return o
def aim(o, a, b):
    """put a +z capsule so it starts at a and points at b (local space)"""
    d = V(b)-V(a); q = d.to_track_quat('Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.location = a
def caps(r0, r1, L, m, parent=None, nu=20, bulge=0):
    def f(u, v):
        a = u*2*math.pi
        if v < .25: b = v/.25*math.pi/2; z = -r0*math.cos(b); r = r0*math.sin(b)
        elif v > .75: b = (v-.75)/.25*math.pi/2; z = L+r1*math.sin(b); r = r1*math.cos(b)
        else:
            s = (v-.25)/.5; z = L*s; r = r0+(r1-r0)*s+bulge*math.sin(s*math.pi)
        return (r*math.cos(a), r*math.sin(a), z)
    return mesh(*grid(f, nu, 16), m, parent)
def rod(a, b, r, m, parent=None, r1=None, nu=12):
    o = caps(r, r if r1 is None else r1, (V(b)-V(a)).length, m, parent, nu); aim(o, a, b); return o
def tube(pts, rad, m, parent=None, nu=16, ridges=0, amp=0):
    """smooth tapered tube through pts; rad = list of radii"""
    pts = [V(p) for p in pts]; n = len(pts); N = (n-1)*6; out = []
    def cr(i, s):
        p = [pts[max(0, min(n-1, k))] for k in (i-1, i, i+1, i+2)]
        return .5*((2*p[1])+(p[2]-p[0])*s+(2*p[0]-5*p[1]+4*p[2]-p[3])*s*s+(3*p[1]-p[0]-3*p[2]+p[3])*s**3)
    C = [cr(min(int(k/6), n-2), k/6-min(int(k/6), n-2)) for k in range(N+1)]
    R = np.interp(np.linspace(0, n-1, N+1), range(n), rad)
    nu = max(nu, ridges*4); up = V((.3, 1, .2)); vs = []
    for k, c in enumerate(C):
        d = (C[min(k+1, N)]-C[max(k-1, 0)]).normalized(); s = d.cross(up).normalized(); w = d.cross(s); up = -w if (-w).dot(up) > 0 else w
        s = d.cross(up).normalized(); w = up
        for i in range(nu):
            a = i/nu*2*math.pi; r = R[k]*(1+amp*math.sin(ridges*a)); vs.append(c+s*r*math.cos(a)+w*r*math.sin(a))
    fs = [(k*nu+i, k*nu+(i+1) % nu, (k+1)*nu+(i+1) % nu, (k+1)*nu+i) for k in range(N) for i in range(nu)]
    fs += [tuple(range(nu))[::-1], tuple(N*nu+i for i in range(nu))]
    return mesh(vs, fs, m, parent)
def plane(w, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """lies in XZ, facing -y, with UVs"""
    o = mesh([(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [(0, 1, 2, 3)], m, parent, loc, False, rot)
    uv = o.data.uv_layers.new(); 
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    return o
def wrapdecal(img, w, h, prof_r, sy, m, parent, z, off=.012, y0=0):
    """decal curved over a lathe body (front = -y)"""
    def f(u, v):
        x = (u-.5)*w; zz = z+(v-.5)*h; r = prof_r(zz)+off; s = max(-.98, min(.98, x/r))
        return (x, -r*math.sqrt(1-s*s)*sy+y0, zz)
    vs, fs = grid(f, 24, 16, wrap=False); o = mesh(vs, fs, m, parent); uv = o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices:
            i = o.data.loops[li].vertex_index; uv.data[li].uv = ((i % 25)/24, (i//25)/16)
    return o
_tx = [0]
def paint(w, h, fn, bg=(0, 0, 0, 0), name=None, teil=1):   # teil=2: doppelt gross gemalt, dann verkleinert = glatte Kanten
    im = Image.new('RGBA', (w, h), bg); fn(ImageDraw.Draw(im), im); im = im.reduce(teil) if teil > 1 else im; _tx[0] += 1
    p = f'{TEX}/{os.getpid()}_{_tx[0]}.png'; im.save(p); return p
def sign(lines, w, h, bg='#ffffff', fg='#111111', size=None, border=None, px=700):
    """lines: str or list of (text, colour, rel size)"""
    if isinstance(lines, str): lines = [(s, fg, 1) for s in lines.split('\n')]
    H = int(px*h/w)
    def f(d, im):
        if border: d.rectangle([px*.02, px*.02, px*.98, H-px*.02], outline=border, width=int(px*.025))
        tot = sum(l[2] for l in lines); s = H*.8/tot
        for t, c, r in lines: s = min(s, px*.86/max(font(100).getlength(t)/100, .01)/r)
        y = H/2-s*tot/2
        for t, c, r in lines:
            F, cy = font(int(s*r)), y+s*r/2; y += s*r
            if '◄' not in t: d.text((px/2, cy), t, fill=c, font=F, anchor='mm'); continue
            x = px/2-F.getlength(t)/2; t = t.replace('◄', ''); q = s*r*.5; d.text((x, cy), t, fill=c, font=F, anchor='lm'); x += F.getlength(t); d.polygon([(x, cy), (x+q, cy-q*.62), (x+q, cy+q*.62)], fill=c)  # Pfeil: fehlt in der Schrift
    return imgmat(paint(px, H, f, bg if isinstance(bg, tuple) else tuple(int(bg[i:i+2], 16) for i in (1, 3, 5))+(255,)), alpha=isinstance(bg, tuple))
def light(loc, target, power, size=2, col='#ffffff', kind='AREA'):
    d = bpy.data.lights.new('l', kind); d.energy = power; d.color = hexc(col)[:3]
    if kind == 'AREA': d.size = size
    else: d.shadow_soft_size = size
    o = link(bpy.data.objects.new('l', d)); o.location = loc
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (V(target)-V(loc)).to_track_quat('-Z', 'Y'); return o
def world(col, s):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    b = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); b.inputs[0].default_value = hexc(col); b.inputs[1].default_value = s
class Cam:
    def __init__(s, lens=35):
        d = bpy.data.cameras.new('c'); d.lens = lens; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; s.d = d
        s.o = link(bpy.data.objects.new('c', d)); s.o.rotation_mode = 'QUATERNION'; bpy.context.scene.camera = s.o
    def set(s, loc, tgt, lens=None, roll=0):
        s.o.location = loc; q = (V(tgt)-V(loc)).to_track_quat('-Z', 'Y')
        s.o.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion()
        if lens: s.d.lens = lens
def sanft(p, r=.12, e=1): return max(.001, min(1, p/r, (e-p)/r))   # Teilchen wachsen weich an und verschwinden weich
def ease(t, a=0, b=1):
    x = max(0, min(1, (t-a)/(b-a))) if b != a else float(t >= a); return x*x*(3-2*x)
def lerp(a, b, k):
    if isinstance(a, (int, float)): return a+(b-a)*k
    return tuple(x+(y-x)*k for x, y in zip(a, b))
def pop(t, a, d=.3):
    x = (t-a)/d
    return 0 if x <= 0 else 1 if x >= 1 else 1+2.7*(x-1)**3+1.7*(x-1)**2
def ik(a, c, l1, l2, hint):
    a, c = V(a), V(c); d = c-a; L = max(min(d.length, (l1+l2)*.999), abs(l1-l2)*1.01+1e-4); d.normalize(); c = a+d*L
    x = (l1*l1-l2*l2+L*L)/(2*L); h = math.sqrt(max(l1*l1-x*x, 0)); hv = V(hint); hv = (hv-d*hv.dot(d))
    hv = hv.normalized() if hv.length > 1e-5 else V((0, 1, 0)); return a+d*x+hv*h, c

# ---------- characters ----------
class Limb:
    def __init__(s, root, l1, l2, r, m1, m2, joint=None):
        s.l1, s.l2 = l1, l2
        s.a = caps(r[0], r[1], l1, m1, root); s.b = caps(r[1], r[2], l2, m2, root, bulge=r[1]*.12)
    def set(s, a, c, hint):
        k, c = ik(a, c, s.l1, s.l2, hint); aim(s.a, a, k); aim(s.b, k, c); s.k = k; return c
class Hand:
    def __init__(s, root, m, sc=1, nails=None):
        s.e = empty(root); k = sc
        ball(.036*k, m, s.e, (0, 0, .035*k), (1, .55, 1.15))
        s.f = []
        for i, x in enumerate((-.024, -.008, .008, .024)):
            f = empty(s.e, (x*k, 0, .066*k)); L = (.045, .054, .052, .042)[i]*k
            rod((0, 0, 0), (0, 0, L*.55), .0098*k, m, f); g = empty(f, (0, 0, L*.55)); rod((0, 0, 0), (0, 0, L*.6), .0092*k, m, g, .008*k)
            if nails: ball(.0075*k, nails, g, (0, .006*k, L*.62), (1, .6, 1.3), nu=10)
            s.f.append((f, g))
        s.t = empty(s.e, (.03*k, 0, .02*k)); rod((0, 0, 0), (.026*k, -.004, .036*k), .0115*k, m, s.t, .009*k)
        if nails: ball(.0085*k, nails, s.t, (.029*k, .006*k, .042*k), (1, .6, 1.3), nu=10)
    def set(s, p, d, curl=.25, roll=0, mirror=1):
        q = V(d).to_track_quat('Z', 'Y') @ Euler((0, 0, roll)).to_quaternion()
        s.e.rotation_mode = 'QUATERNION'; s.e.rotation_quaternion = q; s.e.location = p; s.e.scale = (mirror, 1, 1)
        for i, (f, g) in enumerate(s.f): f.rotation_euler = (curl*1.1, 0, 0); g.rotation_euler = (curl*1.4, 0, 0)

class Human:
    """hx: colours; style 'mila' | 'torben' | 'extra'"""
    def __init__(s, style, skinc='#e9b08c', hair='#2b1a14', parent=None, top='#6b2fb3', trim='#ffc629', logo=True):
        s.style = style; fem = style != 'torben'; s.root = R = empty(parent); s.t = 0
        sk = skin(skinc); s.sk = sk; TOP = cloth(top); TR = cloth(trim); WH = cloth('#f2efe8'); s.fem = fem
        s.hipz = .84 if fem else .78
        if fem:
            prof = [(.80, .125), (.88, .128), (.98, .098), (1.08, .108), (1.17, .128), (1.24, .118), (1.285, .075), (1.31, .05)]
            s.torso = lathe(prof, TOP, R, sy=.72)
            f = lambda z: np.interp(z, [p[0] for p in prof], [p[1] for p in prof])
            s.skirt = lathe([(.96, .104), (.90, .15), (.80, .20), (.70, .255)], TOP, R, sy=.85, ridges=16, amp=.045)
            lathe([(.725, .247), (.70, .26), (.695, .255)], TR, R, sy=.85, ridges=16, amp=.045); lathe([(.985, .102), (.955, .112), (.94, .113)], TR, R, sy=.76)
            lathe([(1.285, .062), (1.31, .057), (1.335, .054)], TR, R, sy=.9)
            def v(d, im):
                d.line([(20, 10), (200, 250), (380, 10)], fill='#ffc629', width=34)
                d.text((200, 330), 'M', font=font(120), fill='#ffc629', anchor='mm')
            if logo: wrapdecal(None, .17, .17, f, .72, imgmat(paint(400, 400, v)), R, 1.15)
            legm = cloth('#2d1650'); shoe = WH; armm = TOP; r = (.066, .046, .034); rl = (.036, .029, .023); sx = .125; s.L = (.40, .40, .25, .235)
        else:
            SH = cloth('#e8913a'); prof = [(.74, .12), (.82, .15), (.92, .165), (1.02, .15), (1.12, .13), (1.2, .125), (1.26, .09), (1.285, .055)]
            s.torso = lathe(prof, SH, R, sy=.82); f = lambda z: np.interp(z, [p[0] for p in prof], [p[1] for p in prof])
            def st(d, im):
                random.seed(3)
                for i in range(9):
                    x, y, q = random.gauss(120, 34), random.gauss(110, 34), random.uniform(10, 38); d.ellipse([x-q, y-q, x+q, y+q], fill='#8d2f1c')
            wrapdecal(None, .1, .1, f, .82, imgmat(paint(240, 240, st)), R, 1.12).location.x = .0
            # lanyard + badge
            K = mat('#20202a', .5)
            tube([(-.06, .02, 1.28), (-.075, -.1, 1.2), (-.03, -.142, 1.08), (0, -.15, 1.03)], [.006]*4, K, R, 8); tube([(.06, .02, 1.28), (.075, -.1, 1.2), (.03, -.142, 1.08), (0, -.15, 1.03)], [.006]*4, K, R, 8)
            s.karte = box((.055, .012, .075), mat('#7b3fd1', .4), R, (0, -.158, .985)); lathe([(1.25, .072), (1.275, .066), (1.29, .058)], cloth('#c9742a'), R, sy=.85)
            sh = cloth('#3b4a38'); s.pants = lathe([(.82, .152), (.76, .16), (.70, .155), (.66, .10)], sh, R, sy=.82)
            legm = sk; shoe = WH; armm = sk; r = (.058, .044, .034); rl = (.032, .028, .023); sx = .14; s.L = (.375, .37, .245, .235)
        s.sx = sx; s.legs = []; s.arms = []
        for i in (-1, 1):
            g = Limb(R, s.L[0], s.L[1], r, legm, legm); s.legs.append(g)
            if not fem: g.sh = caps(.088, .092, .22, sh, R); g.so = caps(.041, .037, .2, WH, R)
            ft = empty(R); ball(.05, shoe, ft, (0, -.045, .0), (.82, 1.75, .72)); g.ft = ft
            a = Limb(R, s.L[2], s.L[3], rl, armm, armm); s.arms.append(a)
            if not fem: a.sl = caps(.052, .062, .11, cloth('#e8913a'), R)
            a.h = Hand(R, sk, 1.05 if fem else 1.12, mat('#ffc629', .3) if style == 'mila' else None)
        # head
        s.neck = rod((0, 0, 1.24), (0, 0, 1.38), .042 if fem else .038, sk, R); s.head = H = empty(R, (0, 0, 1.36 if fem else 1.35)); s.head.rotation_mode = 'XYZ'
        hz = .155; s.hz = hz
        def hd(u, v):
            a, b = u*2*math.pi, math.pi*v; z = math.cos(b); r = math.sin(b)
            jaw = 1-(.30 if fem else .16)*max(0, -z)**1.2-(.06*max(0, z)); x = r*math.cos(a)*.138*jaw; y = r*math.sin(a)*.145*(1-.12*max(0, -z)); return (x, y, z*(.17 if fem else .185)+hz)
        mesh(*grid(hd, 40, 30), sk, H)
        for i in (-1, 1): ball(.032, sk, H, (i*.137, .01, hz-.005), (.45, .8, 1.15))
        s.eyes = []; s.hl = []; s.wimpern = []; ez = hz+.022; ex = .055; er = .037 if fem else .041; WHI = mat('#fbfaf5', .15)
        irc = mat({'mila': '#3f8f4f', 'torben': '#4a7fb5'}.get(style, '#5a3620'), .15); BL = mat('#0c0a0c', .1)
        lid = mat('#8a4fc7', .5) if style == 'mila' else skin(skinc if fem else '#c98f78')
        for i in (-1, 1):
            e = empty(H, (i*ex, -.108, ez)); ball(er, WHI, e, scale=(1, .8, 1.12)); q = empty(e); q.rotation_mode = 'XYZ'
            ball(er*.52, irc, q, (0, -er*.60, 0), (1, .5, 1), nu=20); ball(er*.30, BL, q, (0, -er*.80, 0), (1, .32, 1), nu=20); s.hl.append(ball(er*.13, mat('#ffffff', .1, emit=1.5), q, (er*.2, -er*.855, er*.22), (1, .3, 1), nu=16)); s.er = er
            e2 = empty(e); e2.scale = (1, .84, 1.12)   # Lider drehen sich innerhalb der Augenform, so kann der Augapfel nie durchstossen
            up = empty(e2); up.rotation_mode = 'XYZ'; ball(er*1.09, lid, up, cut=(0, .5)); lo = empty(e2); lo.rotation_mode = 'XYZ'; ball(er*1.07, lid if not fem else sk, lo, cut=(.5, 1))
            if fem:
                for k in range(5):
                    a = (-.7+k*.35); wi = empty(up, (math.sin(a)*er*1.02, -math.cos(a)*er*1.07, 0)); wi.rotation_mode = 'XYZ'; s.wimpern.append((i, wi)); rod((0, 0, 0), (math.sin(a)*er*.33+i*.004, -math.cos(a)*er*.53, .011), .0028, BL, wi, .001, 6)
            br = tube([(-.032*1, -.004, -.004), (0, -.012, .006), (.032, -.002, 0)], [.004, .0075 if fem else .011, .004], mat(hair, .7), empty(H, (i*ex, -.137, ez+er*1.55)), 8).parent; br.rotation_mode = 'XYZ'; br['z0'] = br.location.z
            s.eyes.append((q, up, lo, br, i))
        if fem: ball(.016, sk, H, (0, -.152, hz-.03), (1, 1.2, .85)); ball(.011, sk, H, (0, -.148, hz-.012), (.9, 1, 2))
        else:
            ball(.027, skin('#dd9076'), H, (0, -.17, hz-.035), (1, 1.5, .95)); ball(.017, sk, H, (0, -.15, hz-.005), (.9, 1, 2.1))
        for i in (-1, 1): ball(.03, mat({'mila':'#c9674f','extra':skinc}.get(style,'#e59a80'), .6), H, (i*.075, -.098, hz-.04), (1, .5, .72))
        s.mouth = mo = empty(H, (0, -.128, hz-.085)); lipc = mat('#c93a5c', .3) if style == 'mila' else skin('#c9705c')
        s.mi = ball(.03, mat('#4a1018', .5), mo, (0, .004, 0), (1, .5, .5)); s.teeth = box((.04, .012, .012), WHI, mo, (0, -.004, .009), bev=.004); s.tong = ball(.018, mat('#e0606a', .4), mo, (0, -.002, -.012), (1, .6, .5))
        n = 24; tor = grid(lambda u, v: ((.032+.0062*math.cos(v*6.283))*math.cos(u*6.283), .006*math.sin(v*6.283), (.032+.0062*math.cos(v*6.283))*math.sin(u*6.283)), n, 8); s.lips = mesh(*tor, lipc, mo)
        s._hair(H, hair, hz)
        s.pose()
    def _hair(s, H, col, hz):
        m = mat(col, .42, .35, 16, stretch=(6, 6, .6)); st = s.style
        def capf(front, low, back, ridg, amp, k=1.1):
            def f(u, v):
                a = u*2*math.pi; fr = max(0, -math.sin(a)); side = abs(math.cos(a))
                lim = back+(low-back)*0; lim = (front if fr > .55 else low if side > .83 else back) if False else back+(front-back)*(ease(-math.sin(a), -.1, .75))
                b = v*lim*math.pi; r = k*(1+amp*math.sin(ridg*a+2*math.sin(v*3)))
                return (math.sin(b)*math.cos(a)*.142*r, math.sin(b)*math.sin(a)*.152*r+.006, math.cos(b)*.176*r+hz)
            return mesh(*grid(f, ridg*4, 22), m, H)
        if st == 'mila':      # sleek dark hair, side-swept fringe, two space buns
            capf(.29, .5, .66, 26, .012); GO = mat('#ffc629', .3)
            for i in (-1, 1):
                b = empty(H, (i*.105, .03, hz+.17)); b.rotation_euler = (0, i*.55, 0)
                for k in range(5): ball(.062-.004*k, m, b, (.012*math.cos(k*2.2), .012*math.sin(k*2.2), .018*k), (1.05, 1.05, .55), (0, .1*k, k))
                mesh(*grid(lambda u, v: ((.043+.012*math.cos(v*6.28))*math.cos(u*6.28), (.043+.012*math.cos(v*6.28))*math.sin(u*6.28), .012*math.sin(v*6.28)-.018), 20, 8), GO, b)
                tube([(i*.10, -.105, hz+.115), (i*.142, -.105, hz+.03), (i*.15, -.085, hz-.07), (i*.128, -.09, hz-.15)], [.012, .02, .015, .002], m, H, ridges=5, amp=.08)
            for k in range(7):
                x = -.095+k*.026; tube([(x*.6+.03, -.06, hz+.185), (x, -.125, hz+.135), (x-.028, -.142, hz+.082-.006*k)], [.016, .021, .004], m, H, ridges=4, amp=.1)
        elif st == 'torben':  # ginger mushroom mop under round glasses
            random.seed(5); capf(.30, .5, .60, 18, .05, 1.12)
            for k in range(46):
                a = random.uniform(0, 6.283); b = random.uniform(.05, .30 if math.sin(a) < -.1 else .62)*math.pi; p = V((math.sin(b)*math.cos(a)*.158, math.sin(b)*math.sin(a)*.165, math.cos(b)*.2+hz))
                ball(random.uniform(.030, .046), m, H, p, (1, 1, .8), (a, b, 0), nu=14)
            G = mat('#22222a', .25)
            for i in (-1, 1): mesh(*grid(lambda u, v: ((.049+.0045*math.cos(v*6.28))*math.cos(u*6.28), .0045*math.sin(v*6.28), (.049+.0045*math.cos(v*6.28))*math.sin(u*6.28)*1.05), 28, 8), G, H, (i*.057, -.158, hz+.018)); rod((i*.105, -.156, hz+.025), (i*.142, -.01, hz+.02), .004, G, H)
            rod((-.01, -.162, hz+.03), (.01, -.162, hz+.03), .004, G, H); ball(.012, mat('#f3efe6', .8), H, (0, -.164, hz+.031), (1.1, .5, .8))
            random.seed(8)
            for k in range(90):   # stubble
                a = random.uniform(-1.15, 1.15); z = random.uniform(-.155, -.075); w = .138*(1-.16*max(0, -z/.185)**1.2)*math.sqrt(max(0, 1-(z/.185)**2)); q = .145*(1-.12*max(0, -z/.185))*math.sqrt(max(0, 1-(z/.185)**2))
                if abs(math.sin(a)*w) < .036 and z > -.115: continue
                ball(.0021, mat('#a8552a', .8), H, (math.sin(a)*w, -math.cos(a)*q-.001, hz+z), nu=6)
        else:
            capf(.30, .5, .66, 22, .02); 
            tube([(0, .1, hz+.15), (0, .2, hz+.17), (0, .24, hz+.02), (0, .2, hz-.14)], [.03, .055, .05, .006], m, H, ridges=7, amp=.09); 
            mesh(*grid(lambda u, v: ((.032+.012*math.cos(v*6.28))*math.cos(u*6.28), .012*math.sin(v*6.28)+.125, (.032+.012*math.cos(v*6.28))*math.sin(u*6.28)+hz+.155), 18, 8), mat('#ffc629', .4), H)
    def pose(s, pos=None, yaw=None, lh=None, rh=None, lf=None, rf=None, head=(0, 0, 0), look=(0, 0), blink=0, brow=0, mouth=.0, smile=0, curl=(.3, .3), ldir=None, rdir=None, lroll=0, rroll=0, lhint=None, rhint=None, lean=(0, 0), lknee=(0, -1, 0), rknee=(0, -1, 0), browtilt=0):
        """l/r = screen left/right when facing the camera. local coords, facing -y"""
        if pos is not None: s.root.location = pos
        if yaw is not None: s.root.rotation_euler = (lean[0], lean[1], yaw)
        hands = (lh or (-s.sx-.06, -.03, .78), rh or (s.sx+.06, -.03, .78)); feet = (lf or (-.085, 0, .04), rf or (.085, 0, .04))
        for j, i in enumerate((-1, 1)):
            g = s.legs[j]; hip = (i*.078, 0, s.hipz-.03); c = g.set(hip, V(feet[j])+V((0, 0, .03)), (lknee, rknee)[j]); g.ft.location = c-V((0, 0, .03)); d = (c-g.k); g.ft.rotation_euler = (math.atan2(-d.y, -d.z)*.9 if d.z < 0 else 1.2, 0, i*.12)
            if not s.fem: aim(g.sh, hip, g.k); aim(g.so, c, g.k)
            a = s.arms[j]; sh = V((i*s.sx, 0, 1.225 if s.fem else 1.2)); hint = (lhint, rhint)[j] or (i*.6, .6, -.5); c = a.set(sh, hands[j], hint); d = (ldir, rdir)[j]
            a.h.set(c, d if d else c-a.k, curl[j], (lroll, rroll)[j], -i)
            if not s.fem: aim(a.sl, sh, a.k)
        s.head.rotation_euler = head
        blink = max(0, min(1, blink))   # Blinzeln + halb geschlossen darf nie ueber 'ganz zu' hinausdrehen
        for q, up, lo, br, i in s.eyes:
            q.rotation_euler = (-look[1], 0, look[0]); th, tl = (-.42+blink*1.5, .75-blink*.6) if s.fem else (-.55+blink*1.55, .55-blink*.5)
            up.rotation_euler = (math.atan(.75*math.tan(th)), 0, 0); lo.rotation_euler = (math.atan(.75*math.tan(tl)), 0, 0)
            for j, wi in s.wimpern:   # Wimpern stehen bei geschlossenem Auge nach vorn, nicht in die Wange
                if j == i: wi.rotation_euler = (-.75*max(0, th), 0, 0)
            el = min(.252, -th-.17-look[1]); z = max(.001, min(1, (tl-th-.1)/.35)); s.hl[i > 0].location = (s.er*.2, -s.er*.883*math.cos(el), s.er*.883*math.sin(el)); s.hl[i > 0].scale = (z, .3, z)   # Lichtpunkt bleibt unter dem Lid und verschwindet, wenn das Auge zugeht
            br.location.z = br['z0']+brow*.018; br.rotation_euler = (0, i*browtilt, 0)
        mo = max(mouth, 0); w = 1+smile*.5-mo*.15; h = .13+mo*.85
        s.lips.scale = (w, 1, h+.05); s.mi.scale = (w, .4, max(h, .05)); s.tong.scale = (w, .5, max(h*.7-.1, .01)); s.tong.location.z = -.02*h; s.teeth.scale = (w*.9, 1, 1 if mo > .18 or smile > .4 else .01); s.teeth.location.z = .020*h
    def show(s, v):
        for o in [s.root]+list(s.root.children_recursive): o.hide_render = not v

FG, FG2, BELLY = '#4fae3a', '#2f8a2c', '#d9e58a'
def plush(c=FG, c2=FG2): return mat(c, .95, .9, 55, c2)
def froghead(parent, sc=1):
    H = empty(parent); H.scale = (sc,)*3; P = plush(); B = mat(BELLY, .95, .8, 60, '#c6d470')
    def f(u, v):
        a, b = u*2*math.pi, math.pi*v; z = math.cos(b); r = math.sin(b); return (r*math.cos(a)*(.34+.03*max(0, -z)), r*math.sin(a)*.27, z*.215+.2)
    mesh(*grid(f, 44, 30), P, H)
    def g(u, v):   # pale jaw
        a, b = u*2*math.pi, math.pi*(.52+.48*v); z = math.cos(b); r = math.sin(b); return (r*math.cos(a)*.352, r*math.sin(a)*.284, z*.222+.196)
    mesh(*grid(g, 44, 14), B, H)
    pts = []
    for k in range(9):
        a = -2.62+k*(2.1/8); pts.append((math.cos(a)*.355, math.sin(a)*.288, .19+.035*((k-4)/4)**2-.01))
    tube(pts, [.004]+[.0105]*7+[.004], mat('#14240f', .8), H, 8)
    for i in (-1, 1):
        ball(.1, P, H, (i*.17, -.05, .39)); ball(.076, mat('#f6f3e2', .3), H, (i*.175, -.092, .405)); ball(.042, mat('#101014', .25, .6, 90, kind='voronoi'), H, (i*.172, -.146, .408), (1, .7, 1.1)); ball(.013, mat('#ffffff', .1, emit=1.5), H, (i*.172+.016, -.172, .428), nu=10)
        ball(.012, mat('#1d5a1c', .9), H, (i*.035, -.262, .275), (1, .5, .8), nu=10); ball(.05, mat('#f2a3a0', .9), H, (i*.25, -.19, .235), (1, .35, .65), (0, 0, i*.75))
    C = empty(H, (.03, .0, .405)); C.rotation_euler = (0, .16, 0); GO = mat('#ffc21c', .22, metal=.85); pr = 7; n = 70
    def cr(u, v): a = u*2*math.pi; top = .06+.075*abs(((u*pr) % 1)-.5)*2; r = .115+.02*v; return (r*math.cos(a), r*math.sin(a), v*top)
    o = mesh(*grid(cr, n, 6), GO, C); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .012
    for k in range(pr): a = (k/pr)*2*math.pi; ball(.016, mat('#e8285a', .2) if k % 2 else GO, C, (.137*math.cos(a), .137*math.sin(a), .142), nu=12)
    return H
class Frog:
    H = 1.97
    def __init__(s, parent=None, dirty=False, legs=True):
        s.root = R = empty(parent); P = plush(); J = cloth('#6b2fb3'); T = cloth('#ffc629')
        s.z = 1.36
        prof = [(.62, .2), (.68, .30), (.80, .345), (.95, .34), (1.1, .315), (1.25, .28), (1.36, .22), (1.42, .15)]; s.f = lambda z: np.interp(z, [p[0] for p in prof], [p[1] for p in prof])
        s.body = lathe([(z, r*.985) for z, r in prof], P, R, sy=.82); lathe([(.80, .357), (.95, .352), (1.1, .327), (1.25, .292), (1.35, .235)], J, R, sy=.82); lathe([(.785, .362), (.80, .368), (.825, .364)], T, R, sy=.82); lathe([(1.33, .245), (1.355, .238), (1.37, .22)], T, R, sy=.82)
        lathe([(.79, .356), (.72, .366), (.64, .352), (.60, .28)], J, R, sy=.82)
        def tx(d, im):
            d.text((400, 90), 'UNI MOORSTADT', font=font(88), fill='#ffc629', anchor='mm'); d.text((400, 260), 'QUAKI 00', font=font(170), fill='#ffc629', anchor='mm')
        wrapdecal(None, .46, .23, s.f, .82, imgmat(paint(800, 400, tx)), R, 1.09, off=.03)
        s.legs = []; s.arms = []
        for i in (-1, 1):
            g = Limb(R, .3, .3, (.135, .115, .095), P, P); s.legs.append(g); g.jr = caps(.165, .158, .14, J, R)
            ft = empty(R); g.ft = ft; ball(.12, P, ft, (0, -.06, .05), (1, 1.35, .5))
            for k in (-1, 0, 1): tube([(k*.03, -.1, .045), (k*.1, -.22, .04), (k*.13, -.27, .03)], [.06, .045, .05], P, ft, 14); ball(.052, mat('#b8d957', .9, .6, 60), ft, (k*.135, -.285, .035), (1, 1, .8))
            a = Limb(R, .32, .30, (.1, .09, .08), P, P); s.arms.append(a); h = empty(R); a.h = h; ball(.085, P, h, (0, 0, .04), (1.05, .7, 1.1))
            for k in (-1.5, -.5, .5, 1.5): rod((k*.03, 0, .08), (k*.052, 0, .165-.012*abs(k)), .027, P, h); ball(.034, mat('#b8d957', .9, .6, 60), h, (k*.054, 0, .175-.012*abs(k)))
        s.head = froghead(R); s.head.location = (0, 0, s.z); s.head.rotation_mode = 'XYZ'
        if dirty: s._dirt()
        s.pose()
    def _dirt(s):
        CH = mat('#f0b51e', .3); random.seed(2)
        for x, z in ((-.12, .92), (.17, 1.28)):
            r = s.f(z)+.03; y = -math.sqrt(max(r*r-x*x, .001))*.82
            ball(.04, CH, s.root, (x, y, z), (1, .4, .9)); ball(.02, CH, s.root, (x+.02, y-.004, z-.045), (.7, .4, 1.9))
    def pose(s, pos=None, yaw=None, lh=None, rh=None, lf=None, rf=None, head=(0, 0, 0), lhint=None, rhint=None, lean=(0, 0)):
        if pos is not None: s.root.location = pos
        if yaw is not None: s.root.rotation_euler = (lean[0], lean[1], yaw)
        hs = (lh or (-.46, -.08, .72), rh or (.46, -.08, .72)); fs = (lf or (-.17, 0, .06), rf or (.17, 0, .06))
        for j, i in enumerate((-1, 1)):
            g = s.legs[j]; hip = (i*.16, 0, .66); c = g.set(hip, fs[j], (0, -1, 0)); g.ft.location = c-V((0, 0, .06)); g.ft.rotation_euler = (0, 0, i*.2); aim(g.jr, hip, g.k)
            a = s.arms[j]; c = a.set((i*.27, 0, 1.24), hs[j], (lhint, rhint)[j] or (i*.8, .5, -.2)); d = c-a.k; a.h.rotation_mode = 'QUATERNION'; a.h.rotation_quaternion = d.to_track_quat('Z', 'Y'); a.h.location = c
        s.head.rotation_euler = head
