"""words.json (speech recognition) + script -> cues.json, captions.json"""
import json, sys, difflib, re, os
F = sys.argv[1]; sys.path.insert(0, F); from script import CHUNKS
W = json.load(open(F+'/words.json')); total = float(sys.argv[2])
nz = lambda s: re.sub(r'[^a-zäöü0-9]', '', s.lower().replace('ß', 'ss'))
num = {'30': 'dreissig', '30°': 'dreissig', '90': 'neunzig', '17': 'siebzehn', '18': 'achtzehn', '22': 'zweiundzwanzig', '9': 'neun', '6': 'sechs', '3': 'drei', '2': 'zwei'}
hyp = [num.get(nz(w[2]), nz(w[2])) for w in W]; ref = []; own = []
for i, c in enumerate(CHUNKS):
    for w in (c[1]+' '+c[2]).replace('-', ' ' if 'CHEER' not in c[1] else '-').split(): ref.append(nz(w)); own.append(i)
# character-level alignment is robust against split/joined compounds
rs, hs, rt, ht = '', '', [], []
for i, w in enumerate(ref): rs += w; rt += [i]*len(w)
for i, w in enumerate(hyp):
    for k in range(len(w)): ht.append(W[i][0]+(W[i][1]-W[i][0])*k/len(w))
    hs += w
m = {}
for a, b, n in difflib.SequenceMatcher(None, rs, hs, False).get_matching_blocks():
    if n >= 2:
        for k in range(n): m[a+k] = ht[b+k]
caps = []; cues = {}; pos = 0
import bisect
ks = sorted(m)
def at(p):
    if p in m: return m[p]
    j = bisect.bisect(ks, p); lo, hi = ks[max(j-1, 0)], ks[min(j, len(ks)-1)]
    return m[lo]+(m[hi]-m[lo])*((p-lo)/max(hi-lo, 1))
print('matched', round(len(m)/len(rs), 3))
for i, c in enumerate(CHUNKS):
    n = sum(len(ref[k]) for k in range(len(ref)) if own[k] == i); t = round(at(pos), 2) if i else 0; pos += n
    caps.append([t]+list(c[1:]))
    if c[0]: cues[c[0]] = max(0, round(t-.04, 2)) if i else 0
OV = json.load(open(F+'/overrides.json')) if os.path.exists(F+'/overrides.json') else {}
for i, c in enumerate(CHUNKS):
    if c[0] in OV:
        cues[c[0]] = OV[c[0]]
        if c[0] != 'bruch': caps[i][0] = OV[c[0]]
cues['fin'] = total; json.dump(cues, open(F+'/cues.json', 'w')); json.dump(caps, open(F+'/captions.json', 'w'), ensure_ascii=False); print(cues)
