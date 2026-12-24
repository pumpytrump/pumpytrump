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
def fit(t, s, lim=980):
    while font(s).getlength(t) > lim: s -= 3
    return s
def capimg(c):
    t, a, b, col, st = c
    if st in 'fm':
        s = fit(a, 78, 860); f = font(s); q = '„'+a+'“'; w = int(f.getlength(q))+84; h = int(s*1.65); o = Image.new('RGBA', (w+20, h+60), (0,)*4); d = ImageDraw.Draw(o); fill = '#1f6fd6' if st == 'f' else '#c81f55'
        for off, cc in ((8, INK), (0, fill)):
            d.rounded_rectangle([8, 34+off, w+8, 34+h+off], 34, fill=cc, outline=INK, width=8)
        d.polygon([(w/2-26, 40), (w/2+34, 40), (w/2+16, 4)], fill=INK); d.polygon([(w/2-14, 46), (w/2+24, 46), (w/2+13, 18)], fill=fill); d.text((w/2+8, 34+h/2), q, font=f, fill='white', anchor='mm'); return o
    if st == 't': return rich('„'+a.lower().replace('sekunde', 'se-KUN-de')+'“', 62, 'w')
    if col == 'split': return joinh([rich('TÜR', 104, 'y'), rich('ODER', 84, 'w'), rich('FENSTER', 104, 'b')])
    p = []
    if a: p.append(rich(a, fit(a, 80 if b else 88), 'w' if b else col))
    if b: p.append(rich(b, fit(b, 124), col))
    return stack(p, -44)
def joinh(ims):
    o = Image.new('RGBA', (sum(i.width for i in ims), max(i.height for i in ims)), (0,)*4); x = 0
    for i in ims: o.alpha_composite(i, (x, (o.height-i.height)//2)); x += i.width
    if o.width > 1000: o = o.resize((1000, int(o.height*1000/o.width)))
    return o
CI = [capimg(c) for c in CAP]
def pill(parts, bg=(26, 18, 38, 225), bar=None):
    f = font(36, 'ExtraBold'); w = int(sum(f.getlength(t) for t, _ in parts))+34; o = Image.new('RGBA', (w, 56), (0,)*4); d = ImageDraw.Draw(o); d.rounded_rectangle([0, 0, w-1, 53], 14, fill=bg, outline=(255, 255, 255, 40), width=2); x = 17
    for t, c in parts:
        if t == '<3':
            for q in (-7, 7): d.ellipse([x+14+q-8, 14, x+14+q+8, 30], fill=c)
            d.polygon([(x+1, 25), (x+27, 25), (x+14, 40)], fill=c); x += f.getlength(t)
        else: d.text((x, 26), t, font=f, fill=c, anchor='lm'); x += f.getlength(t)
    if bar is not None: d.rectangle([14, 46, 14+(w-28)*bar, 50], fill='#ff5a7a')
    return o
def hud(T):
    r = [[pill([('TAG ', '#fff'), ('1', '#ffc629')])]]
    if C['wochen'] <= T < C['heute']: r[0].append(pill([('VOR 2 WOCHEN', '#2a1a10')], (255, 198, 41, 240)))
    if T >= C['torben']+.4:
        e = 0 if T < C['ichbin']+.6 else 10 if T < C['sekunde']+.3 else 25
        r[0] += [pill([('18', '#ffc629'), (' TAGE', '#fff')]), pill([('ENTTARNT ', '#fff'), (f'{e}%', '#ff5a5a' if e else '#ffc629')], bar=e/100)]; r.append([pill([('<3', '#ff7fb0'), (' FROSCH ', '#fff'), ('100', '#ff7fb0')], bar=1), pill([('<3', '#ff7fb0'), (' TORBEN ', '#fff'), ('0', '#ffc629')], bar=0)])
    return r
def pop(t, d=.16): x = min(max(t/d, 0), 1); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def put(im, o, cx, cy, s=1, rot=0):
    if s <= .02: return
    if abs(s-1) > .004: o = o.resize((max(1, int(o.width*s)), max(1, int(o.height*s))), Image.BILINEAR)
    if rot: o = o.rotate(rot, Image.BICUBIC, expand=True)
    x, y = int(cx-o.width/2), int(cy-o.height/2); im.paste(o, (x, y), o)
def arrow(im, p, q, n=1.):
    d = ImageDraw.Draw(im); (x0, y0), (x1, y1) = p, q; pts = [(x0+(x1-x0)*k/12*n+22*math.sin(k/12*3.14), y0+(y1-y0)*k/12*n) for k in range(13)]
    a = math.atan2(pts[-1][1]-pts[-3][1], pts[-1][0]-pts[-3][0]); hd = [(pts[-1][0]+r*math.cos(a+o), pts[-1][1]+r*math.sin(a+o)) for r, o in ((22, 0), (34, 2.4), (34, -2.4))]
    for c, w in ((INK[:3], 24), ((255, 255, 255), 10)): d.line(pts, fill=c, width=w, joint='curve'); d.polygon(hd, fill=c, outline=c, width=w//2 if w > 12 else 1)
heart = Image.new('RGBA', (120, 120), (0,)*4); _d = ImageDraw.Draw(heart)
for c, g in ((INK, 0), ((240, 45, 95, 255), 9)): _d.ellipse([8+g, 14+g, 64-g/3, 68-g/3], fill=c); _d.ellipse([56+g/3, 14+g, 112-g, 68-g/3], fill=c); _d.polygon([(13+g*1.3, 54), (107-g*1.3, 54), (60, 110-g*1.4)], fill=c)
L = dict(h1=rich('1,62 m', 78, 'y'), h2=rich('1,97 m', 78, 'b'), st=rich('STELZEN', 84, 'y'), tu=rich('TÜR', 118, 'y'), fe=rich('FENSTER', 100, 'b'), mv=rich('MEISTE STIMMEN GEWINNEN', 66, 'r'))
yy, xx = np.mgrid[0:H, 0:W]; vig = 1-.30*np.clip((((xx/W-.5)*1.5)**2+((yy/H-.5)*1.35)**2)-.22, 0, 1)[..., None]; vig = vig.astype('float32')
def base(T):
    i = min(int(T*SRC+1e-6), int(round(END*SRC))-1)
    if i < round(C['tuer']*SRC): im = Image.open(f'{FR}/main/{i:05d}.jpg').resize((W, H), Image.LANCZOS)
    else:
        l, r = [Image.open(f'{FR}/{s}/{i:05d}.jpg').resize((600, H), Image.LANCZOS) for s in ('splitL', 'splitR')]; im = Image.new('RGB', (W, H)); im.paste(l, (0, 0)); m = Image.new('L', (600, H), 0); ImageDraw.Draw(m).polygon([(94, 0), (600, 0), (600, H), (34, H)], fill=255); im.paste(r, (480, 0), m); ImageDraw.Draw(im).line([(574, 0), (514, H)], fill='white', width=9)
    return Image.fromarray((np.asarray(im)*vig).astype('uint8'))
def frame(n):
    T = n/FPS; im = base(T)
    k = max(j for j, c in enumerate(CAP) if c[0] <= T+.02); t = T-CAP[k][0]; put(im, CI[k], W/2, 1330, pop(t+.06), 0)
    y = 180
    for r in hud(T):
        x = 42
        for p in r: im.paste(p, (x, y), p); x += p.width+14
        y += 66
    if T < C['typ']:
        for j in range(6):
            q = (T-.7-j*.45)
            if 0 < q < 1.7: put(im, heart, 470+90*math.sin(j*2.1+q*3), 560-330*q, min(1, q*5)*(.95-.35*(j % 2))*min(1, (1.7-q)*3), 14*math.sin(q*5+j))
    s = C['typ']
    if s+.15 < T < C['stelzen']+.1:
        put(im, L['h1'], 285, 480, pop(T-s-.15), 4); arrow(im, (285, 540), (275, 640), pop(T-s-.15)); 
        if T > s+.45: put(im, L['h2'], 760, 420, pop(T-s-.45), -4); arrow(im, (740, 480), (690, 565), pop(T-s-.45))
    if C['stelzen']+.1 < T < C['wochen']-.25: put(im, L['st'], 300, 1090, pop(T-C['stelzen']-.1), 3); arrow(im, (420, 1130), (545, 1215), 1)
    if T >= C['tuer']:
        q = T-C['tuer']; put(im, L['tu'], 285, 470, pop(q)*(1+.04*math.sin(T*8)), 2); 
        if q > .5: put(im, L['fe'], 800, 470, pop(q-.5)*(1+.04*math.sin(T*8+2)), -2)
        if T > C['kommentiere']: put(im, L['mv'], W/2, 1175, pop(T-C['kommentiere']))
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
    for c in ('ende', 'schoen', 'nureine'): seg(c, None, deep)
    for c in ('hihi', 'sekunde'): seg(c, None, high)
    v = v/np.abs(v).max()*.9; fx = np.zeros(N+SR*4)
    def add(t, x, g=1): i = int(max(t, 0)*SR); fx[i:i+len(x)] += x*g
    tt = lambda d: np.arange(int(d*SR))/SR
    def whoosh(d=.38): t = tt(d); return bp(rng.normal(size=len(t)), 500, 3800)*np.sin(np.pi*t/d)**2
    def ding(f, d=.7): t = tt(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t*7)
    def poof(): t = tt(.09); return np.sin(2*np.pi*(420+900*t/.09)*t)*np.exp(-t*30)
    def boing(): t = tt(.5); return np.sin(2*np.pi*(180*t+14*np.sin(2*np.pi*11*t)*np.exp(-t*4)))*np.exp(-t*6)
    def thud(): t = tt(.3); return np.sin(2*np.pi*(90*t-60*t*t))*np.exp(-t*14)
    def knock(): t = tt(.12); return (np.sin(2*np.pi*170*t)+.5*bp(rng.normal(size=len(t)), 300, 1500))*np.exp(-t*45)
    def sweep(a, b, d): t = tt(d); return np.sin(2*np.pi*(a*t+(b-a)*t*t/(2*d)))*np.exp(-t*2/d)
    for c in ('typ', 'heute', 'prinz', 'torben', 'stimme', 'eltern', 'friseur', 'dreck', 'grosser', 'batterie', 'tuer'): add(C[c]-.16, whoosh(), .22)
    for c in CAP:
        if c[2]: add(c[0], poof(), .10)
    for i in range(3): add(.7+i*.45, ding([1047, 1319, 1568][i]), .09)
    add(C['typ']+.35, whoosh(.6), .2); add(C['stelzen']+.1, boing(), .25); add(C['stelzen']+.6, thud(), .5); add(C['fing']-.7, sweep(1300, 400, .65), .10); add(C['fing']+.05, thud(), .6); add(C['fing']+.15, ding(1568), .1)
    for i in range(2): add(C['panik']+i*.18, sweep(500, 1100, .16), .10)
    add(C['perfekt']+.3, ding(1319), .12); add(C['perfekt']+.42, ding(1760), .12); add(C['bauch']+.75, poof(), .3); add(C['alter'], ding(880), .06); add(C['bruch']+.1, boing(), .2); add(C['einzug']+.2, ding(1568), .1); add(C['nie'], ding(2093, .4), .14); add(C['friseur']+.55, poof(), .35)
    for i in range(12): add(C['friseur']+.8+rng.uniform(0, .8), ding(rng.uniform(2200, 4200), .06), .04)
    for i in range(3): add(C['grosser']-.02+i*.14, knock(), .35)
    for i in range(4): add(C['batterie']+i*.4, sweep(980, 980, .12), .07)
    add(C['werwar']-.05, thud(), .5); add(C['tuer']+.5, thud(), .5)
    t = tt(C['grosser']-C['dreck']); add(C['dreck'], np.sign(np.sin(2*np.pi*(185*t+3*np.sin(2*np.pi*5*t))))*.5*(.6+.4*np.sin(2*np.pi*2.2*t)), .035)
    cr = bp(rng.normal(size=N), 350, 1900); g = np.zeros(N)
    for a, b in ((0, C['typ']), (C['wochen'], C['prinz']), (C['knuddel'], C['grosser'])): g[int(a*SR):int(b*SR)] = 1
    k = int(.12*SR); g = np.convolve(g, np.ones(k)/k, 'same'); swell = 1+1.2*np.exp(-((np.arange(N)/SR-C['fing']-.5)/.6)**2); fx[:N] += cr*g*swell*.05
    # music: plucky bass + mallet loop, tension version from 'batterie'
    mu = np.zeros(N+SR*2); beat = 60/126; roots = [48, 45, 41, 43]; hz = lambda n: 440*2**((n-69)/12)
    def pl(n, d, k): t = tt(d); return (np.sin(2*np.pi*hz(n)*t)+.35*np.sin(4*np.pi*hz(n)*t)+.12*np.sin(6*np.pi*hz(n)*t))*np.exp(-t*k)
    for i in range(int(END/beat*2)):
        T = i*beat/2; r = roots[(i//16) % 4]; ten = C['batterie'] <= T < C['tuer']; j = int(T*SR); r = 45 if ten else r; e = i % 8
        def ad(x, g): mu[j:j+len(x)] += (x*g)[:len(mu)-j]
        if e in (0, 3, 4, 6): ad(pl(r-12+(7 if e == 6 else 0), .35, 9), .5)
        if not ten and e in (2, 6): [ad(pl(r+12+q, .2, 18), .14) for q in ((0, 4, 7) if r != 45 else (0, 3, 7))]
        if e % 2 == 0 and not ten: ad(pl(r+24+[0, 7, 4, 12][(i//2) % 4], .3, 14), .13)
        if ten: ad(pl(69+(e % 2), .12, 26), .10)
        h = rng.normal(size=int(.04*SR))*np.exp(-np.arange(int(.04*SR))/SR*110); ad(bp(h, 5000, 12000), .12 if e % 2 else .06)
        if e in (0, 4): t = tt(.16); ad(np.sin(2*np.pi*(55*t+30*(1-np.exp(-t*30))/30*4))*np.exp(-t*18), .45)
    env = np.convolve(np.abs(v), np.ones(4410)/4410, 'same'); duck = 1-.45*np.clip(env*8, 0, 1); x = v+fx[:N]*.9+mu[:N]*duck*.20; x[-int(.25*SR):] *= np.linspace(1, 0, int(.25*SR)); x = np.tanh(x*1.15)*.92
    with wave.open(OUT+'.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('int16').tobytes())
def part(a):
    i, n0, n1 = a; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '1', f'{OUT}.{i}.mp4'], stdin=subprocess.PIPE)
    for n in range(n0, n1): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); return p.wait()
if __name__ == '__main__':
    if len(sys.argv) > 5: frame(int(float(sys.argv[5])*FPS)).save(OUT); sys.exit()
    from multiprocessing import Pool
    sound(); M = int(END*FPS); K = 4; J = [(i, M*i//K, M*(i+1)//K) for i in range(K)]
    with Pool(K) as p: assert not any(p.map(part, J))
    open(OUT+'.txt', 'w').write(''.join(f"file '{os.path.abspath(OUT)}.{i}.mp4'\n" for i in range(K)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', OUT+'.txt', '-i', OUT+'.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '44100', '-movflags', '+faststart', '-shortest', OUT], check=True)
    [os.remove(f'{OUT}.{i}.mp4') for i in range(K)]; os.remove(OUT+'.txt'); os.remove(OUT+'.wav')
