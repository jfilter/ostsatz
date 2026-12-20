# Ostsatz design notes

[Try the typefaces](https://jfilter.github.io/ostsatz/) · [Files and build instructions](README.md)

**Wegweiser** means signpost. This sans serif has a single-storey *g*,
a curved foot on the lowercase *l* and a compact lowercase alphabet.
Gert Wunderlich’s Maxima was a reference. Historical specimens are available
in Typoart’s [1971 catalogue](https://d-nb.info/1382696493) and
[1985 phototypesetting catalogue](https://d-nb.info/1382696477).

**Bildfunk** takes its cue from [Axel Bertram’s work on Videtur for East
German television](https://ilovetypography.com/2013/04/06/socialist-tv-typeface-videtur-finally-freed/).
The letters have short serifs and a two-storey *g*. They are drawn on a
20-cell grid per em and exported as scalable outlines. Try 20, 40 or 60 px
at normal zoom to see the grid clearly.

**Typenrad** takes its angular curves from the Quadro 10/12 type wheel
shown in the [Erika 3004 accessory sheet](https://erika-electronic.de/downloads/historische_dokumente.pdf#page=2).
Look for the flat sides of the *o*, the bent arm of the *r* and the hook
at the foot of the *t*. The design builds on Ostsatz Terminal, retaining
its slashed zero and fixed width of 0.6 em.

**Raster 80** uses a 4 × 10 grid inspired by the 80-column mode
[documented in the KC 85 D004 manual](https://8bit-museum.de/scans/robotron/kc85-d004manual.pdf#page=18).
Letters occupy up to three columns and eight rows. The fourth column
separates adjacent letters. Each cell is 0.4 em wide. At 20 px, 80 characters
span 640 px in Raster 80 and 960 px in Typenrad. Try multiples of 10 px
to keep the pixel grid crisp.

## Five designs inspired by the 1980s

The five alphabets are original interpretations. The historical specimens
linked below show the ideas that informed them. All outlines, spacing and
character sets in the downloads belong to the Ostsatz designs.

**Kraftwerk** pairs black, rounded letters with narrow openings. Look at
the slits in the lowercase *o* and the capital *D*. The Klingspor Museum
lists [Werner Schulze’s 1985 study](https://www.klingspor-museum.de/KlingsporKuenstler/Schriftdesigner/Schulze/WSchulze.pdf#page=1)
as unpublished.

**Stahlbau** cuts the shoulders off its capitals. The left arm of the *A*
turns into a vertical stroke at the crossbar. The starting point was
[Fritz Richter’s untitled 1985 study](https://www.klingspor-museum.de/KlingsporKuenstler/Schriftdesigner/Richter/FRichter.pdf#page=1),
also listed as unpublished.

**Mehrspur** draws each capital with three parallel lines. The *A* has a
round arch and the tail of the *Q* crosses the outer tracks. Erhard Kaiser’s
[Quadro for Typoart](https://www.klingspor-museum.de/KlingsporKuenstler/Schriftdesigner/Kaiser/EKaiser.pdf#page=4)
used four lines in 1985. The Erika type wheel mentioned above shares the name.

**Register** is for narrow columns and timetables. Its tall lowercase,
sloping crossbar on *e* and equal-width digits keep entries compact.
Karl-Heinz Lange designed [Minima](https://www.typografie.info/3/Schriften/fonts.html/minima-r83/)
for directories and instruction manuals in 1984. The museum shows a
[sample of Minima](https://www.klingspor-museum.de/KlingsporKuenstler/Schriftdesigner/Lange/KHLange.pdf#page=1).

**Lesesaal** is a humanist sans serif for reading. Its strokes widen gently
at the ends and the lower loop of *g* closes below the baseline.
Karl-Heinz Lange’s [Publica](https://www.typografie.info/3/Schriften/fonts.html/publica-r82/)
from 1983 suggested the contrast between thick and thin strokes. See the
[Publica specimen](https://www.klingspor-museum.de/KlingsporKuenstler/Schriftdesigner/Lange/KHLange.pdf#page=2).

## Control rooms, machines and public buildings

The six families below are original designs. Their references document
equipment, signage and lettering conventions. The historical images and
character generators are separate from the font sources.

**Messwarte** takes its cue from the [audatec operator stations](https://www.robotrontechnik.de/html/computer/audatec.htm#bp)
made in Teltow and their [symbol editor](https://www.robotrontechnik.de/html/computer/audatec.htm#strap).
Use the light, heavy or double lines to draw a process diagram. Set
`line-height: 1.2` and preserve spaces to join adjacent rows.

**Vorschub** has a slashed zero and narrow cells for signed coordinates.
Try O0, I1 and S5 in the specimen on page 11. The reference was the
[Numerik CNC 600-3 programming display](https://www.robotrontechnik.de/html/computer/cnc.htm#cnc600_software).
The font also includes µ, Ω and the diameter sign ⌀.

**Leuchtpunkt** uses a 5 × 7 grid of round dots. A row of 24 positions
spans 14.4 em. The references were the [K9425 keypad for the Robotron P6000](https://www.robotrontechnik.de/html/computer/p6000.htm)
and the [VQC 10 display module](https://www.tiffe.de/Robotron/sonstiges/Datenblaetter2019/Optoelectronic_1981.pdf#page=13).
Letters appear as capitals. Try 30, 40 or 60 px for clearly separated dots.

**Gravur** comes in three widths. For the core letters and figures,
the paths change width before the strokes are drawn. This keeps stroke
thickness and round ends consistent. Some additional symbols use scaled
Wegweiser outlines.
[Page 9 of TGL 0-1451](https://bauarchivddr.bbr-server.de/bauarchivddr/archiv/tglarchiv/tgl0-1bis0-x/tgl0-1001bis0-1500/tgl-0-1451-sep-1962.pdf#page=9)
shows three widths for machine engraving. Gravur explores this idea
without claiming conformity to the standard.

**Stellwerk** uses a square cell inspired by the 40 × 40 mm tiles shown in
[the WSSB track diagram desk brochure](https://rail-sim.de/forum/wcf/attachment/126357-wssb-rft-gleisbildtische-pdf/#page=4).
Use `line-height: 1`, no tracking and preserved spaces. In addition to
box drawing, diagonals and circled digits, the font assigns four switches
to the Unicode Private Use Area. Each has a horizontal track with a branch
to the upper right (U+E000), upper left (U+E001), lower right (U+E002)
or lower left (U+E003). These codes are specific to Stellwerk.

**Foyer** pairs large numerals with broad arrows. The illuminated
[wayfinding system in Berlin’s Palast der Republik](https://pdr.humboldtforum.org/ein-ausgekluegeltes-design-fuer-die-orientierung/)
suggested the design. The Humboldt Forum credits Klaus Wittkugel with
the pictograms and Peter Rockel with the support system. The source
does not identify a typeface for the direction signs.

The four new fixed-width designs include the full Typenrad character set.

| Family | Characters | Advance | Line height |
| --- | ---: | ---: | ---: |
| Messwarte | 227 | 0.64 em | 1.2 |
| Vorschub | 165 | 0.52 em | 1.1 |
| Leuchtpunkt | 185 | 0.60 em | 1 |
| Stellwerk | 196 | 1 em | 1 |

## Trams and trains

**Zielfilm** sets large route numbers beside compact place names. The
[1985 photograph of tram 1144 at Leipzig’s Roßplatz](https://www.bahnbilder.de/bild/deutschland~strassenbahn~leipzig/1321567/leipzig-1144--475-rossplatz-24061985.html)
shows separate windows for the line and destination. The
[Leipzig tram museum](https://www.strassenbahnmuseum.de/verkaufswagen.html) lists original
route signs and destination blinds from service in Leipzig. Try switching destinations in the
[interactive specimen](https://jfilter.github.io/ostsatz/?schrift=zielfilm#zielfilm-reading).

**Zuglauf** draws on the black place names on the
[1976 route board of the Rennsteig express](https://www.gerdboehmer-berlinereisenbahnarchiv.de/Statistiken/IMG-DR-Ex-157.html).
Look at the short crossbar of *e* and the turn at the bottom of *g*.
The red cursive train name on the original board is a separate piece of lettering.

**Dessau** takes the short centre arm of *E*, the footless *1* and the
straight sides of *0* from the plates of the first E 11 electric locomotives.
[Uwe Beyreuther’s illustrated study, PDF pages 6–7](https://www.lokschilder.info/Literatur/Ausarbeitung_Schilder_E11%2BE42_Uwe-Beyreuther.pdf#page=6)
documents the broad aluminium figures known as *Dessauer Ziffern*.
The design extends those details into a full upper- and lowercase alphabet.

All three are original interpretations. The photographs show specific
vehicles and signs. They do not establish a single typeface for the network.

## Fashion and packaging

**Masche** pairs broad vertical strokes with fine arches and round terminals.
Look at the lowercase *m* and *c* at headline size. The starting point was the
pink masthead on the autumn 1985 issue of
[*modische maschen*](https://ddr-geschichte.de/GESELLSCHAFT/Mode/Modehefte/modehefte.html).

**Schlaghose** carries its weight low. The small counter in the *o* sits
well above the centre. The [Goldfuchs jeans patch](https://commons.wikimedia.org/wiki/File:Goldfuchs-Jeans_Label.png)
and [woven label](https://commons.wikimedia.org/wiki/File:Goldfuchs-Jeans_Etikett.jpeg)
show the lettering at two sizes. The [Tuchfabrik Crimmitschau](https://www.tuchfabrik-crimmitschau.de/details-objekt-des-monats-archiv/jeans-stoff)
identifies VEB Eldamo in Zwickau as the producer of the brand.

**Blitzlicht** cuts two horizontal stripes through heavy letters leaning
16 degrees to the right. The reference was the packaging of
[Florena Action, introduced in 1985](https://www.ddr-museum.de/de/blog/2017/florena-nivea).
Try the three background colours in the
[interactive specimen](https://jfilter.github.io/ostsatz/?schrift=blitzlicht#blitzlicht-reading).

The three display alphabets are new drawings. The historical examples
show individual titles and marks, leaving most of the alphabet open to design.

## Record sleeves, nightlife, cosmetics, sports, travel and food

These are new alphabets inspired by lettering on individual objects.
The links show the references in the DDR Museum collection. Design credits
on sleeves and packaging refer to the object as a whole. A complete family,
including letters absent from the source, was drawn for each study.

| Family | Reference | Detail |
| --- | --- | --- |
| [Welle](https://jfilter.github.io/ostsatz/?schrift=welle#preview) | [Rhythmus 72, AMIGA, 1972](https://www.ddr-museum.de/de/objects/1019208) | Flaring ends and arched shoulders follow the rise and fall of the title. Klaus Vonderwerth designed the sleeve. |
| [Antrieb](https://jfilter.github.io/ostsatz/?schrift=antrieb#preview) | [Automobil on the back of Disco Tip, 1977](https://www.ddr-museum.de/de/objects/1019218) | The circular bowls share their curve with the open lowercase a. |
| [Solist](https://jfilter.github.io/ostsatz/?schrift=solist#preview) | [Nat King Cole, AMIGA Jazz, 1978](https://www.ddr-museum.de/de/objects/1022669) | A heavy slab and a curled foot on a single J suggested the alphabet. The sleeve credits Christoph Ehbets. |
| [Tanzabend](https://jfilter.github.io/ostsatz/?schrift=tanzabend#preview) | [Jugendtanz, Berlin](https://www.ddr-museum.de/de/objects/1021007) | The rounded outlines of two stacked words suggested capitals and small caps. |
| [Klause](https://jfilter.github.io/ostsatz/?schrift=klause#preview) | [Astoria Klause menu, Leipzig, 1974](https://www.ddr-museum.de/de/objects/1018616) | Angled joins, diamonds and pointed strokes give this blackletter its rhythm. |
| [Zwinger](https://jfilter.github.io/ostsatz/?schrift=zwinger#preview) | [Tanz-Café menu, Dresden](https://www.ddr-museum.de/de/objects/1020617) | Low, wide letters carry a fine line across the word. |
| [Glanz](https://jfilter.github.io/ostsatz/?schrift=glanz#preview) | [Kosmetik, Verlag für die Frau](https://www.ddr-museum.de/de/objects/1019589) | A fine highlight follows the contours on the cover. The museum estimates 1982–88. |
| [Duett](https://jfilter.github.io/ostsatz/?schrift=duett#preview) | [Florena Quartett apart](https://www.ddr-museum.de/de/objects/1021637) | The thin bar between two lines of lettering suggested the crossbars on the t. |
| [Fanfare](https://jfilter.github.io/ostsatz/?schrift=fanfare#preview) | [Florena Fan shampoo carton](https://www.ddr-museum.de/de/objects/1003262) | Three heavy letters suggested a family with soft, broad serifs. |
| [Luftsprung](https://jfilter.github.io/ostsatz/?schrift=luftsprung#preview) | [Friedensfahrt-Anekdoten, Berlin, 1962](https://www.ddr-museum.de/de/objects/1018742) | The second line of the cycling booklet suggested swift, tapering brush strokes. |
| [Elfmeter](https://jfilter.github.io/ostsatz/?schrift=elfmeter#preview) | [Die neue Fußballwoche, 23 May 1989](https://www.ddr-museum.de/de/objects/1022909) | A dark border contains a regular pattern of dots, like the newspaper masthead. |
| [Rennbahn](https://jfilter.github.io/ostsatz/?schrift=rennbahn#preview) | [Schleizer Dreieck trophy mug](https://www.ddr-museum.de/de/objects/1024809) | A pale stripe running through the 50 on the mug became the basis of an alphabet. |
| [Saison](https://jfilter.github.io/ostsatz/?schrift=saison#preview) | [Reisen ’80/’81](https://www.ddr-museum.de/de/objects/1021548) | Narrow serif letters and equally tall, compressed numerals recall the travel brochure. |
| [Seebad](https://jfilter.github.io/ostsatz/?schrift=seebad#preview) | [Rügen hiking map](https://www.ddr-museum.de/de/objects/1022771) | The two strokes of the umlaut reach into the U on the cover. The catalogue description refers to a different region and scale. |
| [Flugplan](https://jfilter.github.io/ostsatz/?schrift=flugplan#preview) | [Interflug, summer 1988](https://www.ddr-museum.de/de/objects/1018144) | Wide slanted letters with level ends take their cue from the flight timetable. |
| [Reigen](https://jfilter.github.io/ostsatz/?schrift=reigen#preview) | [Rotstern Schlager, 1976](https://www.ddr-museum.de/de/objects/1021369) | A curving white word on a green wrapper suggested the bold slant. |
| [Konfekt](https://jfilter.github.io/ostsatz/?schrift=konfekt#preview) | [Rotstern Cocos](https://www.ddr-museum.de/de/objects/1021379) | Round stroke ends and concentric outlines. The wrapper credits Forchner for the packaging. |
| [Kiste](https://jfilter.github.io/ostsatz/?schrift=kiste#preview) | [Club-Cola label from Zernsdorf](https://www.ddr-museum.de/de/objects/1003664) | The faceted sides of two large Cs suggested letters with depth. |

The [DDR Museum catalogue](https://www.ddr-museum.de/application/files/2616/0086/6759/Leseprobe_DDR_in_Objekten_Freizeit_Kultur_Reisen_DDR_Museum_Berlin_2020.pdf#page=20)
dates the Jugendtanz menu to 1974. The year of the Schleiz mug remains
uncertain. The museum gives 1973, while the
[motor racing archive](https://www.motorrennsportarchiv.de/archiv/rennstrecken/schleizer-dreieck/)
lists the 50th race in 1983. The [Leipzig City History Museum](https://www.stadtmuseum.leipzig.de/document/objekt/Z0043533)
also records the packaging credit for Cocos.

## Writing, transport, street life and print

These eleven families are original drawings. Each source documents a
particular object, sign or alphabet. Where the source shows just a few
characters, the remaining shapes are new interpretations.

| Family | Reference | Design |
| --- | --- | --- |
| [Fibel](https://jfilter.github.io/ostsatz/?schrift=fibel#preview) | [School script, Elisabeth Kaestner and Renate Tost](https://slub.qucosa.de/en/api/qucosa%3A1447/attachment/ATT-0/#page=1) | Matching entry and exit strokes rise together after selected round letters. Contextual alternates keep the advance widths constant. |
| [Buchkunst](https://jfilter.github.io/ostsatz/?schrift=buchkunst#preview) | [Leipziger Antiqua and Leipziger Kursiv, Albert Kapr](https://klingspor-museum.de/KlingsporKuenstler/Schriftdesigner/Kapr/AlbertKapr.pdf#page=1) | Two separate text cuts share proportions. The italic has a single-storey a and g and a descending f. |
| [Export](https://jfilter.github.io/ostsatz/?schrift=export#preview) | [Robotron shipping crate, c. 1980s](https://onlinesammlung.museumsstiftung.de/detail/collection/a3c41c1f-5a80-46d2-bd1f-695cdbbfa9f2) | Breaks in the outlines hold each enclosed area in place when the letters are cut out. |
| [Gegenstrom](https://jfilter.github.io/ostsatz/?schrift=gegenstrom#preview) | [Two punk posters, 1987 and 1989](https://www.havemann-gesellschaft.de/aktuelles/aus-dem-archiv/too-much-future-punk-aus-der-ddr-im-archiv-der-robert-havemann-gesellschaft/) | The uneven breaks, narrow forms and tilted numerals echo the lettering on the spring festival poster. |
| [Messzahl](https://jfilter.github.io/ostsatz/?schrift=messzahl#preview) | [AE80 readout](https://www.robotrontechnik.de/html/computer/inquamess.htm#ae80) | The ten digits use seven segments. Extra strokes extend the system to upper- and lowercase letters. |
| [Trickfilm](https://jfilter.github.io/ostsatz/?schrift=trickfilm#preview) | [Stelzenbeins Suche nach dem Onkel, 1985](https://www.ddr-museum.de/de/objects/1024901) | The letters bounce along a straight baseline. Thomas Schallnau illustrated the book. The catalogue does not credit the cover lettering separately. |
| [Leuchtreklame](https://jfilter.github.io/ostsatz/?schrift=leuchtreklame#preview) | [POST sign, Berlin Nordbahnhof](https://onlinesammlung.museumsstiftung.de/detail/collection/2086d03b-aebe-4cdc-ad71-b795280fc388) | The bends and open ends of the tubes suggested an alphabet for illuminated signs. |
| [Wertzeichen](https://jfilter.github.io/ostsatz/?schrift=wertzeichen#preview) | [Fifty-mark note](https://www.ddr-museum.de/de/objects/1007535) | Lines inside the figures recall the engraved detail of the denomination. Lowercase letters are drawn as small capitals. |
| [Lichtspiel](https://jfilter.github.io/ostsatz/?schrift=lichtspiel#preview) | [Berlin – Ecke Schönhauser …, opening sequence, p. 5](https://www.goethe.de/resources/files/pdf130/vergleich-zwischen-berlin-ecke-schonhauser-und-die-halbstarken.pdf#page=5) | The tall title Berlin suggested a narrow alphabet. A fine slit of light separates each stroke from its shadow. |
| [Kaufhalle](https://jfilter.github.io/ostsatz/?schrift=kaufhalle#preview) | [Pastry price board](https://www.ddr-museum.de/de/objects/1014667) | The price columns inspired slanted, handwritten-looking figures with equal advances. The museum describes the board as printed. |
| [Lausitz](https://jfilter.github.io/ostsatz/?schrift=lausitz#preview) | [Bilingual town sign, East German road code, 1977](https://commons.wikimedia.org/wiki/File%3ABild_314_V_1_-_Ortstafel_%28Vorderseite%29%2C_zweisprachig%2C_StVO_DDR_1977.svg) | The reconstruction by Mediatus shows the two place names. An original Cyrillic alphabet shares the Latin proportions. |

The example of the road sign is a later rendering of sign 314 V 1.
The [Russian textbook for grade 8](https://www.ddr-museum.de/de/objects/1024393)
from 1986 was a second reference for Lausitz. The Cyrillic letters are
an extension of the design. The original town sign is in German and Sorbian.

Fibel uses the OpenType feature `calt` for contextual joins. Without
contextual alternates the lowercase uses a shared lower joining line.
Buchkunst pairs upright and italic as one family. Wertzeichen uses small
capitals for lowercase input. Messzahl uses tabular figures and proportional
letters. Its alphabet expands on the numeric display.
