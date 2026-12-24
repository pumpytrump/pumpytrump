"""frames + captions + HUD + sound -> final mp4.  compose.py <folge> <frames> <voice.mp3> <out.mp4>"""
import sys, os, json, subprocess, math, wave, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import butter, sosfilt, resample
F, FR, VO, OUT = sys.argv[1:5]; HERE = os.path.dirname(os.path.abspath(__file__)); FPS, SRC = 30, int(os.environ.get('SRCFPS', 15)); W, H = 1080, 1920; SR = 44100
C = json.load(open(F+'/cues.json')); CAP = json.load(open(F+'/captions.json')); END = C['fin']
font = lambda s, w='Black': ImageFont.truetype(f'{HERE}/../fonts/Barlow-{w}.ttf', s)
COL = dict(r=('#ff6a7d', '#e3173c'), y=('#ffd84a', '#ff9d1e'), b=('#7cc8ff', '#1f7fe8'), g=('#8df07a', '#25a83c'), w=('#ffffff', '#f1f1f6'))
INK = (28, 16, 40, 255)
SS = 4
def smooth(w, h, draw):  # Formen in 4-facher Groesse zeichnen und verkleinern: glatte Kanten
    o = Image.new('RGBA', (int(w)*SS, int(h)*SS), (0,)*4); draw(ImageDraw.Draw(o)); return o.resize((int(w), int(h)), Image.LANCZOS)
X = lambda *v: [q*SS for q in v]
def rich(txt, size, col, stroke=None):
    f = font(size); st = stroke or max(5, size//8); w = int(f.getlength(txt))+st*2+8; h = int(size*1.3)+st*2
    big = Image.new('RGBA', (w, h+10), (0,)*4); d = ImageDraw.Draw(big); xy = (st+4, h/2)
    d.text((xy[0], xy[1]+7), txt, font=f, fill=INK, stroke_width=st, stroke_fill=INK, anchor='lm'); d.text(xy, txt, font=f, fill=INK, stroke_width=st, stroke_fill=INK, anchor='lm')
    m = Image.new('L', big.size, 0); ImageDraw.Draw(m).text(xy, txt, font=f, fill=255, anchor='lm'); a, b = [np.array([int(c[i:i+2], 16) for i in (1, 3, 5)]) for c in COL[col]]
    g = np.clip((np.arange(big.size[1])-h*.28)/(h*.44), 0, 1)[:, None, None]; arr = np.repeat(a+(b-a)*g, big.size[0], 1).astype('uint8'); big.paste(Image.fromarray(arr), (0, 0), m); return big
def stack(ims, gap=-26):
    w = max(i.width for i in ims); h = sum(i.height for i in ims)+gap*(len(ims)-1); o = Image.new('RGBA', (w, h), (0,)*4); y = 0
    for i in ims: o.alpha_composite(i, ((w-i.width)//2, y)); y += i.height+gap
    return o
def fit(t, s, lim=880):  # rechts bleibt Platz fuer die TikTok-Knoepfe
    while font(s).getlength(t) > lim: s -= 3
    return s
def capimg(c):
    t, a, b, col, st = c
    if st in 'fm':
        s = fit(a, 78, 780); q = '„'+a+'“'; w = int(font(s).getlength(q))+84; h = int(s*1.65); fill = '#1f6fd6' if st == 'f' else '#c81f55'
        def bubble(d):
            for off, cc in ((8, INK), (0, fill)): d.rounded_rectangle(X(8, 34+off, w+8, 34+h+off), 34*SS, fill=cc, outline=INK, width=8*SS)
            P = lambda *p: [(x*SS, y*SS) for x, y in p]
            d.polygon(P((w/2-26, 40), (w/2+34, 40), (w/2+16, 4)), fill=INK); d.polygon(P((w/2-14, 46), (w/2+24, 46), (w/2+13, 18)), fill=fill); d.text(X(w/2+8, 34+h/2), q, font=font(s*SS), fill='white', anchor='mm')
        return smooth(w+20, h+60, bubble)
    if st == 't': return rich('„'+a.lower().replace('sekunde', 'se-KUN-de')+'“', 62, 'w')
    if col == 'split': return joinh([rich(WAHL[0][0], 104, WAHL[0][1]), rich('ODER', 84, 'w'), rich(WAHL[1][0], 104, WAHL[1][1])])
    p = []
    if a: p.append(rich(a, fit(a, 80 if b else 88), 'w' if b else col))
    if b: p.append(rich(b, fit(b, 124), col))
    return stack(p, -44)
def joinh(ims):
    o = Image.new('RGBA', (sum(i.width for i in ims), max(i.height for i in ims)), (0,)*4); x = 0
    for i in ims: o.alpha_composite(i, (x, (o.height-i.height)//2)); x += i.width
    if o.width > 900: o = o.resize((900, int(o.height*900/o.width)), Image.LANCZOS)
    return o
def pill(parts, bg=(26, 18, 38, 225), bar=None):
    key = repr((parts, bg, bar))
    if key in PILLS: return PILLS[key]
    f = font(36, 'ExtraBold'); F4 = font(36*SS, 'ExtraBold'); w = int(sum(f.getlength(t) for t, _ in parts))+34
    def dr(d):
        d.rounded_rectangle(X(0, 0, w-1, 53), 14*SS, fill=bg, outline=(255, 255, 255, 40), width=2*SS); x = 17
        for t, c in parts:
            if t == '<3':
                for q in (-7, 7): d.ellipse(X(x+14+q-8, 14, x+14+q+8, 30), fill=c)
                d.polygon([tuple(X(x+1, 25)), tuple(X(x+27, 25)), tuple(X(x+14, 40))], fill=c)
            else: d.text(X(x, 26), t, font=F4, fill=c, anchor='lm')
            x += f.getlength(t)
        if bar: d.rectangle(X(14, 46, 14+(w-28)*bar, 50), fill='#ff5a7a')
    PILLS[key] = smooth(w, 56, dr); return PILLS[key]
PILLS = {}
def pop(t, d=.16): x = min(max(t/d, 0), 1); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def put(im, o, cx, cy, s=1, rot=0):  # Lage, Groesse und Drehung in einem Schritt, auf Bruchteile von Pixeln genau: kein Zittern
    if s <= .02: return
    if abs(s-1) < .004 and not rot: im.paste(o, (round(cx-o.width/2), round(cy-o.height/2)), o); return
    while s < .55 and min(o.size) > 3: o = o.resize((o.width//2, o.height//2), Image.BOX); s *= 2
    c, n = math.cos(math.radians(rot)), math.sin(math.radians(rot)); w, h = [int(q)+4 for q in ((o.width*abs(c)+o.height*abs(n))*s, (o.width*abs(n)+o.height*abs(c))*s)]
    x, y = math.floor(cx-w/2), math.floor(cy-h/2); u, v = x-cx, y-cy
    o = o.transform((w, h), Image.AFFINE, (c/s, -n/s, o.width/2+(c*u-n*v)/s, n/s, c/s, o.height/2+(n*u+c*v)/s), Image.BICUBIC); im.paste(o, (x, y), o)
def arrow(im, p, q, n=1.):
    if n <= .02: return
    (x0, y0), (x1, y1) = p, q; pts = [(x0+(x1-x0)*k/24*n+22*math.sin(k/24*3.14), y0+(y1-y0)*k/24*n) for k in range(25)]
    a = math.atan2(pts[-1][1]-pts[-4][1], pts[-1][0]-pts[-4][0]); hd = [(pts[-1][0]+r*math.cos(a+o), pts[-1][1]+r*math.sin(a+o)) for r, o in ((22, 0), (34, 2.4), (34, -2.4))]
    xs, ys = zip(*(pts+hd)); X0, Y0 = int(min(xs))-20, int(min(ys))-20
    def dr(d):
        P = lambda l: [((x-X0)*SS, (y-Y0)*SS) for x, y in l]
        for c, w in ((INK, 24), ((255, 255, 255, 255), 10)):
            d.line(P(pts), fill=c, width=w*SS, joint='curve'); d.polygon(P(hd), fill=c); d.line(P(hd+hd[:2]), fill=c, width=(12 if w > 12 else 1)*SS, joint='curve')
            for x, y in P(pts[:1]) + (P(hd) if w > 12 else []): r = (w if (x, y) == P(pts[:1])[0] else 12)*SS/2; d.ellipse([x-r, y-r, x+r, y+r], fill=c)
    o = smooth(max(xs)-X0+20, max(ys)-Y0+20, dr); im.paste(o, (X0, Y0), o)
def _heart(d):
    for c, g in ((INK, 0), ((240, 45, 95, 255), 9)): d.ellipse(X(8+g, 14+g, 64-g/3, 68-g/3), fill=c); d.ellipse(X(56+g/3, 14+g, 112-g, 68-g/3), fill=c); d.polygon([tuple(X(13+g*1.3, 54)), tuple(X(107-g*1.3, 54)), tuple(X(60, 110-g*1.4))], fill=c)
heart = smooth(120, 120, _heart)
HOEHE = {}  # Untertitel, die woanders stehen sollen: {letzte Zeile: y}
TRENN = 0   # Trennlinie im geteilten Bild um so viele Pixel nach rechts (hoechstens 25), damit sie nichts Wichtiges abschneidet
exec(compile(open(F+'/effekte.py').read(), F+'/effekte.py', 'exec')); CI = [capimg(c) for c in CAP]
yy, xx = np.mgrid[0:H, 0:W]; vig = 1-.30*np.clip((((xx/W-.5)*1.5)**2+((yy/H-.5)*1.35)**2)-.22, 0, 1)[..., None]; vig = vig.astype('float32')
KORN = np.random.default_rng(5).random((H, W, 1), 'float32')
teil = strich = None
def gross(p, w): return Image.open(p).convert('RGB').resize((w, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 45, 2))
def base(T):
    global teil, strich
    i = min(int(T*SRC+1e-6), int(round(END*SRC))-1)
    if i < round(C[SPLIT]*SRC): im = gross(f'{FR}/main/{i:05d}.jpg', W)
    else:
        if teil is None: teil = smooth(W, H, lambda d: d.polygon([tuple(X(574+TRENN, 0)), tuple(X(W, 0)), tuple(X(W, H)), tuple(X(514+TRENN, H))], fill=(255,)*4)).getchannel('A'); strich = smooth(W, H, lambda d: d.line(X(574+TRENN, -40, 514+TRENN, H+40), fill=(255,)*4, width=9*SS))
        im = Image.new('RGB', (W, H)); im.paste(gross(f'{FR}/splitL/{i:05d}.jpg', 600), (0, 0)); r = Image.new('RGB', (W, H)); r.paste(gross(f'{FR}/splitR/{i:05d}.jpg', 600), (480, 0)); im.paste(r, (0, 0), teil); im.paste(strich, (0, 0), strich)
    return Image.fromarray((np.asarray(im)*vig+KORN).clip(0, 255).astype('uint8'))
def frame(n):
    T = n/FPS; im = base(T)
    k = max(j for j, c in enumerate(CAP) if c[0] <= T+.02); t = T-CAP[k][0]; put(im, CI[k], W/2, HOEHE.get(CAP[k][2] or CAP[k][1], 1330), pop(t+.06), 0)
    overlay(im, T); y = 180   # Anzeigen liegen immer ganz oben
    for r in hud(T):
        x = 42
        for p in r: im.paste(p, (x, y), p); x += p.width+14
        y += 66
    return im
# ---------- sound ----------
N = int(END*SR); rng = np.random.default_rng(1)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def dec(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'float32').copy()
def filt(x, af): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-'], input=x.astype('float32').tobytes(), capture_output=True, check=True).stdout, 'float32').copy()
def sound():
    v = dec(VO); v = np.pad(v, (0, max(0, N-len(v))))[:N]; turns = json.load(open(F+'/turns.json'))
    def seg(cue, nxt, af):
        a, b = int(turns[cue][0]*SR), int(turns[cue][1]*SR); y = filt(v[a:b], af); y = np.pad(y, (0, max(0, b-a-len(y))))[:b-a]; e = 400; y[:e] *= np.linspace(0, 1, e); y[-e:] *= np.linspace(1, 0, e); v[a:b] = y
    deep = f'asetrate={SR}*0.80,aresample={SR},atempo=1.25,bass=g=5,aecho=0.8:0.6:18:0.25,volume=1.5'; high = f'asetrate={SR}*1.22,aresample={SR},atempo=0.8197,volume=1.2'
    for c in DEEP: seg(c, None, deep)
    for c in HIGH: seg(c, None, high)
    v = v/np.abs(v).max()*.9; fx = np.zeros((2, N+SR*4)); seite = lambda p: (min(1, 1-p), min(1, 1+p)); ORT = [-.35, .25, -.15, .4, 0, -.4, .3]; zahl = [0]
    def add(t, x, g=1, pan=None):  # Stimme bleibt in der Mitte, Geraeusche liegen verteilt
        if pan is None: pan = ORT[zahl[0] % len(ORT)]; zahl[0] += 1
        i = int(max(t, 0)*SR); x = np.asarray(x)[:fx.shape[1]-i]
        for k in (0, 1): fx[k, i:i+len(x)] += x*g*seite(pan)[k]
    tt = lambda d: np.arange(int(d*SR))/SR
    def whoosh(d=.38): t = tt(d); return bp(rng.normal(size=len(t)), 500, 3800)*np.sin(np.pi*t/d)**2
    def ding(f, d=.7): t = tt(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t*7)
    def poof(): t = tt(.09); return np.sin(2*np.pi*(420+900*t/.09)*t)*np.exp(-t*30)
    def boing(): t = tt(.5); return np.sin(2*np.pi*(180*t+14*np.sin(2*np.pi*11*t)*np.exp(-t*4)))*np.exp(-t*6)
    def thud(): t = tt(.3); return np.sin(2*np.pi*(90*t-60*t*t))*np.exp(-t*14)
    def knock(): t = tt(.12); return (np.sin(2*np.pi*170*t)+.5*bp(rng.normal(size=len(t)), 300, 1500))*np.exp(-t*45)
    def sweep(a, b, d): t = tt(d); return np.sin(2*np.pi*(a*t+(b-a)*t*t/(2*d)))*np.exp(-t*2/d)
    for c in CAP:
        if c[2]: add(c[0], poof(), .10, 0)
    ns = dict(locals()); toene(**{k: ns[k] for k in 'add tt whoosh ding poof boing thud knock sweep'.split()})
    cr = np.stack([bp(rng.normal(size=N), 350, 1900) for _ in (0, 1)]); g = np.zeros(N)
    for a, b in CROWD: g[int(a*SR):int(b*SR)] = 1
    k = int(.12*SR); g = np.convolve(g, np.ones(k)/k, 'same'); swell = 1+1.2*np.exp(-((np.arange(N)/SR-CHEER-.5)/.6)**2); fx[:, :N] += cr*g*swell*.05
    # music: plucky bass + mallet loop, tension version from 'batterie'
    mu = np.zeros((2, N+SR*2)); beat = 60/126; roots = [48, 45, 41, 43]; hz = lambda n: 440*2**((n-69)/12)
    def pl(n, d, k): t = tt(d); return (np.sin(2*np.pi*hz(n)*t)+.35*np.sin(4*np.pi*hz(n)*t)+.12*np.sin(6*np.pi*hz(n)*t))*np.exp(-t*k)
    for i in range(int(END/beat*2)):
        T = i*beat/2; r = roots[(i//16) % 4]; ten = TENSE[0] <= T < TENSE[1]; j = int(T*SR); r = 45 if ten else r; e = i % 8
        def ad(x, g, pan=0):
            y = (x*g)[:mu.shape[1]-j]
            for q in (0, 1): mu[q, j:j+len(y)] += y*seite(pan)[q]
        if e in (0, 3, 4, 6): ad(pl(r-12+(7 if e == 6 else 0), .35, 9), .5)
        if not ten and e in (2, 6): [ad(pl(r+12+q, .2, 18), .14, o) for q, o in zip((0, 4, 7) if r != 45 else (0, 3, 7), (-.5, .1, .5))]
        if e % 2 == 0 and not ten: ad(pl(r+24+[0, 7, 4, 12][(i//2) % 4], .3, 14), .13, (.45, -.45)[(i//2) % 2])
        if ten: ad(pl(69+(e % 2), .12, 26), .10, (-.4, .4)[e % 2])
        h = rng.normal(size=int(.04*SR))*np.exp(-np.arange(int(.04*SR))/SR*110); ad(bp(h, 5000, 12000), .12 if e % 2 else .06, (-.25, .3)[e % 2])
        if e in (0, 4): t = tt(.16); ad(np.sin(2*np.pi*(55*t+30*(1-np.exp(-t*30))/30*4))*np.exp(-t*18), .45)
    env = np.convolve(np.abs(v), np.ones(4410)/4410, 'same'); duck = 1-.45*np.clip(env*8, 0, 1); x = v+fx[:, :N]*.9+mu[:, :N]*duck*.20; x[:, -int(.25*SR):] *= np.linspace(1, 0, int(.25*SR)); x = np.tanh(x*1.15)*.92
    with wave.open(OUT+'.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T*32767).round().astype('<i2').tobytes())
def pegel(p, ziel=-14.0):  # noetige Verstaerkung bis zur ueblichen Lautheit
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return ziel-float(e.rsplit('I:', 1)[1].split('LUFS')[0])
F709 = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
def part(a):
    i, n0, n1 = a; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '5', *F709, '-threads', '1', f'{OUT}.{i}.mp4'], stdin=subprocess.PIPE)
    for n in range(n0, n1): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); return p.wait()
if __name__ == '__main__':
    if len(sys.argv) > 5: frame(int(float(sys.argv[5])*FPS)).save(OUT); sys.exit()
    from multiprocessing import Pool
    sound(); M = int(END*FPS); K = 4; J = [(i, M*i//K, M*(i+1)//K) for i in range(K)]
    with Pool(K) as p: assert not any(p.map(part, J))
    open(OUT+'.txt', 'w').write(''.join(f"file '{os.path.abspath(OUT)}.{i}.mp4'\n" for i in range(K)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', OUT+'.txt', '-i', OUT+'.wav', '-c:v', 'libx264', '-preset', 'slow', '-crf', os.environ.get('CRF', '20'), '-aq-mode', '3', '-aq-strength', '0.8', '-profile:v', 'high', '-pix_fmt', 'yuv420p', *F709, '-c:a', 'aac', '-b:a', '256k', '-af', f'volume={pegel(OUT+".wav"):.2f}dB,alimiter=limit=0.82:attack=4:release=60:level=false', '-ar', '44100', '-movflags', '+faststart', OUT], check=True)
    [os.remove(f'{OUT}.{i}.mp4') for i in range(K)]; os.remove(OUT+'.txt'); os.remove(OUT+'.wav')
