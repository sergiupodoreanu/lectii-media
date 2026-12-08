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

## Șabloane pentru tipar (din lecția „Fișierele PDF”)

| Script | Ce face |
|---|---|
| sablon_afis_A3.py | șablon de afiș A3 pentru tipar: bleed 3 mm, culori CMYK, straturi, ghidaje |
| sablon_pliant_trifold.py | șablon de pliant A4 în trei, pliere în C |
| sablon_pliant_Z.py | șablon de pliant A4 în trei, pliere în Z (3 panouri de 99 mm) |
