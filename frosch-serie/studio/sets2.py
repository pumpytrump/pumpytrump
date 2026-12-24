"""Kulissen fuer Folge 2: Hinterhof, Waschsalon, Bus, Strasse, Hamster"""
from sets import *
def torus(R, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), nu=36, nv=10): return mesh(*grid(lambda u, v: ((R+r*math.cos(v*6.2832))*math.cos(u*6.2832), r*math.sin(v*6.2832), (R+r*math.cos(v*6.2832))*math.sin(u*6.2832)), nu, nv), m, parent, loc, True, rot)
def alley(window=True):
    """brick wall, window sill at z=3.98, ground at 0"""
    BR = [mat(c, .85) for c in ('#a4482f', '#b25538', '#96402a', '#bb6242')]; random.seed(3); D = 3; WH = mat('#efe7d8', .6)
    box((6, .1, 9), mat('#cdbda4', .9), None, (0, .55, 3.5))
    for k in range(66 if window else 34):
        for i in range(15):
            x, z = -1.95+i*.27+(.135 if k % 2 else 0), .05+k*.1
            if abs(x) < .55 and 1+D < z < 2.35+D: continue
            box((.255, .08, .088), random.choice(BR), None, (x, .5, z), bev=.008)
    if window:
        box((1.0, .1, 1.3), mat('#2a4560', .6), None, (0, .62, 1.68+D))
        for x in (-.5, .5): box((.1, .16, 1.4), WH, None, (x, .47, 1.68+D))
        box((1.14, .2, .12), WH, None, (0, .47, 2.35+D)); box((1.25, .3, .09), WH, None, (0, .42, .98+D))
    cyl(.055, 8, mat('#6f8f9c', .4, metal=.5), None, (1.45, .38, 3.5)); box((3.95, .16, .14), WH, None, (0, .44, 2.75))
    box((8, 7, .1), mat('#5d5a66', .7, .3, 7, '#4b4955'), None, (0, -2.6, -.05)); plane(1.0, .5, sign('HINTERHOF 7', 1, .5, '#2f6fb5', '#ffffff', border='#ffffff'), None, (-1.15, .44, 1.95))
    world('#a9c4e8', .6); light((-2.5, -3.8, 5), (0, .2, 1.6), 330, 1.4, '#ffe9c8'); light((2.2, -2.5, 2.4), (0, 0, 1), 60, 1, '#bcd0ff')
def dumpster(schild=.66, sg=1):
    e = empty(None, (0, -.5, 0)); G = mat('#2f8a5a', .5, .15, 5, '#28784e'); w, d, h = 2.1, 1.0, 1.12; DG = mat('#1f5f3e', .6)
    box((w, .06, h), G, e, (0, -d/2, h/2+.1)); box((w, .06, h), G, e, (0, d/2, h/2+.1)); box((w, d, .06), G, e, (0, 0, .13))
    for i in (-1, 1): box((.06, d, h), G, e, (i*w/2, 0, h/2+.1)); box((.12, .12, .2), mat('#26262c', .5), e, (i*.8, -.35, .06)); box((.1, .25, .12), DG, e, (i*(w/2+.06), 0, .85))
    for x in (-.8, -.4, 0, .4, .8): box((.07, .05, h-.1), DG, e, (x, -d/2-.045, h/2+.1))
    box((w+.1, .1, .09), DG, e, (0, -d/2-.01, h+.1)); box((w+.1, .1, .09), DG, e, (0, d/2, h+.1)); [box((.1, d, .09), DG, e, (i*w/2, 0, h+.1)) for i in (-1, 1)]
    plane(.95*sg, .42*sg, sign([('KÄSEREI', '#ffe14a', 1), ('SCHMIDT', '#ffffff', .7)], .95, .42, '#1f5f3e', border='#ffe14a'), e, (0, -d/2-.075, schild))
    l = box((w, .9, .05), DG, e, (0, d/2+.02, h+.55), (1.35, 0, 0)); random.seed(8); CO = ['#2b2833', '#33303d', '#f1ede2', '#c99a63', '#24222b']
    for k in range(26): ball(random.uniform(.14, .22), mat(random.choice(CO), .45, .5, 9), e, (random.uniform(-.86, .86), random.uniform(-.3, .32), random.uniform(.82, .95)), (1, 1, .75), nu=14)
    for x, y, r in ((-.72, -.25, .5), (.75, -.2, -.6), (.45, .25, .2)): cheese(e, (x, y, 1.10), r)
    return e
def cheese(e, loc, r=0, s=1):
    q = empty(e, loc); q.rotation_euler = (0, .15, r); q.scale = (s,)*3; Y = mat('#ffcf3a', .5); pr = [(-.12, -.07), (.14, 0), (-.12, .07)]
    mesh([(x, y, z) for z in (0, .1) for x, y in pr], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], Y, q, smooth=False)
    for x, y, z, k in ((-.03, -.045, .05, .018), (.05, -.022, .06, .013), (-.09, -.065, .07, .013), (-.05, .01, .1, .02)): ball(k, mat('#d99a1c', .6), q, (x, y, z), nu=8)
    return q
def peel(parent, loc, s=1):
    e = empty(parent, loc); e.scale = (s,)*3; Y = mat('#ffd92e', .5); ball(.03, Y, e, (0, 0, .02)); rod((0, 0, .03), (.015, 0, .09), .012, mat('#6b4a1a', .7), e)
    for k in range(4): a = k*1.57+.5; tube([(0, 0, .02), (.09*math.cos(a), .09*math.sin(a), .025), (.16*math.cos(a), .16*math.sin(a), -.05), (.18*math.cos(a), .18*math.sin(a), -.13)], [.025, .036, .028, .008], Y if k % 2 else mat('#fff1a8', .6), e, 8)
    return e
def washer(x, y=1.2, z=0, col='#f3f1ec', door=True):
    e = empty(None, (x, y, z)); box((.72, .66, .96), mat(col, .3), e, (0, 0, .48), bev=.03); torus(.235, .035, mat('#c9ccd4', .2, metal=.8), e, (0, -.335, .47)); 
    box((.66, .02, .15), mat('#33415c', .4), e, (0, -.335, .85)); cyl(.053, .012, mat('#aeb2be', .3, metal=.5), e, (.2, -.349, .85), (math.pi/2, 0, 0), nu=64); cyl(.044, .018, mat('#f3f1ec', .3), e, (.2, -.36, .85), (math.pi/2, 0, 0), nu=64); box((.007, .004, .034), mat('#33415c', .4), e, (.2, -.3695, .863), bev=.001); box((.2, .01, .08), mat('#ffb93c', .4, emit=1.2), e, (-.18, -.348, .85))
    for k in range(3): ball(.014, mat(['#ff5a5a', '#7dff6a', '#7cc8ff'][k], .3, emit=1.5), e, (-.02+k*.05, -.348, .85), nu=24)
    if door: ball(.23, mat('#1b2638', .08), e, (0, -.32, .47), (1, .28, 1)); return e
def laundromat():
    def fl(d, im):
        for i in range(12):
            for j in range(12): d.rectangle([i*100, j*100, i*100+99, j*100+99], fill='#f3ece0' if (i+j) % 2 else '#e88a9a')
    plane(6, 6, imgmat(paint(1200, 1200, fl), alpha=False, rough=.25), None, (0, -.6, 0), (-math.pi/2, 0, 0)); T = [mat(c, .3) for c in ('#8fd0c8', '#9ad8d0', '#84c6be')]; random.seed(5)
    box((6, .1, 3.2), mat('#e8f4f0', .7), None, (0, 1.62, 1.6))
    for i in range(20):
        for j in range(15): box((.215, .02, .195), random.choice(T), None, (-2.1+i*.225, 1.56, .1+j*.205), bev=.006)
    for sx in (-1, 1): box((.1, 6, 3.2), mat('#f2c14a', .7), None, (sx*2.1, -1, 1.6))
    W = [washer(x) for x in (-1.5, -.75, 0, .75, 1.5)]; box((3.9, .7, .05), mat('#e8703a', .4), None, (0, 1.2, .99)); 
    box((2.1, .1, .5), mat('#c81f55', .4), None, (0, 1.5, 2.45)); plane(2.0, .42, sign([('WASCHSALON', '#fff3c4', 1)], 2, .42, (0, 0, 0, 0)), None, (0, 1.44, 2.45)); 
    for k in range(17): 
        for z in (2.17, 2.73): ball(.026, mat('#ffe9a0', .3, emit=5), None, (-1.0+k*.125, 1.44, z), nu=18)
    CO = ['#3f7fe0', '#f2a93c', '#e8285a', '#4fae3a', '#8a3fc0']
    box((3.6, .28, .04), mat('#f3efe6', .5), None, (0, 1.42, 1.62))
    for k in range(13): c = CO[k % 5]; x = -1.6+k*.27; box((.15, .1, .24), mat(c, .4), None, (x, 1.4, 1.76), bev=.025); cyl(.03, .05, mat('#ffffff', .4), None, (x+.03, 1.4, 1.905)); box((.11, .01, .1), mat('#ffffff', .5), None, (x, 1.345, 1.75))
    box((6, 6, .1), mat('#f6efe2', .9), None, (0, -1, 3.2)); [box((.2, 2.2, .05), mat('#ffffff', .3, emit=3), None, (x, -.4, 3.12)) for x in (-.9, .9)]
    world('#dfeef2', .5); light((-1.4, -2.8, 2.9), (0, .4, .9), 150, 1.4, '#fff0d8'); light((1.7, -1.5, 2.8), (0, .4, 1), 55, 1.2, '#cfe4ff'); return W
def cart(x, y):
    e = empty(None, (x, y, 0)); M = mat('#c9ccd4', .25, metal=.8); w, d = .8, .55
    box((w, d, .5), mat('#3f7fe0', .8, .3, 40), e, (0, 0, .5), bev=.04)
    for i in (-1, 1):
        for j in (-1, 1): rod((i*w/2, j*d/2, .06), (i*w/2, j*d/2, .8), .015, M, e); ball(.045, mat('#26262c', .5), e, (i*w/2, j*d/2, .045), nu=10)
        rod((i*w/2, -d/2, .78), (i*w/2, d/2, .78), .017, M, e); rod((-w/2, i*d/2, .78), (w/2, i*d/2, .78), .017, M, e)
    random.seed(4)
    for k in range(16): ball(random.uniform(.10, .15), mat(['#ffffff', '#f2a93c', '#e8285a', '#7cc8ff', '#f1ede2', '#8a3fc0'][k % 6], .9, .6, 9), e, (random.uniform(-.28, .28), random.uniform(-.16, .16), random.uniform(.74, .82)), (1.2, 1, .7), nu=14)
    return e
def bundle(parent=None):
    """headless costume stuffed as a soft parcel, feet towards -y"""
    e = empty(parent); J = cloth('#6b2fb3'); P = plush(); ball(.21, J, e, (0, .02, 0), (1, 1.1, 1)); torus(.19, .02, cloth('#ffc629'), e, (0, -.10, 0))
    for i in (-1, 1):
        tube([(i*.09, -.05, .02), (i*.12, -.25, .06), (i*.15, -.38, -.03), (i*.17, -.45, -.12)], [.10, .085, .08, .08], P, e, 14)
        for k in (-1, 0, 1): ball(.034, mat('#b8d957', .9, .6, 60), e, (i*.17+k*.055, -.50, -.15), nu=10)
    return e
def tiny(scale=.2):
    f = Frog(); f.head.scale = (.001,)*3; [setattr(o, 'hide_render', True) for o in f.head.children_recursive]; ball(.17, mat('#1b1622', .9), f.root, (0, 0, 1.40), (1, .8, .12)); f.root.scale = (scale,)*3; return f
def hamster(f):
    """hamster head on top of a tiny costume (frog-local units)"""
    H = empty(f.root, (0, -.02, 1.40)); F = mat('#e09a4a', .95, .6, 40, '#c9803a'); W = mat('#fff4e2', .95, .5, 40)
    ball(.36, F, H, (0, 0, .28), (1.06, .95, .92)); 
    for i in (-1, 1):
        ball(.19, W, H, (i*.17, -.20, .17), (1, .75, .85)); ball(.12, F, H, (i*.27, .03, .58), (1, .5, 1)); ball(.075, mat('#f2a3a0', .8), H, (i*.27, -.025, .585), (1, .4, 1)); ball(.06, mat('#15121a', .1), H, (i*.145, -.305, .36), (1, .6, 1.15)); ball(.018, mat('#ffffff', .1, emit=1.5), H, (i*.145+.02, -.345, .39), nu=8)
        for k in (-1, 0, 1): rod((i*.2, -.33, .18+k*.02), (i*.44, -.36, .19+k*.06), .004, mat('#fffaf0', .5), H)
    ball(.032, mat('#e8707a', .4), H, (0, -.375, .255), (1.2, .7, .8)); box((.055, .02, .06), mat('#ffffff', .4), H, (0, -.35, .115)); return H
def street():
    """moving pieces are returned so that the shot can scroll them"""
    box((12, 3, .1), mat('#4a4856', .8), None, (0, -1.4, -.05)); box((12, 1.5, .14), mat('#c9c2b4', .8, .2, 5, '#bcb4a5'), None, (0, .8, 0)); S = []; random.seed(9)
    for k in range(7):
        e = empty(); S.append((e, k*1.75)); c = ['#e8a05a', '#c96a7a', '#7aa6d8', '#e6cf6a', '#8fbf7a', '#b58ad0', '#e88a6a'][k]; h = 3.4+.5*(k % 3); box((1.7, .4, h), mat(c, .8), e, (0, 1.9, h/2)); WD = mat('#cfeaff', .2, emit=.5); WH = mat('#f6f0e4', .6)
        for x in (-.45, .45):
            for z in (1.7, 2.7): box((.5, .06, .66), WH, e, (x, 1.7, z)); box((.4, .08, .56), WD, e, (x, 1.69, z))
        if k % 2: box((.6, .08, 1.3), mat('#7a3f28', .5), e, (-.4, 1.69, .7)); box((1.5, .5, .06), mat('#e8285a', .7), e, (0, 1.5, 1.45), (.3, 0, 0))
        else: box((1.3, .06, .9), WH, e, (0, 1.7, .75)); box((1.18, .08, .78), WD, e, (0, 1.69, .75)); ball(.2, mat('#3f9a3c', .9, .5, 14), e, (.75, 1.35, .3), (1, .8, 1))
        rod((.87, .25, 0), (.87, .25, 2.5), .03, mat('#33333c', .4), e) if k % 3 == 0 else None; ball(.1, mat('#fff0c0', .3, emit=2), e, (.87, .25, 2.55)) if k % 3 == 0 else None
    L = [box((.6, .08, .01), mat('#f4f1ea', .7), None, (0, -1.6, .003), bev=0) for _ in range(8)]; box((16, .1, 9), mat('#a8d8f4', .9, emit=.7), None, (0, 4.5, 3))
    world('#bcdcf4', .7); light((-2.5, -4, 5), (0, 0, 1), 380, 1.6, '#fff0d0'); return S, L
def bus():
    """view from the front towards the back bench"""
    G = mat('#d9d4c8', .5); box((2.9, 6, .1), mat('#4f5566', .6, .2, 20, '#454b5a'), None, (0, 0, -.05)); box((2.9, 6, .1), mat('#efeadd', .6), None, (0, 0, 2.45)); box((2.9, .1, 2.6), G, None, (0, 2.3, 1.2)); SK = mat('#bfe4fa', .5, emit=1.0)
    box((2.0, .06, .8), mat('#33333c', .4), None, (0, 2.24, 1.75)); box((1.88, .08, .7), SK, None, (0, 2.235, 1.75))
    for sx in (-1, 1):
        box((.1, 6, .95), G, None, (sx*1.42, 0, .45)); box((.1, 6, .35), G, None, (sx*1.42, 0, 2.3)); box((.02, 6, 1.4), SK, None, (sx*2.4, 0, 1.6))
        for y in (-2, -1, 0, 1, 2): box((.12, .1, 1.3), mat('#33333c', .4), None, (sx*1.41, y, 1.5))
        rod((sx*.62, -2.6, 2.12), (sx*.62, 2.2, 2.12), .02, mat(YE, .3), None)
        for y in (-.4, .3, 1.0): tube([(sx*.62, y, 2.12), (sx*.62, y, 1.98)], [.008, .008], mat('#26262c', .5), None, 6); torus(.05, .012, mat('#26262c', .5), None, (sx*.62, y, 1.92))
    RD = mat('#c8324a', .85, .3, 60, '#b02a40')
    for x in (-1.02, -.51, 0, .51, 1.02): box((.48, .5, .12), RD, None, (x, 1.75, .45), bev=.04); box((.48, .12, .75), RD, None, (x, 2.05, .85), (-.1, 0, 0), .04)
    box((2.6, .5, .4), mat('#6a6f80', .6), None, (0, 1.8, .2)); box((.7, .06, .22), mat('#1b1622', .4), None, (0, 2.18, 2.22)); plane(.66, .18, sign('7  WASCHSALON', .66, .18, '#1b1622', '#ffb93c'), None, (0, 2.14, 2.22))
    P = []
    for sx in (-1, 1):
        for k in range(8):
            e = empty(None); b = box((.05, .5, random.uniform(.5, 1.3)), mat(['#8fbf7a', '#e8a05a', '#c96a7a', '#7aa6d8'][k % 4], .8, emit=.3), e, (sx*2.3, 0, 1.1)); b.visible_camera = False; P.append((e, k*1.0))   # nur Lichtwechsel; direkt sichtbar waere es ein Aufblitzen am Bildrand
    world('#dfe9f2', .55); light((0, -2.6, 2.3), (0, 1.5, 1), 90, 1.2, '#fff0d8'); light((-.9, .6, 2.35), (.2, 1.7, .9), 30, .8, '#ffffff'); return P
