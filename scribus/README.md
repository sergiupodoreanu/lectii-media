# Scripturi Python pentru Scribus – demonstrații pentru elevi

Testate pe Scribus 1.5.8 / 1.6.x (Python 3 integrat).

## Cum se rulează
1. Deschide Scribus.
2. Meniul **Script → Execute Script...**
3. Alege fișierul `.py`. Scriptul cere 1–2 valori într-o fereastră, apoi desenează.
4. Ca să vadă elevii codul în timp ce rulează: **Script → Show Console**.

| Script | Ce face | Ce învață elevii |
|---|---|---|
| 01_mandala.py | mandala din petale colorate, pe inele | trigonometrie → poligoane, cerc cromatic HSV, transparență |
| 02_poster_tipografic.py | afiș cu cuvinte scalate să umple lățimea | corp de literă calculat din lățime, pt ↔ mm |
| 03_calendar.py | calendar de perete, 12 pagini A4 landscape | modulul `calendar`, grilă, pagini multiple |
| 04_carti_vizita_csv.py | 10 cărți de vizită/pagină din CSV | mail-merge, date → machetă, colțuri rotunjite |
| 05_spirograf.py | curbe hipotrohoide suprapuse | polilinii din formule, parametri → formă |

## Idei de exerciții
- Schimbă paleta `PALETA` (02) sau seturile `(R, r, d)` din 05.
- Adaugă o coloană `firma` în CSV și afișeaz-o pe cartea de vizită (04).
- Marchează sărbătorile legale în calendar (03) cu altă culoare.
- Exportă rezultatul: **File → Export → Save as PDF**.

## Efecte speciale (partea a II-a)

| Script | Ce face | Ce învață elevii |
|---|---|---|
| 06_album_foto.py | album foto din folder, copertă + grilă de poze cu ramă și umbră | cadre imagine, scalare proporțională, `os.listdir` |
| 07_text_3d.py | titlu extrudat 3D (25 straturi) + reflexie estompată | straturi suprapuse, luminozitate HSV, transparență |
| 08_arbore_fractal.py | copac fractal cu cer în gradient și frunze colorate | recursivitate, hazard controlat, grosime de linie |
| 09_galaxie.py | galaxie spiralată din ~1500 stele, nucleu strălucitor | spirala logaritmică, distribuție gaussiană |
| 10_val_puncte.py | grilă de puncte cu diametru/culoare după o funcție (relief 3D) | principiul rasterului tipografic, funcții 2D |
| 11_text_spirala.py | literele unei fraze pe spirală, rotite după tangentă | spirala arhimedică, rotire obiecte, cerc cromatic |

Atenție: 09 și 10 creează 1500–3000 obiecte – durează 10–30 s; nu închide Scribus în timpul barei de progres.

## Desene tehnice complexe / 3D (partea a III-a)

| Script | Ce face | Ce învață elevii |
|---|---|---|
| 12_noaptea_umbrelor.py | compoziție Halloween A3: lună, copaci fractali, cimitir, fantome, om tras în vârtej | compunerea unei scene din funcții, straturi, transparență |
| 13_surub_fara_sfarsit.py | angrenaj melc – roată melcată randat 3D umbrit (filet ca suprafață reală) | suprafețe parametrice, normale, algoritmul pictorului |
| 14_tren_roti_dintate.py | tren de roți dințate care angrenează corect (modul, distanța dintre axe, raport) | geometria roților dințate, fazarea dinților |
| 15_atelier_3d.py | arc elicoidal, tor, arbore strunjit, sferă, șurub M12 – randate 3D | corpuri de revoluție, prisme, elice |

Scripturile 13 și 15 conțin același „motor 3D” (≈60 de linii): rotire → proiecție ortogonală → sortare după adâncime → umbrire după normală. Elevii pot adăuga propriile obiecte scriind doar funcția (i, j) → (x, y, z).

## Machete de publicații (partea a IV-a)

| Script | Ce face | Ce învață elevii |
|---|---|---|
| 16_revista.py | revistă A4, 4 pagini: copertă cu cover lines și cod de bare, sumar, articol pe 3 coloane cu literă inițială și citat scos, galerie pe grilă modulară | grila de coloane, ierarhia titlurilor, folio, text în jurul obiectelor |
| 17_ziar.py | prima pagină de ziar A3 pe 5 coloane: frontispiciu, articol principal cu foto, secundare cu text înlănțuit, casetă „pe scurt”, vreme | cadre de text înlănțuite, ghidaje de coloană, ierarhie tipografică |
| 18_pliant_trei.py | pliant în trei (trifold) A4 landscape, față + verso, cu ordinea corectă a panourilor, pictograme, QR simulat | impoziția pliantului, panouri de 99 mm, linii de pliere |

Cadrele gri „FOTO” sunt cadre de imagine goale: clic dreapta → **Get Image** (Ctrl+I) și pui poza reală. Textul din coloane este text de umplutură – se înlocuiește cu articolul.

## Culoare, tipar și ambalaj (19–26)

| Script | Ce face | Ce învață elevii |
|---|---|---|
| 19_diplome_in_serie.py | Câte o diplomă A4 pentru fiecare elev din listă (CSV `nume;clasa;premiu` sau lista de exemplu) | Documente în serie, ierarhia textului, ornamente din forme simple |
| 20_cerc_cromatic_armonii.py | Cercul cromatic cu 24 de nuanțe și 5 armonii pentru nuanța aleasă, cu valori hex și CMYK | Modelul HSV, relațiile dintre culori, RGB - CMYK |
| 21_specimen_fonturi.py | Catalog cu fonturile instalate, toate cu același text cu diacritice | Familii de fonturi, diacritice corecte, paginare automată |
| 22_afis_generativ.py | Afiș A3 din plăci Truchet; alt număr de pornire = alt afiș | Grilă, modul repetat, paletă restrânsă |
| 23_plansa_test_tipar.py | Planșă de control: semne de tăiere și registru, bara CMYK, scări de ton, linii fine, text mic, steaua Siemens | Culorile de tipar, procentul de raster, controlul colii de probă |
| 24_desfasurata_cutie.py | Desfășurata unei cutii pliante la dimensiunile L, l, H cerute; tăiere și biguire pe straturi separate | Ambalaj, tăiere / biguire, lucrul pe straturi |
| 25_cod_bare_ean13.py | Cod de bare EAN-13 corect, cu cifra de control calculată și explicată; etichetă de produs | Structura codului, cifra de control, desen vectorial |
| 26_labirint.py | Labirint nou la fiecare rulare; rezolvarea pe un strat ascuns | Straturi vizibile / ascunse, pagină de activități |

Idei de exerciții:
- 19: faceți în Excel lista clasei, salvați-o CSV (UTF-8) și scoateți diplomele; schimbați culorile chenarului.
- 20: alegeți o armonie și faceți cu ea o carte de vizită.
- 21: găsiți trei fonturi fără diacritice românești și trei care le au.
- 22: adăugați o paletă nouă în lista `PALETE`; schimbați grosimea benzilor (0.42 și 0.10).
- 23: exportați PDF, tipăriți la imprimanta din laborator și notați cea mai subțire linie vizibilă.
- 24: faceți cutia pentru un produs real (măsurați-l), puneți grafica pe stratul „Grafica”.
- 25: calculați de mână cifra de control pentru un cod de pe un produs și verificați cu scriptul.
- 26: afișați stratul „Rezolvare”; modificați scriptul ca intrarea să fie la mijlocul laturii de sus.

## Șabloane de iarnă: tăiat și îndoit (27–38)

Rulare: în Scribus, **Script > Execute Script...** și alegi fișierul. Se exportă PDF și se tipărește la **100 %** (fără „Fit to page”).
Verificate în Scribus 1.6.1.

Fiecare script face, pe lângă șablon, o **pagină „pas cu pas”** cu desene: câte o casetă numerotată pentru fiecare mișcare (tăiere, îndoire, lipire). Se tipărește o dată și se pune pe masă, lângă șablon.

Pe toate șabloanele: linie **roșie punctată, groasă** = se taie; **linie plină albastră** = îndoire „vale”; **linie plină mov** = îndoire „munte”. Liniile sunt groase și au contur alb, ca să se vadă și peste culori.

| Script | Ce iese | Hârtie | Ce învață elevii |
|---|---|---|---|
| 27_fulg_de_nea.py | Fulg cu 6 brațe prin îndoire și decupare; alt număr de pornire = alt fulg; previzualizarea fulgului desfăcut | 80 g/m² | Simetrie prin oglindire și rotire, coordonate polare |
| 28_felicitare_brad_pop_up.py | Felicitare A4 cu brad în trepte care iese în relief la deschidere | 160-200 g/m² | Vale / munte, mecanismul treptei în relief |
| 29_stea_3d.py | Stea în relief din două jumătăți lipite, 4-12 colțuri | 160 g/m² | Poligon stelat, clape de lipire |
| 30_brad_din_conuri.py | Brad de aprox. 17 cm din trei conuri suprapuse, cu globuri și ghirlande | 120-160 g/m² | Desfășurata conului, unghiul sectorului și raza bazei |
| 31_cutiuta_origami.py | Cutiuță origami tradițională (masu) cu capac, numai din îndoiri | 80-120 g/m², colorată | Tiparul de îndoituri, dimensiunile cutiei din latura foii |
| 32_figurine_con.py | Moș Crăciun, om de zăpadă și pinguin pe con, de aprox. 11 cm | 120-160 g/m² | Coordonate polare, personaj din forme simple |
| 33_avion.py | Avion de hârtie „săgeată”, cu liniile de îndoire numerotate; pagina 2 = decor pentru spatele foii | 80 g/m² | Bisectoarea prin îndoire, simetrie, tipărire față-verso |
| 34_sania_lui_mos_craciun.py | Sania lui Moș Crăciun, aprox. 15 cm: două laturi cu tălpi și o bandă îndoită în U | 160-200 g/m² | Piese în oglindă, clape de lipire |
| 35_casuta_de_iarna.py | Căsuță cu acoperiș cu zăpadă, la dimensiunile cerute; fără podea, pentru lumânare cu LED | 160 g/m² | Desfășurata prismei, lungimea pantei acoperișului |
| 36_ren.py | Ren care stă în picioare, aprox. 13 cm: corp îndoit pe spinare și cap cu coarne lipit între cele două laturi | 160-200 g/m² | Piesă simetrică față de îndoitură, desen pe ambele fețe |
| 37_ghirlanda.py | Două benzi pe o foaie: patru brazi și patru oameni de zăpadă care se țin unul de altul (îndoire în armonică + o singură decupare) | 80 g/m² | Simetrie, modul repetat, locul de legătură |
| 38_glob_din_fasii.py | Glob de agățat, diametru aprox. 9,5 cm: 12 fâșii, două discuri cu raze numerotate, două capace, agățătoare | 120-160 g/m² | Împărțirea cercului, lungimea fâșiei și diametrul |

Idei de exerciții:
- 27: fiecare elev rulează cu numărul lui din catalog și își taie fulgul; comparați cu previzualizarea.
- 28: schimbați numărul de fâșii și mesajul; adăugați o stea pe peretele din spate.
- 29: faceți steaua cu 6 și cu 8 colțuri; schimbați culorile `Aur1`, `Aur2`.
- 30: schimbați deschiderile din lista `CONURI` și calculați de mână raza bazei (R × unghi / 360).
- 31: ce latură trebuie să aibă foaia pentru o cutie de 50 mm? (latura cutiei = latura foii / 2,83)
- 32: adăugați o figurină nouă (ren, spiriduș) după modelul funcției `pinguin()`.
- 33: tipăriți pagina 1, apoi pagina 2 pe spatele aceleiași foi; comparați cât zboară avionul din hârtie de 80 g/m² și din carton.
- 34: schimbați `LATIME` ca sania să fie mai lată; ce altceva trebuie modificat? (nimic: laturile rămân la fel)
- 35: faceți trei căsuțe de mărimi diferite și un sat de iarnă; calculați de mână panta acoperișului.
- 36: desenați alt animal pe același principiu (schimbați listele `CORP` și `CAP`).
- 37: lipiți trei benzi cap la cap; desenați o jumătate de figură nouă (stea, clopoțel) care atinge marginea.
- 38: schimbați `N` (numărul de fâșii) și `LUNG`; ce diametru are globul din fâșii de 200 mm?

## Coduri QR și felicitare animată (39–41)

Rulare: în Scribus, **Script > Execute Script...**. Verificate în Scribus 1.6.1; fiecare cod QR tipărit a fost citit înapoi cu un cititor de coduri.

| Script | Ce face | Ce învață elevii |
|---|---|---|
| 39_felicitare_qr.py | O felicitare A5 cu desen și cod QR; codul deschide pe telefon felicitarea animată cu numele și mesajul cerute | Legătura dintre tipar și web; ce conține un cod QR |
| 40_felicitari_qr_clasa.py | Câte o felicitare cu cod QR pentru fiecare rând din CSV (`pentru_cine;de_la_cine;mesaj;tema`), 4 pe pagină, cu linii de tăiere | Documente în serie cu date variabile |
| 41_cod_qr.py | Afiș A4 cu un cod QR mare pentru orice text sau adresă | Părțile unui cod QR; vectorial față de imagine |

**felicitare.html** este pagina animată. Trebuie să fie publicată la adresa din variabila `ADRESA` din scripturi
(`https://sergiupodoreanu.github.io/lectii-media/felicitare.html`), altfel codurile nu au ce deschide.

Adresa din cod arată așa: `.../felicitare.html#c=Maria&d=Andrei&m=Mesajul&t=1`
- `c` = pentru cine, `d` = de la cine, `m` = mesajul, `t` = tema (1 brad, 2 om de zăpadă, 3 artificii);
- tot ce este după `#` rămâne în telefon, nu se trimite la server;
- la atingerea ecranului apar artificii și se aude „Jingle Bells”.

Codul QR este calculat de script (mod octeți, nivel de corecție M, versiunile 1-15, cel mult 412 octeți), fără biblioteci și fără internet.

Idei de exerciții:
- 39: faceți o felicitare pentru un coleg, tipăriți-o și scanați-o; schimbați tema.
- 40: faceți în Excel lista clasei, salvați-o „CSV UTF-8” cu `;` între coloane și tipăriți felicitările.
- 41: faceți un afiș cu codul QR al paginii școlii; ce se întâmplă cu desimea codului dacă adresa e mai lungă?
- Acoperiți cu degetul un colț al codului și scanați din nou: de ce mai merge? (nivelul de corecție)

## Șabloane pentru tipar (din lecția „Fișierele PDF”)

| Script | Ce face |
|---|---|
| sablon_afis_A3.py | șablon de afiș A3 pentru tipar: bleed 3 mm, culori CMYK, straturi, ghidaje |
| sablon_pliant_trifold.py | șablon de pliant A4 în trei, pliere în C |
| sablon_pliant_Z.py | șablon de pliant A4 în trei, pliere în Z (3 panouri de 99 mm) |
