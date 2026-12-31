# 11.11. – Aufruf: 1111 Follower

6-Sekunden-Video (1080×1920, 30 fps, Hochformat für Reels/TikTok/Stories),
gebaut mit **HyperFrames** und **Remotion**:

| Teil | Tool | Datei |
|---|---|---|
| Hintergrund, Lichtstrahlen, Ringe, Zähler 0 → 1111, Konfetti | HyperFrames | `hyperframes/bg/index.html` |
| Kopf-Foto, Text „Hilf mir am 11.11. zu 1111 Followern!“, Button „JETZT FOLGEN!“ | Remotion | `remotion/src/Aufruf1111.tsx` |

Fertiges Video: `remotion/out/aufruf-1111.mp4`

## Video 2: „Gemeinsam wachsen“

6 Sekunden, Foto vollflächig: „Lasst uns einander stärken – Gemeinsam wachsen –
Gemeinsam ans Ziel – Folgt mir, ich folge euch!“ mit @aufbruchsvision und
Fortschrittsbalken „11.11. · Ziel: 1111 Follower“.

| Teil | Tool | Datei |
|---|---|---|
| Foto mit Zoom, Sonnenlicht, Abdunklung, Lichtblitz | HyperFrames | `hyperframes/photo/index.html` |
| Texte, Ziel-Leiste, @aufbruchsvision | Remotion | `remotion/src/GemeinsamWachsen.tsx` |

Fertiges Video: `remotion/out/gemeinsam-wachsen.mp4`

## Video 3: Tanz-Video

6 Sekunden mit eigenem Beat (120 BPM): Freisteller aus dem Bootsfoto „tanzt“
im Takt (Wippen, Hüpfen, Drehen) vor Disco-Lichtern. Texte: „Lasst uns gemeinsam
wachsen! – 11.11. · Ziel: 1111 Follower – Folgt mir, ich folge euch!“

| Teil | Tool | Datei |
|---|---|---|
| Freistellen (`hyperframes remove-background`), Tanzbewegung, Lichter | HyperFrames | `hyperframes/dance/index.html` |
| Texte im Takt, @aufbruchsvision, Musik | Remotion | `remotion/src/TanzVideo.tsx`, `remotion/scripts/beat.py` |

Fertiges Video: `remotion/out/tanz-video.mp4`

## Video 4: „Was, wenn ich es nicht schaffe?“

6 Sekunden, Freisteller der Frau aus dem Urlaubsfoto. Bis 3 s grau mit Regen
(„Was, wenn ich es nicht schaffe? – …finanziell frei zu sein? Ein zweites
Standbein?“), dann Lichtblitz und Urlaubstraum in Farbe mit Sonne, Meer und
Palmen („Und was, wenn doch? – Zweifeln ist erlaubt. Aufgeben nicht.“).

| Teil | Tool | Datei |
|---|---|---|
| Freisteller, Regen, Umschwung Grau → Farbe, Sonne, Palmen | HyperFrames | `hyperframes/traum/index.html` |
| Texte, @aufbruchsvision | Remotion | `remotion/src/ZweifelTraum.tsx` |

Fertiges Video: `remotion/out/zweifel-traum.mp4`

## Video 5: „Meine Wünsche bekommen ein Gesicht“ (KI-Zwilling)

6 Sekunden. Sonntagabend unter Sternen, die Uhr rast, ich in Grau („Sonntagabend.
Morgen gehört meine Zeit wieder anderen.“). Dann löst sich mein Zwilling als
leuchtendes Hologramm aus mir heraus („Meine Wünsche bekommen ein Gesicht.“),
Lichtblitz, Morgenlicht, der Zwilling wird echt („Ich will meine Zeit selbst
bestimmen.“).

| Teil | Tool | Datei |
|---|---|---|
| Nacht, Uhr, Zwilling mit Hologramm-Linien, Morgenlicht | HyperFrames | `hyperframes/zwilling/index.html` |
| Texte, @aufbruchsvision | Remotion | `remotion/src/Zwilling.tsx` |

Fertiges Video: `remotion/out/zwilling.mp4`

## Serie „2. Einkommen mit KI“ (8 Reels)

Acht Reels à 12 Sekunden im Stil des Karussells: Navy und Creme, Logo-Wellen,
überall die gut lesbare fette Schrift (Montserrat). Musik: eigener Ukulele-Beat
mit 112,5 BPM (`remotion/scripts/ki-beat.py`, lizenzfrei), jeder Bildwechsel fällt
auf den Takt und bekommt einen Glocken-Ton. Jedes Reel beginnt mit einer Hook, danach
wechselt das Bild alle 1,6 Sekunden: Titel, drei Schritte, „Merke dir“, Aufruf.
Es gibt nur zwei Fotos, abwechselnd: Hocke am Steg und schwarzer Blazer.

| Nr | Hook | Tipp | Video |
|---|---|---|---|
| 1 | Einmal erstellen. Immer wieder verkaufen. | Digitale Produkte | `remotion/out/ki-tipp-1.mp4` |
| 2 | Jedes Café in deiner Stadt braucht das. | Social Media für lokale Firmen | `remotion/out/ki-tipp-2.mp4` |
| 3 | Spazieren gehen und dabei Content machen? | Kurzvideos ohne Stress | `remotion/out/ki-tipp-3.mp4` |
| 4 | Deine Prompts sind bares Geld wert. | Prompt-Vorlagen verkaufen | `remotion/out/ki-tipp-4.mp4` |
| 5 | Empfehlen statt verkaufen – und trotzdem verdienen. | Affiliate mit KI-Content | `remotion/out/ki-tipp-5.mp4` |
| 6 | Deine Idee auf 1000 Tassen – ohne Risiko. | Print-on-Demand | `remotion/out/ki-tipp-6.mp4` |
| 7 | Was du heute über KI lernst, suchen andere morgen. | Bring anderen KI bei | `remotion/out/ki-tipp-7.mp4` |
| 8 | Warum die meisten aufgeben – und du nicht. | Dranbleiben schlägt Talent | `remotion/out/ki-tipp-8.mp4` |

| Teil | Tool | Datei |
|---|---|---|
| Creme-Hintergrund: unscharfer See, Schleier, Logo-Wellen, Lichtpunkte | HyperFrames | `hyperframes/creme/index.html` |
| Schnitte, Fotos, Hook, Schritte, Fazit, Aufruf, Logo | Remotion | `remotion/src/KiTippVideo.tsx`, Texte in `remotion/src/kiTipps.ts` |
| Fotos | – | `remotion/public/foto-hocke.jpg`, `remotion/public/foto-blazer.png` |

```bash
npm run render:ki-szenen   # Creme-Hintergrund
npm run render:ki-tipps    # alle 8 Reels
```

### Mit eigener Stimme (Voice-over)

Aufnahme in `remotion/public/voice-tipp-N.wav` (aufbereitet mit
`ffmpeg -af "highpass=f=80,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=3,loudnorm=I=-14"`),
dazu in `kiTipps.ts` beim Tipp `voice: { src, cuts }` mit den Satzanfängen in Sekunden.
Die Bilder wechseln dann mit den Sätzen, lange Sätze bekommen zwei Bilder, die Musik
(`ki-beat-32.wav`) läuft leise darunter. Mit `subs` laufen Untertitel in Schriftsprache
zur Mundart-Stimme mit.

```bash
cd remotion && npx remotion render KiTipp1 out/ki-tipp-1-voice.mp4
```

### Texte selbst ändern

Jeder Text ist änderbar: `hook`, Etikett oben, Überschrift (`small`, `big`), die drei
Schritte (`steps`), `fazit` und `cta`.

1. **Dauerhaft:** in `remotion/src/kiTipps.ts` die Wörter zwischen den
   Anführungszeichen ersetzen (geht auch direkt auf GitHub mit dem Stift-Symbol),
   dann `npm run render:ki-tipps`.
2. **Ausprobieren in Remotion Studio:** `cd remotion && npx remotion studio`,
   Tipp links wählen, rechts unter „Props“ die Texte tippen, Vorschau sofort,
   dann „Render“.
3. **Einmalig beim Rendern:**

```bash
cd remotion
npx remotion render KiTipp1 out/ki-tipp-1-neu.mp4 --props='{"nr":1,"big":"Mein Titel","steps":["Eins","Zwei","Drei"],"fazit":"Mein Fazit"}'
```

Nicht angegebene Texte bleiben wie in `kiTipps.ts`.

## Reel „Folge mir“

12 Sekunden, pro Bild eine kurze Aussage in grosser, fetter Schrift, alle 1,3 s
ein Wechsel: „Ein Gehalt ist kein Plan B.“ → „Dein 2. Einkommen. Mit KI.“ →
„Ohne zu kündigen.“ → „Ohne Vorwissen.“ → „10 Minuten pro Tag.“ → „Ich zeige dir
jeden Schritt.“ → „Ehrlich. Einfach. Echt.“ → „Folge mir @aufbruchsvision“.
Musik: eigener Beat mit Klavier und Ukulele, 90 BPM, ein Wechsel alle 2 Schläge.
Texte in `remotion/src/FolgeMir.tsx` (`FOLGE_MIR`), Video `remotion/out/folge-mir.mp4`.

## Reel „Autofahrt“

10 Sekunden aus deinem echten Video (`remotion/public/auto-fahrt.mp4`, aus IMG_8262.mov),
darüber dein bester Hook in drei Zeilen: „Niemand kommt, um dir das Leben aufzubauen, …“.
Texte in `remotion/src/AutoFahrt.tsx`, Video `remotion/out/auto-fahrt.mp4`.

## Reel „Fertigmachen“

8 Sekunden aus IMG_8246.mov (`remotion/public/fertig-machen.mp4`): ich schminke mich,
oben die Geschichte „Bachelor. Master. Jahrelange Erfahrung. – Und trotzdem das Gefühl:
Reicht das nicht? – Darum baue ich mir jetzt meinen Plan B. Folge mir.“
Gleiche Vorlage wie „Autofahrt“ (`remotion/src/AutoFahrt.tsx`, `FERTIG_MACHEN`).
Variante mit „Du“-Hook („Du hast alles richtig gemacht – und trotzdem reicht es nicht?“):
`FERTIG_MACHEN_DU`, Video `remotion/out/fertig-machen-du.mp4`.

## Gedanken-Reels (Stil der erfolgreichsten Reels)

Sand unter Wasser (HyperFrames, `hyperframes/wasser/index.html`), weisse Schrift,
in der ersten 1,6 s ein Riesen-Hook (2–4 Wörter), danach alle 2,2 s eine Zeile, kurz danach
die Frage „Kennst du das? Schreib ein 🤍“, alles weich eingeblendet, dazu ruhiges Klavier
(`remotion/public/gedanke-klavier.wav`, `ki-beat.py ruhig`). Texte in `remotion/src/Gedanke.tsx` (`GEDANKEN`),
Videos `remotion/out/gedanke-1.mp4` bis `gedanke-3.mp4`.

```bash
npm run render:wasser && npm run render:gedanken
```

## Vorstellung zum Anpinnen

Karussell mit 4 Folien (1080×1350) im Gedanken-Look: „Hi, ich bin Yvonne. … Mein grosser
Traum: eine Weltreise.“ mit weissem Balken „Das hätte ich aber nicht erwartet 😊👉“, dann
„… wie viel Freude mir das macht!“, „Das erwartet dich hier“ und „Lust, mitzukommen?“.
Texte in `remotion/src/Vorstellung.tsx`, Bilder `remotion/out/vorstellung-1.png` bis `-4.png`
(`npm run render:vorstellung`).

## Werbung für den Gratis-Guide (Sales Circle)

„Strategischer Einstieg ins digitale Einkommen“: Gedanken-Reels 4–6 mit „Kommentiere START“
(`remotion/out/gedanke-4.mp4` bis `-6.mp4`) und zwei Story-Bilder mit Platz für den
Link-Sticker (`remotion/out/pdf-story-1.png`, `-2.png`, `npm run render:pdf-stories`).

## Reel „Schreib der KI nie…“ (ich spreche in die Kamera)

26 Sekunden aus meinem Laptop-Video: oben ❌ «Erstelle mir eine Hook.», Untertitel zu den übrigen Sätzen, ab „Schreib stattdessen“
unten der bessere Prompt als ✅-Karte, am Schluss „Kommentiere START 👇“. Stimme aufbereitet,
leises Klavier darunter. Vorlage `remotion/src/Sprechvideo.tsx` (`HOOK_PROMPT`, Zeiten in Sekunden),
Video `remotion/out/hook-prompt.mp4`.

Version ohne Text zum Beschriften in Instagram Edits: `remotion/out/hook-prompt-ohne-text.mp4`
(Anfang näher am Gesicht, ab 3,6 s etwas weiter; Stimme + leises Klavier).

Hintergrund unscharf (Porträtmodus), damit man die Wohnung nicht erkennt:

```bash
npx --prefix hyperframes hyperframes remove-background original.mp4 -o remotion/public/hook-prompt-ich.webm --quality best
ffmpeg -i original.mp4 -c:v libvpx-vp9 -i remotion/public/hook-prompt-ich.webm -filter_complex \
  "[0:v]scale=1080:1920,boxblur=28:2,eq=brightness=-0.03:saturation=0.9[bg];[1:v]scale=1080:1920,format=rgba[fg];[bg][fg]overlay=0:0,format=yuv420p" \
  -an remotion/public/hook-prompt-portrait.mp4
```

## Video: Hoppelhase

8 Sekunden auf einer Frühlingswiese, für Kinder: ein hellbrauner Hase mit riesigen Ohren,
riesigen Zähnen und zwei Armen hoppelt herein, bleibt stehen, blinzelt und winkt, macht einen
Freudensprung mit hochgerissenen Armen und hoppelt rechts wieder hinaus.

| Teil | Tool | Datei |
|---|---|---|
| Himmel, Sonne mit Strahlen, Wolken, Hügel, wehendes Gras, Blumen, Schmetterling | HyperFrames | `hyperframes/wiese/index.html` |
| Hase (SVG), Hoppeln, Ohren, Winken, Freudensprung, Schatten | Remotion | `remotion/src/Hoppelhase.tsx` |
| Fröhliche Melodie (Ukulele, Glockenspiel, 150 BPM, Landungen im Takt, lizenzfrei) | Python | `remotion/scripts/hasen-musik.py` |

Fertiges Video: `remotion/out/hoppelhase.mp4`

```bash
npm run render:wiese && npm run render:hoppelhase
```

Farben des Hasen oben in `Hoppelhase.tsx` (`FELL`, `FELL_DUNKEL`, `CREME`, `ROSA`).

## Video: Hoppelhase in 3D (Stil „Duke the Beaver“)

10 Sekunden, plastischer 3D-Hase mit Fell: hellbraun, cremefarbener Bauch, riesige Ohren,
zwei grosse Zähne, verschmitzter Blick. Er sitzt im Adirondack-Gartenstuhl und trinkt Tee,
stellt die Tasse aufs Tischchen, springt auf den Rasen, hoppelt dreimal, macht einen
Freudensprung und winkt. Dazu die fröhliche Kinder-Melodie (Landungen im Takt).

| Teil | Tool | Datei |
|---|---|---|
| 3D-Garten, Stuhl, Tasse, Hase mit Fell-Shader, Bewegung, Kamera | HyperFrames + Three.js | `hyperframes/hase3d/index.html` |
| Musik darunter | Remotion | `remotion/src/Hoppelhase3D.tsx`, `remotion/scripts/hasen-musik.py` |

Fertiges Video: `remotion/out/hoppelhase-3d.mp4`

```bash
npm run render:hase3d-bg && npm run render:hase3d
```

Fellfarben oben im Hasen-Teil von `index.html` (`FELL`, `FELL_SPITZE`, `CREME`).

## Eigenes Foto einsetzen

Ersetze `remotion/public/kopf.png` durch dein Foto (quadratisch, Gesicht mittig) und rendere neu.

## Rendern

```bash
npm run install:all
npx --prefix hyperframes hyperframes browser ensure   # Chrome für HyperFrames
npm run render                                        # erst HyperFrames, dann Remotion
```

Ohne Zugriff auf remotion.media kann Remotion einen vorhandenen Chrome nutzen:
`REMOTION_BROWSER=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell npm run render`

## Video: Earth Zoom auf eine Luxusvilla bei Nacht

10 Sekunden im Stil „Google-Earth-Zoom“: Die echte Erde aus dem All (NASA Blue Marble,
Stadtlichter bei Nacht, Wolken, Sternenhimmel), die Kamera stürzt Richtung Riviera, fliegt
durch die Wolken, sinkt senkrecht über Stadtlichter, Küste, Nachbarvillen mit Pools und Wald
und kippt am Schluss vor eine moderne Luxusvilla auf der Klippe. Beim Ankommen gehen
nacheinander die Lichter an: Erdgeschoss, Obergeschoss, Gartenleuchten, Palmen, Feuerschalen,
LED-Bänder und Downlights im Vordach. Dazu eigener Klang: Weltraum-Teppich, Whoosh durch die
Wolken, Aufschlag, warmer Akkord und Glöckchen bei jedem Licht.

| Teil | Tool | Datei |
|---|---|---|
| Globus, Wolken-Durchflug, Küste, Villa, Lichter, Kamera (Three.js mit Bloom) | HyperFrames + Three.js | `hyperframes/erde/index.html` |
| Klang (lizenzfrei, eigene Synthese) | Python | `remotion/scripts/erde-sound.py` |
| Erd-Texturen (NASA, aus dem npm-Paket `three-globe`) | – | `hyperframes/erde/assets/` |

Fertiges Video: `remotion/out/earth-zoom-villa.mp4`

```bash
npm run render:erde-bg && npm run render:erde
```

Zeitpunkte der Lichter stehen unten in `index.html` (`an(7.15)`, `an(7.45)`, …), das Ziel auf
der Erde oben (`ZIEL`, Breiten-/Längengrad).

## Video: Earth Zoom zum Weihnachtsmann

12 Sekunden im gleichen „Google-Earth-Zoom“-Stil: die Erde aus dem All mit leuchtendem
Nordlicht-Oval über der Arktis, die Kamera stürzt nach Lappland, fliegt durch die Wolken,
sinkt über verschneite Wälder und Dorflichter zum Polarkreis bei Rovaniemi und kippt vor eine
rote Holzhütte mit Schneedach und Eiszapfen. Am Himmel tanzt das Nordlicht, es schneit. Vor
der Hütte steht der Weihnachtsmann mit Laterne, lacht „Ho! Ho! Ho!“ und winkt. Daneben das
Rentier mit roter Nase, der Schlitten mit Geschenkesack und ein Weihnachtsbaum. Nacheinander
gehen Fenster, Lichterkette, Laternen, Baumlichter, Stern und Rentiernase an.
Dazu: Weltraum-Klang, Whoosh, Winterwind, Schlittenglöckchen und „Jingle Bells“ als
Glockenspiel (Melodie gemeinfrei, alles eigene Synthese).

| Teil | Tool | Datei |
|---|---|---|
| Globus, Nordlicht, Lappland, Hütte, Weihnachtsmann, Rentier, Lichter, Kamera (Three.js mit Bloom) | HyperFrames + Three.js | `hyperframes/santa/index.html` |
| Klang (lizenzfrei, eigene Synthese) | Python | `remotion/scripts/santa-sound.py` |
| Erd-Texturen (NASA, aus dem npm-Paket `three-globe`) | – | `hyperframes/santa/assets/` |

Fertiges Video: `remotion/out/earth-zoom-santa.mp4`

```bash
npm run render:santa-bg && npm run render:santa
```

Zeitpunkte der Lichter und des Winkens stehen unten in `index.html` (`an(7.15)`, `heb`,
`wink`), das Ziel auf der Erde oben (`ZIEL`, Breiten-/Längengrad).

## Video: Earth Zoom nach Bern vor das Bundeshaus

12 Sekunden im gleichen „Google-Earth-Zoom“-Stil, diesmal bei Tag: die Erde aus dem All über
Europa, die Kamera stürzt in die Schweiz, fliegt durch die Wolken, sinkt senkrecht über die
türkisfarbene Aareschlaufe und die roten Ziegeldächer der Berner Altstadt und kippt auf dem
Bundesplatz auf Augenhöhe. Vor dem Bundeshaus mit der grünen Kupferkuppel und der wehenden
Schweizer Fahne steht Jean Hutmacher in Mantel, rotem Schal und Hut. Die 26 Wasserdüsen
(eine pro Kanton) springen an, Jean zieht zum Gruss den Hut, dann erscheint die
Namenseinblendung „Jean Hutmacher – vor dem Bundeshaus, Bern“.
Dazu: Weltraum-Klang, Whoosh, Höhenwind, Plätschern der Wasserspiele, Kirchenglocken aus der
Altstadt, Tauben und ein Alphorn-Ruf mit Echo (alles eigene Synthese).

| Teil | Tool | Datei |
|---|---|---|
| Globus, Aare, Altstadt, Bundeshaus, Wasserspiele, Fahne, Figur, Kamera (Three.js mit Schatten) | HyperFrames + Three.js | `hyperframes/bern/index.html` |
| Klang (lizenzfrei, eigene Synthese) | Python | `remotion/scripts/bern-sound.py` |
| Erd-Texturen (NASA, aus dem npm-Paket `three-globe`) | – | `hyperframes/bern/assets/` |

Fertiges Video: `remotion/out/earth-zoom-bern.mp4`

```bash
npm run render:bern-bg && npm run render:bern
```

Den Namen und die Zeilen der Einblendung änderst du oben in `index.html` (`<div id="name">`),
das Ziel auf der Erde über `ZIEL` (Breiten-/Längengrad), Zeitpunkt des Hutziehens über `heb`
und `lift` unten in der Zeitachse.

## Video: Glückliches, friedliches, erfolgreiches und gesundes 2027

20,5 Sekunden Neujahrsgruss, ein einziges Bild ohne Schnitt: Winternacht am Bergsee, über dem
Wasser leuchtet «2026». Um Mitternacht läuten die Glocken und die 6 wird zur 7. Feuerwerk über
den verschneiten Gipfeln („Glücklich“), Himmelslaternen steigen auf („Friedlich“), ein Weg aus
Lichtern führt zwei Menschen auf den Gipfel („Erfolgreich“), im Morgenrot öffnen sich Seerosen
auf dem See („Gesund“). Dann geht die Sonne auf und wird
zur Null in 2027: „Ein glückliches, friedliches, erfolgreiches und
gesundes neues Jahr!“, unterschrieben mit „Yvonne“. Alles spiegelt
sich im See.

| Teil | Tool | Datei |
|---|---|---|
| See, Jahreszahl, Feuerwerk, Laternen, Lichterweg, Sonne, Texte | HyperFrames | `hyperframes/neujahr/index.html` |
| Bergpanorama in drei Lichtstimmungen (eigenes Höhenmodell) | Python | `hyperframes/neujahr/berge.py` |
| Klang: Glocken, Feuerwerk, Klavier, Glöckchen (lizenzfrei, eigene Synthese) | Python | `remotion/scripts/neujahr-sound.py` |

Fertiges Video: `remotion/out/neujahr-2027.mp4`

```bash
npm run render:neujahr-bg && npm run render:neujahr
```

Die Texte stehen oben in `index.html` (`<div id="texte">`), die Zeitpunkte in `T` und bei
`rein(…)`, die Raketen in `RAKETEN` (gleiche Zeiten auch in `neujahr-sound.py`).
Schriften: Jost und Caveat (SIL Open Font License). Die Berge nur bei Änderungen neu rechnen:
`cd hyperframes/neujahr && python3 berge.py` (braucht `numpy` und `pillow`).

## Video: Walzer 2027 (Orange)

22 Sekunden, ein Ballsaal in Orange, von oben gesehen. Ein Paar dreht sich allein, die Kamera steigt, 64 Paare strömen aufs Parkett, tanzen Rosette und Herz und stellen
sich zur Zahl 2027 auf: „Ein gesundes und glückliches 2027“. Alle Wechsel liegen auf dem Takt.

| Teil | Tool | Datei |
|---|---|---|
| Parkett, Tanzpaare, Aufstellungen, Kamera, Texte | HyperFrames | `hyperframes/walzer/index.html` |
| Walzer: Donauwalzer von Johann Strauss (1867, gemeinfrei), gekürzt, eigene Synthese | Python | `remotion/scripts/walzer-musik.py` |

Fertiges Video: `remotion/out/walzer-2027.mp4`

```bash
npm run render:walzer-bg && npm run render:walzer
```

Texte oben in `index.html` (`<div id="texte">`), Kleiderfarben in `TOENE`, Aufstellungen in
`HERZ` und `zahl`, Tempo in `TAKT`/`T1` (gleich in `walzer-musik.py`). Schrift: Federo (SIL OFL).

## Video: La Traviata 2027 (Orange, 10 Sekunden)

Die Kurzfassung des Ballsaals: ein Paar, dann alle, Rosette, Herz, 2027 („Ein gesundes und
glückliches 2027“). Dazu der Anfang des Trinklieds „Libiamo ne' lieti calici“ aus Giuseppe
Verdis „La Traviata“ (1853, gemeinfrei) im Originaltempo, eigene Synthese. Notenvorlage:
Mutopia-2008/01/13-1215 (CC0).

| Teil | Tool | Datei |
|---|---|---|
| Parkett, Tanzpaare, Aufstellungen, Text | HyperFrames | `hyperframes/traviata/index.html` |
| Musik | Python | `remotion/scripts/traviata-musik.py` |

Fertiges Video: `remotion/out/traviata-2027.mp4`

```bash
npm run render:traviata-bg && npm run render:traviata
```

## Video: Après-Ski 2027 (Pink, 10 Sekunden)

Ein Schneemann bekommt im Takt Helm, Brille und Ski. Die Kamera fliegt in seine Skibrille, dort
explodiert das pinke Feuerwerk: „Ein gesundes neues Jahr 2027“. 144 BPM, alle Wechsel auf dem Schlag.

| Teil | Tool | Datei |
|---|---|---|
| Schneemann, Berge, Feuerwerk, Zahl, Text | HyperFrames | `hyperframes/apresski/index.html` |
| Après-Ski-Beat (eigene Komposition und Synthese, lizenzfrei) | Python | `remotion/scripts/apresski-beat.py` |

Fertiges Video: `remotion/out/apresski-2027.mp4`

```bash
npm run render:apresski-bg && npm run render:apresski
```

Ein geschütztes Lied (z. B. „Helm, Brille, Ski“) nicht einbauen, sondern beim Posten in der App
aus der Musikbibliothek wählen. Schrift: Titan One (SIL OFL).

## Video: Bergsee in Lila 2027 (10 Sekunden)

Kurzfassung des Bergsee-Videos in Lila. Am Schluss wird der Himmel goldgelb, See, Dorf und Berge bleiben lila: Feuerwerk („Glücklich“),
Himmelslaternen („Friedlich“), Lichterweg auf den Gipfel („Erfolgreich“), Seerosen („Gesund“), die
Sonne wird zur Null in 2027 („Ein glückliches, friedliches, erfolgreiches und gesundes neues Jahr!“,
unterschrieben mit „Yvonne“).
Ein Takt pro Bild (144 BPM).

| Teil | Tool | Datei |
|---|---|---|
| Szene und Texte (Zeitplan in `ABLAUF`) | HyperFrames | `hyperframes/lila/index.html` |
| Eurodance (eigene Komposition und Synthese, lizenzfrei) | Python | `remotion/scripts/lila-dance.py` |

Fertiges Video: `remotion/out/bergsee-lila-2027.mp4`

```bash
npm run render:lila-bg && npm run render:lila
```

## Video: Happy New Year am Matterhorn (Dunkelblau, Blau, Violett, 10 Sekunden)

Mondnacht am Matterhorn: Die Kamera fährt vom Gipfel zurück, beim Drop explodiert das Feuerwerk
und beleuchtet den Berg, HAPPY – NEW – YEAR knallen im Takt herein (168 BPM),
am Schluss folgen 2027 und „Roger“.

| Teil | Tool | Datei |
|---|---|---|
| Szene, Feuerwerk, Dorf, Text | HyperFrames | `hyperframes/matterhorn/index.html` |
| Matterhorn und drei Lichtbilder | Python | `hyperframes/matterhorn/berg.py` |
| Hip-Hop-Beat mit Trommeln im Doppeltempo, 84 BPM (eigene Komposition und Synthese, lizenzfrei) | Python | `remotion/scripts/matterhorn-hiphop.py` |

Fertiges Video: `remotion/out/matterhorn-2027.mp4`

```bash
npm run render:matterhorn-bg && npm run render:matterhorn
```

Umgebung aus offenen Höhendaten (AWS Terrain Tiles / Mapzen, u. a. EU-DEM Copernicus und SRTM),
der Gipfel ist nach seinen vier Graten nachgeformt. Schrift: Righteous (SIL OFL).

## Video: Himmel voller Sterne 2027 (Schwarz und Gold, 10 Sekunden)

Milchstrasse über Eiger, Mönch und Jungfrau: Die Sterne fliegen zusammen und bilden 2027, dann
vergoldet das Feuerwerk die Berge. HAPPY NEW YEAR 2027, unterschrieben mit „Hemä“ (120 BPM).

| Teil | Tool | Datei |
|---|---|---|
| Szene, Sterne, Feuerwerk, Text | HyperFrames | `hyperframes/sterne/index.html` |
| Berge und drei Lichtbilder | Python | `hyperframes/sterne/berge.py` |
| Hymne mit Gesangsstimme und Chor (eigene Komposition und Synthese, lizenzfrei) | Python | `remotion/scripts/sterne-hymne.py` |

Fertiges Video: `remotion/out/sterne-2027.mp4`

```bash
npm run render:sterne-bg && npm run render:sterne
```

Berge aus offenen Höhendaten (AWS Terrain Tiles / Mapzen, u. a. EU-DEM Copernicus und SRTM),
überhöht und mit Felsstruktur ergänzt. Schrift: Cinzel (SIL OFL).

## Video: Familienparty 2027 (Pink und Weiss, 10 Sekunden)

Pinkes Feuerwerk mit Herzen über den Bergen, davor tanzt eine Strichmännchen-Familie (Ehepaar und
zwei Kinder) mit Partyhüten und Ski: „Ein gesundes neues Jahr“, dann springt 2 – 0 – 2 – 7 Ziffer für
Ziffer herein und bei jeder Ziffer hüpft eine Figur mit (144 BPM).

| Teil | Tool | Datei |
|---|---|---|
| Familie, Feuerwerk, Konfetti, Text | HyperFrames | `hyperframes/familie/index.html` |
| Après-Ski-Hüttenmusik (eigene Komposition und Synthese, lizenzfrei) | Python | `remotion/scripts/familie-party.py` |

Fertiges Video: `remotion/out/familie-2027.mp4`

```bash
npm run render:familie-bg && npm run render:familie
```

Schrift: Titan One (SIL OFL).

## Video: Silvester-Glamour 2027 (Gold, 10 Sekunden)

Goldenes Feuerwerk mit Sternen, Sternschnuppen und Glitzerregen, gespiegelt in einem glänzenden
Boden: „Ein gesundes neues Jahr“ schreibt sich mit Funkeln, dann erscheint 2027 in Goldglitzer
(120 BPM).

| Teil | Tool | Datei |
|---|---|---|
| Himmel, Sternschnuppen, Feuerwerk, Text | HyperFrames | `hyperframes/glamour/index.html` |
| Disco-Gala-Musik (eigene Komposition und Synthese, lizenzfrei) | Python | `remotion/scripts/glamour-gala.py` |

Fertiges Video: `remotion/out/glamour-2027.mp4`

```bash
npm run render:glamour-bg && npm run render:glamour
```

Zweite Fassung mit erdigem Südstaaten-Rock statt Disco (eigenes Riff, lizenzfrei,
`remotion/scripts/glamour-rock.py`): `npm run render:glamour-rock` →
`remotion/out/glamour-rock-2027.mp4`

Schriften: Great Vibes und Limelight (SIL OFL).

## Video: Après-Ski 2027 mit vier Schneemännern (Pink, 10 Sekunden)

Wie „Après-Ski 2027“, aber am Schluss fliegen vier Schneemänner auf Ski herein (zwei Erwachsene
und zwei Kinder), landen auf den Schlag und tanzen. Quelle: `hyperframes/apresski-vier/index.html`,
Musik: `remotion/scripts/apresski-beat.py … vier`.

Fertiges Video: `remotion/out/apresski-vier-2027.mp4`

```bash
npm run render:apresski-vier-bg && npm run render:apresski-vier
```
