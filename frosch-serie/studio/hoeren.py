"""Ton pruefen, ohne hinzuhoeren: Sprache im fertigen Video erkennen (samt Musik und Geraeuschen) und mit den Untertiteln vergleichen.
  python studio/hoeren.py folgeN <video.mp4 | erkannt.json> [grenze]     grenze: ab so viel Sekunden Versatz melden (0.2)
Meldet je Untertitel, wie viel davon zu hoeren ist und um wie viel er vor oder nach der Stimme kommt."""
import difflib, json, os, re, subprocess, sys
import numpy as np
F, V = sys.argv[1:3]; GR = float(sys.argv[3]) if len(sys.argv) > 3 else .2; CAP = json.load(open(F+'/captions.json'))
ton = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
if V.endswith('.json'): H = json.load(open(V))
else:
    from faster_whisper import WhisperModel
    seg, _ = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=int(os.environ.get('KERNE', 4))).transcribe(ton(V), language='de', word_timestamps=True, condition_on_previous_text=False)
    H = [(w.word.strip(), w.start, w.end) for s in seg for w in s.words]
num = {'30': 'dreissig', '90': 'neunzig', '17': 'siebzehn', '18': 'achtzehn', '22': 'zweiundzwanzig', '9': 'neun', '6': 'sechs', '3': 'drei', '2': 'zwei'}
nz = lambda s: (lambda t: num.get(t, t))(re.sub(r'[^a-zäöü0-9]', '', s.lower().replace('ß', 'ss')))
ref = [nz(w) for c in CAP for w in (c[1]+' '+c[2]).replace('-', ' ').split()]; own = [i for i, c in enumerate(CAP) for w in (c[1]+' '+c[2]).replace('-', ' ').split()]
hyp = [nz(w[0]) for w in H]; A = ''.join(ref); B = ''.join(hyp)   # Buchstaben statt Woerter: zusammengesetzte Woerter stoeren so nicht
oa = [own[i] for i, w in enumerate(ref) for _ in w]; wb = [i for i, w in enumerate(hyp) for _ in w]
hit = {a+k: b+k for a, b, n in difflib.SequenceMatcher(None, A, B, False).get_matching_blocks() if n > 1 for k in range(n)}
v = ton(F+'/stimme.mp3'); E = np.sqrt((v[:len(v)//320*320].reshape(-1, 320)**2).mean(1)); leise = E < .03*E.max()   # Lautstaerke der reinen Stimme je 20 ms
def einsatz(a, b):   # die Erkennung haengt Pausen gern vorn an ein Wort an: der echte Anfang ist das Ende der Pause
    i, j = int(a*50), min(int(b*50), len(leise))
    for k in range(i, i+int((j-i)*.6)+1):
        if leise[k:k+4].all() and k+4 <= j:
            while k < j and leise[k:k+2].any(): k += 1   # ein kurzer Atmer zaehlt nicht
            return k/50 if k < j else a
    return a
print(f'{len(H)} Woerter erkannt, {100*len(hit)/len(A):.0f} % der Untertitel gehoert'); dt = []
for i, c in enumerate(CAP):
    p = [k for k in range(len(A)) if oa[k] == i]; g = [k for k in p if k in hit]; q = len(g)/max(len(p), 1); w = H[wb[hit[p[0]]]] if p and p[0] in hit else None; d = c[0]-einsatz(w[1], w[2]) if w else None
    if d is not None and i: dt.append(d)
    if q < .75 or (d is not None and i and abs(d) > GR): print(f'  {c[0]:6.2f} s  {100*q:3.0f} %  Versatz {"?" if d is None else f"{d:+.2f} s"}  {" ".join(c[1:3]).strip()}  | gehoert: {" ".join(H[j][0] for j in sorted({wb[hit[k]] for k in g})) or "-"}')
print(f'Untertitel gegen Stimme: Median {np.median(dt)*1000:+.0f} ms, groesster Versatz {max(dt, key=abs)*1000:+.0f} ms')
