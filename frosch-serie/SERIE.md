# Der Froschkönig von Moorstadt: Serienplan

Cheer-Captain Mila (22) liebt Quaki, das Frosch-Maskottchen. Darin steckt Torben (22) auf Stelzen.
18 Tage bis Saisonende = 18 Folgen. Jede Folge endet mit einer Abstimmung, und die Kommentare entscheiden.

**HUD:** TAG · TAGE ÜBRIG · ENTTARNT % · ♥ FROSCH · ♥ TORBEN
**Bauplan je Folge (60-70 s):** Hook (0-5 s) → Problem → 3-4 schnelle Gags → Mila kommt gefährlich nah → A oder B?

| Tag | Idee | Abstimmung |
|---|---|---|
| 1 | Mila folgt den Froschspuren bis zu Torbens Tür | Tür oder Fenster |
| 2 | Torben landet im Müllcontainer; Mila wäscht den Frosch bei 90 Grad, und er läuft ein | Ziehen oder Malen |
| 3 | Erster Friseurbesuch ohne Müslischüssel | Locken oder Glatze |
| 4 | Fitnessstudio: Die Hantel gewinnt | Trainer oder YouTube |
| 5 | Mila will ein Date, mit dem Frosch | Restaurant oder Picknick |
| 6 | Restaurant: Wie isst man mit Froschkopf? | Suppe oder Spaghetti |
| 7 | Torben trifft Mila ohne Kostüm. Sie gibt ihm ihre Jacke zum Halten | Ansprechen oder weglaufen |
| 8 | Seine Eltern kündigen Besuch an | Putzen oder umziehen |
| 9 | Halbzeit: Rivalen-Maskottchen (ein Storch!) schöpft Verdacht | Bestechen oder Tanzduell |
| 10-17 | Folgen aus den Kommentaren; ♥ TORBEN steigt langsam, ENTTARNT auch | jeweils A/B |
| 18 | Der Kuss: Wird aus dem Frosch ein Prinz? | Finale |

**Andere Staffeln (neues Tier, neues Mädchen):** Hai & Schwimm-Kapitänin Jule · Hahn & Fußballerin Aylin · Yeti & Eishockey-Torhüterin Frieda

## Neue Folge bauen
1. `folgeN/script.py` (Untertitel und Cues) schreiben, Stimme als `stimme.mp3` aufnehmen, Wortzeiten in `words.json`.
2. `python studio/timing.py folgeN <Sekunden>` erzeugt die Schnittzeiten.
3. Vorschau aller Bilder: `SPP=2 RES=270 studio/rendern.sh N <ordner> "<einstellungen>"`, dann `python studio/pruefen.py spruenge ...` und `blatt ...`.
   Endfassung: derselbe Befehl mit `SPP=6 RES=720` in einen neuen Ordner (4 Kerne: rund 1,5 Stunden je Folge). `splitL`/`splitR` landen in eigenen Ordnern.
4. HUD, Einblendungen und Töne stehen in `folgeN/effekte.py`.
5. `SRCFPS=30 python studio/compose.py folgeN <ordner> folgeN/stimme.mp3 folgeN.mp4`
6. `python studio/hoeren.py folgeN folgeN.mp4` erkennt die Sprache im fertigen Ton: Ist jede Zeile trotz Musik und Geräuschen zu verstehen, und kommen die Untertitel mit der Stimme?

**Vor der Endfassung ansehen:** Trägt jede Figur über alle Szenen dasselbe (Froschkopf, Bananenschale, Flecken, Ausweis)? Greifen Hände wirklich um Dinge herum? Blitzt am Bildrand etwas nur ein Bild lang auf? Liegt ein Geräusch genau auf einem kurzen Wort?

Figuren stehen in `studio/kit.py`, Kulissen in `studio/sets.py` und `studio/sets2.py`, die Einstellungen in `studio/shots.py` (Folge 1) und `studio/shots2.py` (Folge 2).
Schrift: Barlow Semi Condensed (SIL Open Font License).
