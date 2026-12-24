"""Folge 2: HUD, Einblendungen, Toene. Wird von studio/compose.py in dessen Namensraum ausgefuehrt."""
SPLIT = 'ziehen'; TRENN = 18; WAHL = [('ZIEHEN', 'y'), ('MALEN', 'g')]; DEEP = ('reinigung',); HIGH = ('klar',)
CROWD = ((C['spiel'], C['morgen']),); CHEER = C['spiel']+.6; TENSE = (C['rennt'], C['eingelaufen'])
def hud(T):
    e = 25 if T < C['wokopf'] else 35 if T < C['klar']+.3 else 40; k = 0 if T < C['stinkt'] else 60 if T < C['grosser'] else 100
    r = [[pill([('TAG ', '#fff'), ('2', '#ffc629')]), pill([('17', '#ffc629'), (' TAGE', '#fff')]), pill([('ENTTARNT ', '#fff'), (f'{e}%', '#ff5a5a')], bar=e/100)], [pill([('<3', '#ff7fb0'), (' FROSCH ', '#fff'), ('100', '#ff7fb0')], bar=1), pill([('<3', '#ff7fb0'), (' TORBEN ', '#fff'), ('0', '#ffc629')], bar=0)]]
    if k and T < C['eingelaufen']: r.append([pill([('KÄSEGERUCH ', '#fff'), (f'{k}%', '#c9f04a')], bar=k/100)])
    if T >= C['eingelaufen']: r.append([pill([('FROSCHGRÖSSE ', '#fff'), ('1,97 m', '#8d84a0') if T < C['eingelaufen']+.5 else ('0,28 m', '#7dff6a')], bar=1 if T < C['eingelaufen']+.5 else .14)])
    return r
L = dict(a=rich('ZIEHEN', 104, 'y'), b=rich('MALEN', 104, 'g'), mv=rich('MEISTE STIMMEN GEWINNEN', 66, 'r'), platsch=rich('PLATSCH!', 130, 'g'), ohje=rich('OH-OH!', 120, 'r'), hier=rich('KOPF FEHLT', 78, 'r'), frei=rich('FREI', 70, 'w'), xxs=rich('GRÖSSE XXXS', 88, 'y'))
def overlay(im, T):
    q = T-C['landet']
    if 0 < q < .8: put(im, L['platsch'], W/2, 640, pop(q)*(1+.1*q), -7)
    q = T-C['ohne']
    if .12 < q < C['wokopf']-C['ohne']-.1: put(im, L['hier'], 540, 520, pop(q-.12), 3); arrow(im, (540, 585), (560, 735), pop(q-.12))
    q = T-C['suess']
    for j in range(5):
        t = q-.25-j*.35
        if 0 < t < 1.5 and T < C['salon']: put(im, heart, 330+90*math.sin(j*2.1+t*3), 640-280*t, min(1, t*5)*(.95-.35*(j % 2))*min(1, (1.5-t)*3), 14*math.sin(t*5+j))
    q = T-C['neunzig']-.95
    if 0 < q and T < C['rennt']: put(im, L['ohje'], W/2, 1130, pop(q)*(1+.04*math.sin(T*20)), -4)
    q = T-C['niemand']-.35
    if 0 < q and T < C['zuspaet']: put(im, L['frei'], 665, 700, pop(q), 0); arrow(im, (665, 745), (665, 860), pop(q))
    q = T-C['hamster']-1.0
    if 0 < q and T < C['spiel']: put(im, L['xxs'], W/2, 1130, pop(q), -3)
    if T >= C['ziehen']:
        q = T-C['ziehen']; put(im, L['a'], 285, 470, pop(q)*(1+.04*math.sin(T*8)), 2)
        if T > C['malen']+.3: put(im, L['b'], 800, 470, pop(T-C['malen']-.3)*(1+.04*math.sin(T*8+2)), -2)
        if T > C['kommentiere']: put(im, L['mv'], W/2, 1175, pop(T-C['kommentiere']))
def toene(add, tt, whoosh, ding, poof, boing, thud, knock, sweep):
    for c in ('grosser', 'nurkostuem', 'ausrede', 'suess', 'salon', 'etikett', 'neunzig', 'rennt', 'bus', 'zuspaet', 'hamster', 'spiel', 'morgen', 'siebzehn', 'ziehen'): add(C[c]-.16, whoosh(), .22)
    add(C['springt']+.15, boing(), .25); add(C['springt']+.9, sweep(1300, 350, 1.05), .12); add(C['landet']-.02, thud(), .9); add(C['landet'], whoosh(.5), .5)
    for i in range(7): add(C['landet']+.12+i*.09, knock(), .12)
    add(C['landet']+.75, poof(), .35); add(C['ohne'], thud(), .5); add(C['sofort'], thud(), .4); add(C['reinigung']-.2, sweep(980, 980, .12), .07)
    for i in range(3): add(C['suess']+.3+i*.3, ding([1047, 1319, 1568][i]), .08)
    add(C['dreissig']-.1, ding(1319), .14)
    for i in range(9): add(C['neunzig']+.55+i*.05, knock(), .16)
    for i in range(4): add(C['neunzig']+1.02+i*.16, sweep(1500, 1500, .1), .07)
    n = int((C['bus']-C['rennt'])/.165)
    for i in range(n): add(C['rennt']+i*.165, knock(), .2)
    t = tt(C['zuspaet']-C['bus']); f = 62+6*np.sin(2*np.pi*.35*t); add(C['bus'], np.sin(2*np.pi*np.cumsum(f)/SR)*.6*(1+.3*np.sin(2*np.pi*23*t))*np.minimum(1, np.minimum(t*5, (t[-1]-t)*5)), .10)
    add(C['bus']+.1, ding(988, .5), .1); add(C['bus']+.32, ding(784, .6), .1); add(C['niemand']-.1, whoosh(.5), .25); add(C['zuspaet']+.15, sweep(900, 500, .4), .08); add(C['eingelaufen']+.4, sweep(1400, 380, .5), .14); add(C['hamster'], poof(), .35); add(C['hamster']+.35, whoosh(.6), .2)
    for i in range(6): add(C['hamster']+.9+i*.12, sweep(2200, 2700, .05), .05)
    t = tt(C['ausrede']-C['nurkostuem']); add(C['landet']+1.7, (np.sign(np.sin(2*np.pi*(190*t+3*np.sin(2*np.pi*5*t))))*.5*(.6+.4*np.sin(2*np.pi*2.2*t)))[:int(1.3*SR)], .035)
    add(C['klar'], boing(), .12); add(C['kein'], thud(), .6); add(C['ziehen']+.4, sweep(300, 700, .5), .08); add(C['malen']+.3, poof(), .3)
    m = rng.normal(size=int((C['etikett']-C['salon'])*SR)); t = np.arange(len(m))/SR; add(C['salon'], bp(m, 200, 900)*(.5+.5*np.sin(2*np.pi*1.6*t)), .05)
