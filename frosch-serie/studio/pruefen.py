"""Bilder einer gerenderten Folge pruefen.
  pruefen.py spruenge <ordner> <von> <bis> <aus.png> [schwelle]   Stellen, die nur EIN Bild lang anders aussehen (Aufblitzen, Aufspringen)
  pruefen.py blatt    <ordner> <von> <bis> <aus.png> [schritt]    Uebersichtsblatt, jedes n-te Bild
  pruefen.py fehlt    <ordner> <von> <bis>                        fehlende oder kaputte Bilder"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
was, D, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
f = lambda i: f'{D}/{i:05d}.jpg'
ids = [i for i in range(lo, hi+1) if os.path.exists(f(i))]
def sheet(cells, w, cols, out):   # cells: (text, [bilder])
    h = max(c.height for _, l in cells for c in l); n = len(cells[0][1]); o = Image.new('RGB', (cols*(n*w+8), (h+4)*-(-len(cells)//cols)))
    for k, (t, l) in enumerate(cells):
        x, y = k % cols*(n*w+8), k//cols*(h+4); [o.paste(c, (x+q*w, y)) for q, c in enumerate(l)]; ImageDraw.Draw(o).text((x+3, y+2), t, fill='yellow')
    o.save(out); print(out, o.size)
if was == 'fehlt':
    kaputt = []
    for i in ids:
        try: Image.open(f(i)).load()
        except OSError: kaputt.append(i)
    print('fehlt', [i for i in range(lo, hi+1) if i not in set(ids)], 'kaputt', kaputt)
elif was == 'blatt':
    l = ids[::int(sys.argv[6]) if len(sys.argv) > 6 else 5]; im = [Image.open(f(i)).convert('RGB') for i in l]
    sheet([(str(i), [z.resize((180, z.height*180//z.width), Image.LANCZOS)]) for i, z in zip(l, im)], 180, 14, sys.argv[5])
else:
    import cv2
    mn = float(sys.argv[6]) if len(sys.argv) > 6 else 8; c, buf = [], []
    def klein(i): z = cv2.imread(f(i)); s = 270/z.shape[1]; return cv2.GaussianBlur(cv2.resize(z, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), (0, 0), 1).astype('float32')
    for i in ids:
        buf = (buf+[(i, klein(i))])[-3:]
        if len(buf) < 3 or buf[2][0]-buf[0][0] != 2: continue
        a, b, d = (x[1] for x in buf); p = np.clip(np.minimum(np.abs(b-a).mean(2), np.abs(b-d).mean(2))-np.abs(a-d).mean(2), 0, None); p = cv2.blur(p, (9, 9))
        for _ in range(3):
            y, x = np.unravel_index(p.argmax(), p.shape); v = float(p[y, x])
            if v < mn: break
            c.append((v, buf[1][0], x, y)); p[max(0, y-30):y+30, max(0, x-30):x+30] = 0
    keep = []
    for v, i, x, y in sorted(c, reverse=True):
        if all(abs(i-j) > 5 or abs(x-X)+abs(y-Y) > 50 for _, j, X, Y in keep): keep.append((v, i, x, y))
    print(len(ids), 'Bilder,', len(keep), 'Stellen (schnelle Bewegung zaehlt mit, bitte ansehen)')
    def aus(i, x, y): z = Image.open(f(i)).convert('RGB'); s = z.width/270; return z.crop([int(q*s) for q in (x-42, y-42, x+42, y+42)]).resize((170, 170), Image.LANCZOS)
    if keep: sheet([(f'{i} {v:.0f}', [aus(i+q, x, y) for q in (-1, 0, 1)]) for v, i, x, y in sorted(keep[:32], key=lambda k: k[1])], 170, 4, sys.argv[5])
