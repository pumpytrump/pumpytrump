from kit import *
PU, YE, TEAL = '#5a2a9c', '#ffc629', '#1f7f78'
def print_img(col=(70, 110, 40, 210)):
    def f(d, im):
        d.ellipse([90, 150, 210, 270], fill=col)
        for a in (-38, 0, 38):
            x, y = 150+math.sin(math.radians(a))*120, 190-math.cos(math.radians(a))*130; d.line([(150, 200), (x, y)], fill=col, width=34); d.ellipse([x-27, y-27, x+27, y+27], fill=col)
    return imgmat(paint(300, 300, f))
def floorprint(m, x, y, a, s=.26, z=.004): return plane(s, s, m, None, (x, y, z), (-math.pi/2, 0, a))
def crowd_person(col, sk):
    o = lathe([(0, .16), (.2, .2), (.42, .17), (.52, .06)], mat(col, .8), None, (0, 0, 0), nu=10, n=6); h = ball(.125, mat(sk, .6), None, (0, 0, .63), nu=12); hr = ball(.132, mat(random.choice(['#2a1a12', '#6b4020', '#d7a94c', '#14100f', '#8a3a1c']), .7), None, (0, .015, .655), nu=12)
    e = [ball(.018, mat('#111111', .4), None, (i*.045, -.115, .65), nu=6) for i in (-1, 1)]; o.modifiers.clear()
    with bpy.context.temp_override(active_object=o, selected_editable_objects=[o, h, hr]+e, object=o, selected_objects=[o, h, hr]+e): bpy.ops.object.join()
    o.hide_render = True; return o.data
def arena(hoop=True):
    random.seed(1)
    def fl(d, im):
        for y in range(0, 1600, 25):
            for x in range(-(y*37 % 300), 1600, 300):
                k = random.randint(-10, 10); d.rectangle([x*4, y*4, x*4+1199, y*4+99], fill=(214+k, 150+k, 84+k, 255), outline=(176, 116, 62, 255), width=4)
        w = '#fff6e4'; q = lambda *p: [4*v for v in p]; d.ellipse(q(500, 500, 1100, 1100), fill=PU, outline=w, width=48); d.ellipse(q(690, 690, 910, 910), fill=YE); d.line(q(0, 800, 1600, 800), fill=w, width=48); d.rectangle(q(60, 60, 1540, 1540), outline=w, width=48)
    f = plane(14, 14, imgmat(paint(6400, 6400, fl, teil=2), alpha=False, rough=.28), None, (0, 1, 0), (-math.pi/2, 0, 0))
    T = [crowd_person(c, k) for c, k in [(PU, '#e9b08c'), (YE, '#8d5a3a'), ('#4fae3a', '#f0c4a4'), (PU, '#c98a62'), ('#f1ede2', '#e9b08c'), (YE, '#5f3a26'), ('#8655c9', '#f0c4a4')]]
    rows = [empty() for _ in range(3)]
    for r in range(8):
        R = 7.6+r*.75; n = 40+r*2
        for k in range(n):
            a = math.radians(8+164*k/(n-1))+random.uniform(-.01, .01); o = bpy.data.objects.new('c', random.choice(T)); link(o, rows[random.randrange(3)]); o.location = (R*math.cos(a), R*math.sin(a)-.5, 1.15+r*.52); o.rotation_euler = (0, 0, a-math.pi/2)
        st = mat('#3a2560' if r % 2 else '#2e1d50', .8)
        mesh(*grid(lambda u, v: ((R-.35+.75*min(1, v*2))*math.cos(u*math.pi), (R-.35+.75*min(1, v*2))*math.sin(u*math.pi)-.5, 1.15+r*.52+(0 if v <= .5 else .52)), 40, 2, False), st, smooth=False)
    def ring(r, z0, z1, m): mesh(*grid(lambda u, v: (r*math.cos(u*math.pi), r*math.sin(u*math.pi)-.5, z0+(z1-z0)*v), 60, 1, False), m)
    ring(7.1, 0, 1.0, mat(PU, .5)); ring(7.08, .95, 1.1, mat(YE, .5)); ring(7.06, .1, .22, mat(YE, .5)); ring(14.2, 4.5, 14, mat('#473a86', .8)); 
    for k in range(9):
        a = math.radians(12+156*k/8); p = (13.9*math.cos(a), 13.9*math.sin(a)-.5, 8.8); box((2.0, .12, 4.2), mat('#7468c4', .5, emit=.35), None, p, (0, 0, a-math.pi/2), .1)
        for q in (-.5, .5): box((.09, .2, 4.3), mat('#cfc8ea', .5), None, (p[0]-.1*math.cos(a)+q*math.sin(a), p[1]-.1*math.sin(a)-q*math.cos(a), 8.8), (0, 0, a-math.pi/2))
    for k in range(13):
        a = math.radians(8+164*k/12); ball(.2, mat('#fff3d0', .3, emit=9), None, (11*math.cos(a), 11*math.sin(a)-.5, 7.6), nu=10)
    for k in range(40):
        a = math.radians(5+170*k/39); mesh([(-.16, 0, 0), (.16, 0, 0), (0, 0, -.32)], [(0, 1, 2)], mat(YE if k % 2 else '#4fae3a', .7), None, (7.0*math.cos(a), 7.0*math.sin(a)-.5, 1.55), False, (0, 0, a-math.pi/2))
    if hoop:
        for sx in (-1, 1):
            h = empty(None, (sx*3.1, 5.3, 0)); cyl(.07, 3, mat(PU, .4), h, (0, .3, 1.5)); box((1.3, .06, .85), mat('#f4f2ee', .3), h, (0, 0, 3)); box((.45, .07, .32), mat('#e8285a', .4), h, (0, -.01, 2.9)); mesh(*grid(lambda u, v: ((.22+.015*math.cos(v*6.28))*math.cos(u*6.28), (.22+.015*math.cos(v*6.28))*math.sin(u*6.28)-.26, .015*math.sin(v*6.28)+2.72), 20, 6), mat('#e8551a', .4), h)
    world('#6a62b8', .38); light((-3.5, -4, 5.5), (0, 0, 1), 520, 2.2, '#ffe2bd'); light((4, -2, 4), (0, 0, 1.2), 230, 2, '#b9a6ff'); light((0, 4.5, 5), (0, 0, 1.4), 420, 1.6, '#fff0d8'); light((0, 1, 7.5), (0, 6, 2.5), 900, 5, '#dcd2ff')
    def bob(t):
        for i, r in enumerate(rows): r.location.z = abs(math.sin(t*7+i*1.9))*.14
    return bob
def corridor():
    W = mat(PU, .7, .6, 2.2, '#4c2288', kind='brick', metal=0); 
    for sx in (-1, 1):
        for y in np.arange(-3, 5, .5):
            for k in range(13): box((.08, .47, .2), mat(random.choice([PU, '#4f2390', '#63309f']) if k > 3 else random.choice([YE, '#f0b71f']), .6), None, (sx*1.75, y+(.25 if k % 2 else 0), .12+k*.225), bev=.015)
        box((.04, 9, 3.2), mat('#2a1550', .9), None, (sx*1.82, 1, 1.5))
        for y in (.3, 2.3): cyl(.09, .16, mat('#fff1c4', .3, emit=6), None, (sx*1.62, y, 2.35)); box((.12, .1, .05), mat('#33333c', .4), None, (sx*1.68, y, 2.46))
    box((3.7, 10, .1), mat('#565266', .22, .1, 6, '#474356'), None, (0, 1, -.05)); box((3.7, 10, .1), mat('#1f1a30', .8), None, (0, 1, 3.05))
    for x in (-1.45, 1.45): box((.05, 9, .004), mat(YE, .6), None, (x, 1, .003), bev=0)
    for x, r in ((-.9, .07), (-.7, .045), (.8, .09)): cyl(r, 9, mat('#7d7a92', .35, metal=.6), None, (x, 1, 2.85), (math.pi/2, 0, 0))
    for x in (-1.35, 1.35): box((.35, .2, 2.9), mat('#e0a81c', .5), None, (x, 4.4, 1.45))
    box((3.1, .24, .4), mat('#e0a81c', .5), None, (0, 4.4, 2.8)); box((2.4, .1, 2.6), mat('#8a70cf', .6, emit=.5), None, (0, 5.6, 1.4))
    box((.62, .45, .45), mat('#3d8f36', .5), None, (-1.3, 1.25, .23), bev=.03); box((.64, .47, .06), mat('#f1ede2', .5), None, (-1.3, 1.25, .36))
    for z in (.35, .85, 1.35):
        box((.5, .5, .03), mat('#30303a', .4), None, (1.42, 1.5, z))
        for k in (-.12, .12): ball(.12, mat('#d8692a', .7, .3, 60), None, (1.42+k, 1.42, z+.14))
    for x in (1.18, 1.66): box((.03, .03, 1.7), mat('#30303a', .4), None, (x, 1.27, .85))
    world('#4b4080', .35); light((-1, -3.2, 2.7), (0, 0, 1), 200, 1.2, '#ffe3bd'); light((1.4, -1.6, 2.6), (0, .2, 1), 45, 1, '#bca8ff'); light((0, 3.6, 2.7), (0, 0, 1.3), 90, 1, '#fff0d0')
def silhouette(root, tape=True):
    """open costume half: dark quilted lining with white cut edge"""
    Q = mat('#6a6e7c', .8, .9, 14, '#9095a6', kind='voronoi'); WH = mat('#eceaf2', .7)
    P = [((0, 0, 1.56), (.33, .21)), ((-.17, 0, 1.75), (.1, .1)), ((.17, 0, 1.75), (.1, .1)), ((0, 0, 1.02), (.34, .40)), ((-.17, 0, .4), (.15, .42)), ((.17, 0, .4), (.15, .42))]
    for (x, y, z), (a, b) in P: ball(1, WH, root, (x, .05, z), (a+.035, .06, b+.035)); ball(1, Q, root, (x, .0, z), (a, .075, b))
    if tape:
        for x, z, r in ((-.1, 1.25, .5), (.12, .95, -.3), (0, .8, .1)): box((.2, .01, .045), WH, root, (x, -.085, z), (0, r, 0), bev=.002)
def stilts(root, x=.17):
    for i in (-1, 1):
        box((.13, .13, .27), mat('#8a8d96', .8, .3, 30), root, (i*x, -.12, .135)); 
        for z in (.05, .135, .22): box((.137, .137, .035), mat('#e8e6ee', .5), root, (i*x, -.12, z), (0, .12*i, 0))
def ant(parent=None, s=1):
    e = empty(parent); e.scale = (s,)*3; B = mat('#17121a', .25)
    for y, r, sc in ((0, .03, (1, 1.1, .9)), (-.052, .027, (1, 1, 1)), (.062, .038, (1, 1.35, 1))): ball(r, B, e, (0, y, .045), sc, nu=14)
    for i in (-1, 1):
        for k in (-1, 0, 1): tube([(0, k*.018, .045), (i*.05, k*.045, .07), (i*.085, k*.07, 0)], [.006, .005, .003], B, e, 6)
        tube([(i*.01, -.07, .06), (i*.025, -.1, .09), (i*.035, -.13, .075)], [.004, .003, .002], B, e, 6); ball(.007, mat('#ffffff', .2), e, (i*.013, -.075, .055), nu=8)
    return e
def trapbox(loc=(-1.02, -.55, 0), rot=.12, house=False):
    e = empty(None, loc); e.rotation_euler = (0, 0, rot); w, d, h = .62, .48, .36; G = '#1e8a4c'
    box((w, d, h), mat(G, .7), e, (0, 0, h/2)); box((.1, d+.006, h+.006), mat('#d8b27a', .5), e, (0, 0, h/2))
    plane(w*.9, h*.72, sign([('AMEISENFALLEN', '#ffffff', 1), ('12 STÜCK', '#ffe14a', .75)], .9, .52, G, border='#ffffff'), e, (0, -d/2-.004, h/2))
    if house:
        X = w/2+.004; WH = mat('#f4efe4', .5); r = (0, 0, math.pi/2)
        box((.012, .17, .15), WH, e, (X, -.08, .075)); cyl(.085, .012, WH, e, (X, -.08, .15), (0, math.pi/2, 0)); box((.016, .135, .15), mat('#ffb93c', .6, emit=1.6), e, (X, -.08, .075)); cyl(.0675, .016, mat('#ffb93c', .6, emit=1.6), e, (X, -.08, .15), (0, math.pi/2, 0))
        box((.02, .12, .12), WH, e, (X, .12, .2)); box((.024, .10, .10), mat('#ffd36b', .5, emit=1.6), e, (X, .12, .2)); box((.028, .012, .1), WH, e, (X, .12, .2)); box((.028, .1, .012), WH, e, (X, .12, .2))
        cyl(.012, .03, mat(YE, .3, metal=.7), e, (X+.012, .02, .235)); ball(.016, mat('#fff2c0', .3, emit=8), e, (X+.014, .02, .213), nu=10)
        d_ = box((.012, .12, .19), mat('#d9343f', .4), e, (X+.06, -.165, .1), (0, 0, .3)); ball(.008, mat(YE, .3), e, (X+.07, -.215, .1), nu=8)
        box((.14, .16, .008), mat('#b0563a', .9), e, (X+.1, -.08, .004))
    return e
def sofa(parent=None):
    e = empty(parent); Y = mat('#f2a91e', .8, .2, 80); box((.13, .2, .06), Y, e, (0, 0, .045), bev=.015); box((.04, .2, .13), Y, e, (-.05, 0, .09), bev=.015)
    for i in (-1, 1): box((.13, .035, .09), Y, e, (0, i*.1, .06), bev=.015)
    box((.03, .07, .06), mat('#2a9d94', .8), e, (-.02, .04, .1), (0, .4, 0), .012); return e
def pizzatower(x=-.62, y=1.25, top=2.86):
    random.seed(4); z = 0; k = 0
    while z < top:
        h = .045; c = random.choice(['#c99a63', '#b98852', '#d6aa72']); r = random.uniform(-.25, .25); ox, oy = math.sin(k*.35)*.03+random.uniform(-.02, .02), random.uniform(-.02, .02)
        box((.38, .38, h*.92), mat(c, .8), None, (x+ox, y+oy, z+h/2), (0, random.uniform(-.02, .02), r), .006)
        if k % 2: ball(.022, mat('#b8322a', .6), None, (x+ox+math.sin(r)*.195, y+oy-math.cos(r)*.193, z+h/2), (1, .25, .75), (0, 0, r), 8)
        z += h; k += 1
    plane(.36, .23, sign('TRAGENDE\nWAND', .36, .23, '#ffe14a'), None, (x, y-.264, 1.28), (0, .07, .02))
def door(e, col='#a4562a', w=.86, h=2.05, knob=1, num=None, panel=None):
    """hinged at local x=-w/2, facing -y; returns hinge empty"""
    g = empty(e, (-w/2, 0, 0)); box((w, .05, h), mat(col, .5, .3, 5, panel, stretch=(5, 5, .5)) if panel else mat(col, .5), g, (w/2, 0, h/2))
    for x in (.27, .73):
        for z, q in ((.55, .75), (1.5, .8)): box((w*.34, .02, q), mat(col, .5), g, (w*x, -.028, z), bev=.012); box((w*.34, .02, q), mat(col, .5), g, (w*x, .028, z), bev=.012)
    ball(.035, mat('#e2b13c', .25, metal=.8), g, (w*.9, -.075, 1), nu=16); ball(.035, mat('#e2b13c', .25, metal=.8), g, (w*.9, .075, 1), nu=16)
    WH = mat('#eee6d6', .6); box((.1, .1, h+.1), WH, e, (-w/2-.05, 0, h/2+.05)); box((.1, .1, h+.1), WH, e, (w/2+.05, 0, h/2+.05)); box((w+.22, .12, .11), WH, e, (0, 0, h+.055)); return g
def apartment(costume=True, house=False):
    BL = mat('#4b7299', .9, .15, 5, '#426689'); X, Y, Z = 2.1, 1.9, 2.9; ns = {}
    random.seed(6)
    for k in range(22): box((4.4, .215, .06), mat(random.choice(['#6d4631', '#74503a', '#654030', '#7b563f']), .5, .15, 4, stretch=(.6, 6, 1)), None, (0, Y-.1-k*.22, -.03), bev=.006)
    box((4.4, .1, Z), BL, None, (0, Y+.05, Z/2)); box((.1, 5, Z), BL, None, (X+.05, -.6, Z/2)); 
    box((.1, 1.1, Z), BL, None, (-X-.05, 1.5, Z/2)); box((.1, 2.2, Z), BL, None, (-X-.05, -1.12, Z/2)); box((.104, 1.2, Z-2.12), BL, None, (-X-.05, .48, 2.12+(Z-2.12)/2), bev=0); 
    box((4.4, 5, .1), mat('#8b8a8c', .95, .3, 3, '#75726f'), None, (0, -.6, Z+.05)); box((4.2, .03, .1), mat('#e9e1d2', .6), None, (0, Y-.02, .05))
    def cr(d, im):
        random.seed(3)
        for b in range(9):
            x, y, a = 300, 300, b*.7
            for k in range(16):
                a += random.uniform(-.6, .6); nx, ny = x+math.cos(a)*20, y+math.sin(a)*20; d.line([(x, y), (nx, ny)], fill=(35, 30, 30, 255), width=max(1, 7-k//2)); x, y = nx, ny
    plane(2, 2, imgmat(paint(600, 600, cr)), None, (-.62, 1.0, Z-.005), (math.pi/2, 0, 0))
    e = empty(None, (-X, .47, 0)); e.rotation_euler = (0, 0, math.pi/2); ns['door'] = door(e); ns['doorframe'] = e
    # window + blinds
    box((.95, .06, .95), mat('#f0ebe0', .6), None, (.35, Y-.02, 1.72)); box((.8, .07, .8), mat('#7fc0ee', .5, emit=1.6), None, (.35, Y-.025, 1.72))
    for k in range(13): box((.82, .05, .012), mat('#f3f0ea', .6), None, (.35, Y-.08, 1.36+k*.06), (.5, .05 if k == 4 else 0, 0), .002)
    # counter, tiles, dishes
    T = mat(TEAL, .5, .2, 6, '#1a6c66'); box((1.55, .55, .85), T, None, (.55, 1.6, .425)); box((1.6, .6, .05), mat('#6b6470', .3), None, (.55, 1.58, .875))
    for k in range(3): box((.46, .02, .62), T, None, (.04+k*.51, 1.315, .45), bev=.012); ball(.02, mat('#e8e4da', .3), None, (.2+k*.51, 1.29, .62), nu=10)
    for i in range(11):
        for j in range(2): box((.14, .02, .14), mat('#e9e3d4' if (i*7+j*3) % 5 else '#c4b690', .3), None, (-.14+i*.148, Y-.01, .98+j*.148), bev=.006)
    for k in range(9): cyl(.13, .018, mat('#f1eee8' if k % 3 else '#8fc3c9', .25), None, (.95+math.sin(k*2)*.012, 1.5, .91+k*.024), (.03*math.sin(k), .04*math.cos(k*3), 0))
    for k in range(5): cyl(.11, .018, mat('#f1eee8', .25), None, (.62+math.sin(k*3)*.012, 1.55, .91+k*.024), (.05*math.sin(k), 0, 0))
    lathe([(0, .05), (.03, .1), (.09, .13)], mat('#e8701c', .4), None, (.95, 1.5, 1.13)); cyl(.045, .1, mat('#d9343f', .3), None, (.25, 1.5, .95)); cyl(.04, .1, mat('#e9d04a', .3), None, (.38, 1.42, .95))
    # fridge
    F = mat('#ece8df', .35); box((.62, .6, 1.62), F, None, (1.72, 1.55, .81), bev=.05); box((.6, .02, .012), mat('#55525a', .5), None, (1.72, 1.24, 1.12)); box((.03, .05, .3), mat('#b9b4ac', .3), None, (1.47, 1.22, 1.32))
    for r in (.75, -.75): box((.85, .012, .06), mat('#a9a8ad', .4), None, (1.72, 1.237, .55), (0, r, 0), .002)
    plane(.46, .16, sign('ES LEBT', .46, .16, '#f5ecd2'), None, (1.72, 1.225, .92), (0, -.08, 0)); 
    for k in range(4): box((.42, .4, .045), mat('#c99a63', .8), None, (1.72, 1.5, 1.66+k*.047), (0, 0, k*.2))
    pizzatower()
    # desk
    W = mat('#a8673a', .5, .2, 5, '#95582f', stretch=(1, 6, 6)); box((.75, .5, .05), W, None, (-1.55, .98+.35, .74)) if False else None
    # mattress right
    box((.95, 1.7, .2), mat('#dfe5ee', .9), None, (1.58, .0, .1), bev=.06)
    for k in range(6): box((.96, .05, .203), mat('#6b94c4', .9), None, (1.58, -.7+k*.28, .1), bev=.05)
    box((.7, .85, .09), mat('#7d3350', .95, .5, 12, '#6a2742'), None, (1.62, -.35, .23), (.04, .05, .1), .04); box((.5, .3, .12), mat('#f3efe6', .9), None, (1.6, .62, .25), (.1, 0, .1), .05)
    # trash
    CA = [mat(TEAL, .3), mat('#e8551a', .4), mat('#8a3fc0', .4)]; random.seed(12)
    for x, y in ((.75, .25), (.62, -.05), (.95, -.75), (-.25, 1.0), (.85, .55), (-.3, -1.15), (.45, -1.35)):
        r = random.uniform(0, 3); c = cyl(.035, .13, CA[0], None, (x, y, .035), (math.pi/2, 0, r)); cyl(.0355, .03, mat('#f4f1ea', .4), None, (x, y, .035), (math.pi/2, 0, r))
    for x, y, c in ((-.45, .5, 2), (.95, .15, 1), (.3, .85, 2), (.7, -1.1, 1)): ball(.11, CA[c], None, (x, y, .03), (1.15, .85, .3), (0, 0, x*5), 14)
    for x, y in ((.4, .4), (-.5, -.2), (.2, -.8), (.55, .65), (-.75, .35), (.05, .9)): ball(.045, mat('#f4f1ea', .9, 1, 25), None, (x, y, .035), nu=10)
    for x, y in ((-.1, -.4), (.35, -.35), (-.35, .2), (.6, -.45), (-.6, -.9)): mesh([(0, 0, .0), (.08, .01, .02), (.03, .07, .015), (.04, .03, .03)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], mat('#f0b51e', .7), None, (x, y, .004), False, (0, 0, x*9))
    pm = print_img((120, 160, 70, 190)); p = [(-1.7, .45, 1.6), (-1.35, .25, 1.3), (-1.0, .4, 1.0), (-.72, .05, .8), (-.35, .0, .5), (-.1, -.4, .3), (-.45, -.75, .1), (.15, -.95, .5)]
    for x, y, a in p: floorprint(pm, x, y, -a, .24)
    # clothesline
    rod((1.0, 1.2, 2.15), (2.08, .1, 2.2), .006, mat('#e9e1d2', .7))
    for k, c in enumerate(('#e8285a', YE, '#4fae3a')): box((.02, .1, .24), mat(c, .9), None, (1.2+k*.27, 1.0-k*.27, 2.04), (0, 0, .8), .01); box((.02, .16, .08), mat(c, .9), None, (1.22+k*.27, .97-k*.27, 1.94), (0, 0, .8), .01)
    if costume:
        f = Frog(dirty=True); f.pose((-1.42, 1.42, 0), .28, lh=(-.42, -.02, .62), rh=(.42, -.02, .62), head=(.18, .1, 0)); ns['frog'] = f
    ns['ants'] = []
    if True:
        ns['box'] = trapbox(house=house)
        for k in range(7): ns['ants'].append(ant(None, .8))
    world('#8fa8cc', .62); light((-1.6, -2.8, 2.75), (0, .3, .9), 190, 1.4, '#ffe3c0'); light((1.8, -2.0, 2.6), (0, .6, 1), 50, 1.3, '#a9c8ff'); light((.35, 1.55, 2.6), (.1, 0, 1.2), 34, .7, '#d6ebff')
    def upd(t):
        for k, a in enumerate(ns['ants']):
            s = ((k/7+t*.05) % 1); x = lerp(1.45, -.72, s); a.location = (x, -.52-.12*math.sin(x*4), abs(math.sin(t*16+k))*.008); a.rotation_euler = (0, 0, -math.pi/2+.15*math.sin(t*16+k))
    ns['upd'] = upd; return ns
def hallway(open_=0):
    WP = [mat('#e2b765', .9), mat('#d4a753', .9)]
    for k in range(26): box((.17, .06, 2.0), WP[k % 2], None, (-2.1+k*.17, 1.03, 2.0), bev=0)
    box((4.5, .08, 1.0), mat('#3f7a3a', .5), None, (0, 1.03, .5)); box((4.5, .12, .07), mat('#f0e8d8', .5), None, (0, 1.0, 1.02)); box((4.5, .12, .14), mat('#f0e8d8', .5), None, (0, 1.0, .07))
    for k in range(22): box((.2, 5, .06), mat(['#8d5730', '#82502b', '#965f37'][k % 3], .4), None, (-2.1+k*.2, -1, -.03), bev=.005)
    box((4.5, 5, .1), mat('#e9dfc8', .9), None, (0, -1, 2.9)); cyl(.2, .09, mat('#fff4d6', .4, emit=5), None, (-.2, -.2, 2.82))
    e = empty(None, (.38, .96, 0)); g = door(e, '#6a3fa8', panel='#5d3598')
    plane(.3, .24, sign([('7F', '#ffd23c', 1)], .3, .24, (0, 0, 0, 0)), g, (.43, -.062, 1.62)); pm = print_img((60, 96, 34, 235)); plane(.24, .24, pm, g, (.4, -.045, 1.2), (0, .3, 0))
    def rg(d, im):
        d.rectangle([0, 0, 600, 1200], fill='#efe0bd'); d.rectangle([24, 24, 576, 1176], outline=PU, width=34); d.rectangle([74, 74, 526, 1126], outline=YE, width=8)
    plane(1.35, 2.7, imgmat(paint(600, 1200, rg), alpha=False, rough=.95), None, (.1, -1.0, .006), (-math.pi/2, 0, 0))
    for k in range(7): floorprint(pm, .22+(.17 if k % 2 else -.17)-.02*k, .28-k*.4, .05, .27, .012)
    P = empty(None, (-1.0, .6, 0)); lathe([(0, .11), (.24, .16), (.26, .17)], mat('#c9602c', .7), P); cyl(.15, .02, mat('#3a2417', .9), P, (0, 0, .24))
    for k in range(9): a = k*2.4; tube([(0, 0, .22), (.09*math.cos(a), .09*math.sin(a), .5), (.2*math.cos(a), .2*math.sin(a), .62+.05*(k % 3))], [.02, .055, .004], mat('#3f9a3c', .5), P, 8)
    box((.07, .03, .11), mat(YE, .4), None, (1.05, .97, 1.2)); world('#c9b48c', .4); light((-1.3, -2.6, 2.6), (0, .3, 1.1), 120, 1.3, '#ffe9c6'); light((1.6, -1.4, 2.5), (0, .5, 1), 40, 1, '#d6c0ff'); return g
def prince_drawing():
    def f(d, im):
        K, w = '#2a1a16', 9; sk = '#d59a6a'
        d.rectangle([0, 0, 800, 1000], fill='#f3ead2')
        for x in range(40, 800, 60): d.ellipse([x-9, 14, x+9, 32], fill='#8d8778')
        for a in range(0, 360, 20): d.line([(400+230*math.cos(math.radians(a)), 330+230*math.sin(math.radians(a))), (400+330*math.cos(math.radians(a)), 330+330*math.sin(math.radians(a)))], fill='#f6d77a', width=10)
        d.line([(250, 480), (130, 560), (170, 690)], fill=K, width=86, joint='curve'); d.line([(250, 480), (130, 560), (170, 690)], fill=sk, width=68, joint='curve')
        d.line([(550, 480), (680, 510), (660, 340)], fill=K, width=86, joint='curve'); d.line([(550, 480), (680, 510), (660, 340)], fill=sk, width=68, joint='curve'); d.ellipse([612, 270, 708, 360], fill=sk, outline=K, width=w)
        d.polygon([(215, 430), (585, 430), (520, 800), (280, 800)], fill=sk, outline=K, width=w); d.rectangle([355, 370, 445, 450], fill=sk)
        d.rounded_rectangle([290, 130, 510, 400], 90, fill=sk, outline=K, width=w)
        d.pieslice([280, 100, 520, 300], 180, 360, fill='#e0b23a', outline=K, width=w); d.polygon([(300, 130), (290, 40), (345, 85), (400, 20), (455, 85), (510, 40), (500, 130)], fill='#ffc629', outline=K, width=w)
        for x in (350, 450): d.ellipse([x-24, 225, x+24, 270], fill='white', outline=K, width=5); d.ellipse([x-10, 235, x+10, 262], fill='#2f7fd0'); d.line([(x-30, 208), (x+30, 202)], fill=K, width=11)
        d.chord([335, 270, 465, 370], 10, 170, fill='white', outline=K, width=6); d.line([(400, 340), (400, 366)], fill=K, width=3)
        d.arc([250, 440, 400, 550], 20, 170, fill=K, width=w); d.arc([400, 440, 550, 550], 10, 160, fill=K, width=w)
        for r in range(4):
            for x in (345, 410): d.rounded_rectangle([x, 560+r*54, x+52, 604+r*54], 14, fill='#e0aa7c', outline=K, width=6)
        d.rectangle([272, 790, 528, 960], fill=PU, outline=K, width=w); d.rectangle([272, 790, 528, 818], fill=YE, outline=K, width=5); d.line([(400, 870), (400, 960)], fill=K, width=w)
        d.ellipse([100, 640, 260, 770], fill='#4fae3a', outline=K, width=w)
        for x in (135, 225): d.ellipse([x-26, 615, x+26, 667], fill='white', outline=K, width=6); d.ellipse([x-9, 630, x+9, 650], fill=K)
        d.arc([125, 660, 235, 740], 20, 160, fill=K, width=7)
        for x, y, s in ((90, 120, 34), (640, 150, 44), (720, 640, 30), (90, 400, 28), (690, 840, 38), (130, 880, 32)):
            d.ellipse([x-s, y-s, x, y], fill='#e8285a'); d.ellipse([x, y-s, x+s, y], fill='#e8285a'); d.polygon([(x-s*.95, y-s*.35), (x+s*.95, y-s*.35), (x, y+s)], fill='#e8285a')
    return imgmat(paint(800, 1000, f), alpha=False, rough=.95)
