"""Folge 1: HUD, Einblendungen, Toene. Wird von studio/compose.py in dessen Namensraum ausgefuehrt."""
HOEHE = {'STELZEN': 1590}; SPLIT = 'tuer'; WAHL = [('TÜR', 'y'), ('FENSTER', 'b')]; DEEP = ('ende', 'schoen', 'nureine'); HIGH = ('hihi', 'sekunde')
CROWD = ((0, C['typ']), (C['wochen'], C['prinz']), (C['knuddel'], C['grosser'])); CHEER = C['fing']; TENSE = (C['batterie'], C['tuer'])
def hud(T):
    r = [[pill([('TAG ', '#fff'), ('1', '#ffc629')])]]
    if C['wochen'] <= T < C['heute']: r[0].append(pill([('VOR 2 WOCHEN', '#2a1a10')], (255, 198, 41, 240)))
    if T >= C['torben']+.4:
        e = 0 if T < C['ichbin']+.6 else 10 if T < C['sekunde']+.3 else 25
        r[0] += [pill([('18', '#ffc629'), (' TAGE', '#fff')]), pill([('ENTTARNT ', '#fff'), (f'{e}%', '#ff5a5a' if e else '#ffc629')], bar=e/100)]; r.append([pill([('<3', '#ff7fb0'), (' FROSCH ', '#fff'), ('100', '#ff7fb0')], bar=1), pill([('<3', '#ff7fb0'), (' TORBEN ', '#fff'), ('0', '#ffc629')], bar=0)])
    return r
L = dict(h1=rich('1,62 m', 78, 'y'), h2=rich('1,97 m', 78, 'b'), st=rich('STELZEN', 84, 'y'), tu=rich('TÜR', 118, 'y'), fe=rich('FENSTER', 100, 'b'), mv=rich('MEISTE STIMMEN GEWINNEN', 66, 'r'))
def overlay(im, T):
    if T < C['typ']:
        for j in range(6):
            q = (T-.7-j*.45)
            if 0 < q < 1.7: put(im, heart, 470+90*math.sin(j*2.1+q*3), 560-330*q, min(1, q*5)*(.95-.35*(j % 2))*min(1, (1.7-q)*3), 14*math.sin(q*5+j))
    s = C['typ']
    if s+.15 < T < C['stelzen']+.1:
        put(im, L['h1'], 285, 480, pop(T-s-.15), 4); arrow(im, (285, 540), (275, 640), pop(T-s-.15)); 
        if T > s+.45: put(im, L['h2'], 760, 420, pop(T-s-.45), -4); arrow(im, (740, 480), (690, 565), pop(T-s-.45))
    if C['stelzen']+.1 < T < C['wochen']-.4: q = pop(T-C['stelzen']-.1); put(im, L['st'], 245, 1310, q, 3); arrow(im, (395, 1345), (528, 1392), q)
    if T >= C['tuer']:
        q = T-C['tuer']; put(im, L['tu'], 285, 470, pop(q)*(1+.04*math.sin(T*8)), 2); 
        if q > .5: put(im, L['fe'], 800, 470, pop(q-.5)*(1+.04*math.sin(T*8+2)), -2)
        if T > C['kommentiere']: put(im, L['mv'], W/2, 1175, pop(T-C['kommentiere']))
def toene(add, tt, whoosh, ding, poof, boing, thud, knock, sweep):
    for c in ('typ', 'heute', 'prinz', 'torben', 'stimme', 'eltern', 'friseur', 'dreck', 'batterie', 'tuer'): add(C[c]-.16, whoosh(), .22)
    for i in range(3): add(.7+i*.45, ding([1047, 1319, 1568][i]), .09)
    add(C['typ']+.35, whoosh(.6), .2); add(C['stelzen']+.1, boing(), .25); add(C['stelzen']+.6, thud(), .5); add(C['fing']-.7, sweep(1300, 400, .65), .10); add(C['fing']+.05, thud(), .6); add(C['fing']+.15, ding(1568), .1)
    for i in range(2): add(C['panik']+i*.18, sweep(500, 1100, .16), .10)
    add(C['perfekt']+.3, ding(1319), .12); add(C['perfekt']+.42, ding(1760), .12); add(C['bauch']+.75, poof(), .3); add(C['alter'], ding(880), .06); add(C['bruch']+.1, boing(), .2); add(C['einzug']+.2, ding(1568), .1); add(C['nie'], ding(2093, .4), .14); add(C['friseur']+.55, poof(), .35)
    for i in range(12): add(C['friseur']+.8+rng.uniform(0, .8), ding(rng.uniform(2200, 4200), .06), .04)
    for i in range(3): add(C['grosser']-.30+i*.14, knock(), .35)   # klopft in der Pause davor, sonst verdeckt es das Wort
    for i in range(4): add(C['batterie']+i*.4, sweep(980, 980, .12), .07)
    add(C['werwar']-.05, thud(), .5); add(C['tuer']+.5, thud(), .5)
    t = tt(C['grosser']-C['dreck']); add(C['dreck'], np.sign(np.sin(2*np.pi*(185*t+3*np.sin(2*np.pi*5*t))))*.5*(.6+.4*np.sin(2*np.pi*2.2*t)), .035)
