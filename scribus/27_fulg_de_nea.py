# -*- coding: utf-8 -*-
"""
27 - FULG DE NEA (ÎNDOIRE ȘI DECUPARE)
Face șablonul unui fulg de nea cu 6 brațe: un pătrat de 190 mm cu liniile
de îndoire și cu zonele care se taie (gri). Desenul se repetă pe toate
cele 12 felii, așa că rămâne la vedere oricum s-ar îndoi foaia. În colțul
paginii apare fulgul așa cum va arăta desfăcut. Alt număr de pornire dă
alt fulg.

Ce învață elevii: simetria prin oglindire și prin rotire, coordonate
polare, legătura dintre o felie de 30° și desenul întreg.
Rulare: Script > Execute Script... > 27_fulg_de_nea.py
"""
import math
import random
import sys
try:
    import scribus
except ImportError:
    print("Scriptul se rulează din Scribus: Script > Execute Script...")
    sys.exit(1)

MM = scribus.UNIT_MILLIMETERS


def alege_font(preferate):
    """Întoarce primul font din listă care este instalat pe calculator."""
    instalate = scribus.getFontNames()
    for nume in preferate:
        if nume in instalate:
            return nume
    return instalate[0]


F_NORMAL = alege_font(["Arial Regular", "Liberation Sans Regular", "DejaVu Sans Book"])
F_BOLD = alege_font(["Arial Bold", "Liberation Sans Bold", "DejaVu Sans Bold"])


def culoare(nume, r, g, b):
    """Definește o culoare RGB (0-255) în document."""
    scribus.defineColorRGB(nume, int(r), int(g), int(b))
    return nume


def text(x, y, w, h, continut, marime, col="Black", aliniere=0, font=None):
    """Creează un cadru de text. aliniere: 0 = stânga, 1 = centru, 2 = dreapta."""
    t = scribus.createText(x, y, w, h)
    scribus.setText(continut, t)
    scribus.setFont(font or F_NORMAL, t)
    scribus.setFontSize(marime, t)
    scribus.setTextColor(col, t)
    scribus.setTextAlignment(aliniere, t)
    return t


def forma(obiect, umplere="None", contur="None", grosime=0.0):
    """Stabilește umplerea și conturul unui obiect (grosimea în puncte)."""
    scribus.setFillColor(umplere, obiect)
    scribus.setLineColor(contur, obiect)
    scribus.setLineWidth(grosime, obiect)
    return obiect


def intreaba(titlu, mesaj, implicit):
    """Dialog cu valoare implicită; întoarce textul introdus."""
    r = scribus.valueDialog(titlu, mesaj, str(implicit))
    return r if r else str(implicit)


def document(latime, inaltime, margine=10.0):
    """Document nou cu dimensiunile date în milimetri."""
    scribus.newDocument((float(latime), float(inaltime)),
                        (margine, margine, margine, margine),
                        scribus.PORTRAIT, 1, MM, scribus.PAGE_1, 0, 1)


# ---- liniile de pe șabloane ----
# Fiecare linie se desenează de două ori: întâi un contur alb, mai gros,
# apoi linia colorată. Așa se vede clar și peste zonele colorate sau negre.
GROS_TAIERE = 2.2      # grosimi în puncte
GROS_INDOIRE = 1.0


def linii_sablon():
    culoare("Taiere", 225, 0, 0)
    culoare("Vale", 0, 60, 225)
    culoare("Munte", 150, 0, 200)
    culoare("Halou", 255, 255, 255)


def linie(puncte, col, gros, stil=None, inchis=False):
    """Linie frântă cu contur alb dedesubt. stil: None = continuă."""
    for (c, g) in (("Halou", gros + 1.8), (col, gros)):
        p = scribus.createPolygon(list(puncte)) if inchis else scribus.createPolyLine(list(puncte))
        forma(p, "None", c, g)
        if stil is not None and c != "Halou":
            scribus.setLineStyle(stil, p)
    return p


def taiere(puncte, inchis=False):
    """Linie de tăiere: roșie, punctată, groasă."""
    return linie(puncte, "Taiere", GROS_TAIERE, scribus.LINE_DOT, inchis)


def indoire(x1, y1, x2, y2, munte=False):
    """Linie de îndoire: linie plină; vale = albastru, munte = mov."""
    return linie([x1, y1, x2, y2], "Munte" if munte else "Vale", GROS_INDOIRE)


def legenda(x, y, cu_munte=True):
    """Legenda liniilor, cu colțul stânga-sus în (x, y)."""
    taiere([x, y + 2, x + 22, y + 2])
    text(x + 25, y, 70, 5, "SE TAIE (roșu, linie punctată groasă)", 8, "Black", 0, F_BOLD)
    indoire(x, y + 8, x + 22, y + 8)
    text(x + 25, y + 6, 70, 5, "SE ÎNDOAIE „vale” (albastru, linie plină)", 8, "Black", 0, F_BOLD)
    if cu_munte:
        indoire(x, y + 14, x + 22, y + 14, True)
        text(x + 25, y + 12, 70, 5, "SE ÎNDOAIE „munte” (mov, linie plină)", 8, "Black", 0, F_BOLD)


# ---- pagina „pas cu pas”: casete numerotate cu desene ----
def culori_pasi():
    culoare("PHartie", 255, 244, 205)     # fața hârtiei
    culoare("PVerso", 232, 214, 165)      # hârtie îndoită / strat de dedesubt
    culoare("PContur", 70, 70, 70)
    culoare("PNumar", 22, 40, 86)
    culoare("PSageata", 240, 110, 0)
    culoare("PAlb", 255, 255, 255)
    culoare("PGri", 205, 205, 205)


def titlu_pasi(titlu, latime):
    """Pagină nouă cu titlul instrucțiunilor."""
    scribus.newPage(-1)
    culori_pasi()
    text(10, 8, latime - 20, 9, titlu, 16, "PNumar", 0, F_BOLD)
    text(10, 17, latime - 20, 5, "Linia roșie punctată se taie. Liniile pline se îndoaie. "
         "Săgețile portocalii arată cum se mișcă hârtia.", 8, "Black")


def caseta(x, y, w, h, nr, titlu, descriere):
    """Casetă numerotată; întoarce centrul zonei de desen."""
    forma(scribus.createRect(x, y, w, h), "PAlb", "PContur", 0.6)
    forma(scribus.createEllipse(x + 3, y + 3, 10, 10), "PNumar")
    text(x + 3, y + 5.4, 10, 6, str(nr), 12, "PAlb", 1, F_BOLD)
    text(x + 16, y + 5, w - 19, 6, titlu, 10, "PNumar", 0, F_BOLD)
    text(x + 4, y + h - 17, w - 8, 16, descriere, 8, "Black")
    return x + w / 2.0, y + 14 + (h - 32) / 2.0


def hartie(puncte, col="PHartie", gros=0.6):
    return forma(scribus.createPolygon(list(puncte)), col, "PContur", gros)


def l_taiere(puncte, inchis=False):
    return linie(puncte, "Taiere", 1.5, scribus.LINE_DOT, inchis)


def l_indoire(puncte, munte=False, gros=0.9):
    return linie(puncte, "Munte" if munte else "Vale", gros)


def sageata(puncte):
    """Săgeată pe linia frântă dată, cu vârful la ultimul punct."""
    p = list(puncte)
    forma(scribus.createPolyLine(p), "None", "PSageata", 1.6)
    x2, y2, x1, y1 = p[-2], p[-1], p[-4], p[-3]
    d = math.hypot(x2 - x1, y2 - y1) or 1.0
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    forma(scribus.createPolygon([x2 + ux * 2.2, y2 + uy * 2.2,
                                 x2 - ux * 2.0 - uy * 2.0, y2 - uy * 2.0 + ux * 2.0,
                                 x2 - ux * 2.0 + uy * 2.0, y2 - uy * 2.0 - ux * 2.0]), "PSageata")


def arc_puncte(cx, cy, r, a1, a2, n=14, turtire=1.0):
    """Puncte pe un arc (grade; 0 = dreapta, 90 = jos)."""
    pct = []
    for i in range(n + 1):
        a = math.radians(a1 + (a2 - a1) * i / float(n))
        pct += [cx + r * math.cos(a), cy + turtire * r * math.sin(a)]
    return pct


def foarfeca(x, y):
    """Foarfecă mică, cu vârful spre dreapta, în punctul (x, y)."""
    for s in (-1, 1):
        forma(scribus.createLine(x - 9, y + s * 3.0, x, y - s * 1.2), "None", "PContur", 1.3)
        forma(scribus.createEllipse(x - 13.5, y + s * 3.6 - 2.2, 4.6, 4.4), "None", "PContur", 1.1)


def mini_sector(cx, cy, R, deschidere, zimti=0, adanc=2.5):
    """Sector de cerc mic, cu vârful în (cx, cy), deschis în jos."""
    jum = deschidere / 2.0
    pct = [cx, cy]
    n = 2 * zimti if zimti else 16
    for i in range(n + 1):
        a = math.radians(90 - jum + deschidere * i / float(n))
        r = R - adanc if (zimti and i % 2) else R
        pct += [cx + r * math.cos(a), cy + r * math.sin(a)]
    return pct


def con_desen(x, yb, r, h, col, zimti=0):
    """Con văzut din față: vârful sus, baza la yb. zimti > 0: poale în colți."""
    pct = [x, yb - h]
    if zimti:
        for i in range(2 * zimti + 1):
            pct += [x - r + 2.0 * r * i / (2 * zimti), yb + (0 if i % 2 == 0 else 2.2)]
    else:
        pct += arc_puncte(x, yb, r, 180, 0, 12, 0.18)
    return hartie(pct, col)


def clapa_lipire(p, q, spre, latime=7.0):
    """Punctele unei clape de lipire pe muchia p-q; „spre” este un punct din
    interiorul piesei, ca să se știe care parte este exteriorul."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    lung = math.hypot(dx, dy)
    ux, uy = dx / lung, dy / lung
    nx, ny = -uy, ux
    mx, my = (p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0
    if (mx - spre[0]) * nx + (my - spre[1]) * ny < 0:
        nx, ny = -nx, -ny
    t = min(latime, lung * 0.25)
    return [p[0], p[1], p[0] + ux * t + nx * latime, p[1] + uy * t + ny * latime,
            q[0] - ux * t + nx * latime, q[1] - uy * t + ny * latime, q[0], q[1]]


def oglinda(puncte, a, b):
    """Oglindește lista de puncte (x, y) față de dreapta care trece prin a și b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    rez = []
    for (x, y) in puncte:
        t = (x - a[0]) * ux + (y - a[1]) * uy
        rez.append((2 * (a[0] + t * ux) - x, 2 * (a[1] + t * uy) - y))
    return rez


def plat(puncte, ox=0.0, oy=0.0, k=1.0):
    """Transformă [(x, y), ...] în [x1, y1, x2, y2, ...], mutat și scalat."""
    rez = []
    for (x, y) in puncte:
        rez += [ox + k * x, oy + k * y]
    return rez


def numar_linie(x, y, n, col="Vale"):
    """Numărul unei linii de îndoire, într-un cerculeț."""
    forma(scribus.createEllipse(x - 2.8, y - 2.8, 5.6, 5.6), "PAlb", col, 0.8)
    text(x - 2.8, y - 1.8, 5.6, 4, str(n), 8, col, 1, F_BOLD)

RAZA = 92.0        # raza fulgului, în mm
FELII = 12


def punct(cx, cy, felie, a, r, scara=1.0):
    """Punctul (a grade, r mm) din felia dată; feliile impare sunt oglindite."""
    unghi = felie * 30 + a if felie % 2 == 0 else (felie + 1) * 30 - a
    u = math.radians(unghi)
    return [cx + scara * r * math.cos(u), cy + scara * r * math.sin(u)]


def poligon(cx, cy, felie, puncte, scara=1.0):
    pct = []
    for (a, r) in puncte:
        pct += punct(cx, cy, felie, a, r, scara)
    return pct


def deseneaza_felia():
    """Întoarce conturul feliei și lista de decupaje, în (unghi, rază)."""
    contur = [(0, RAZA),
              (random.uniform(6, 10), RAZA * random.uniform(0.60, 0.75)),
              (random.uniform(18, 24), RAZA * random.uniform(0.75, 0.90)),
              (30, RAZA * random.uniform(0.55, 0.70))]
    decupaje = []
    # crestături pe muchia de la 0° (între 0,18 și 0,55 din rază)
    r = RAZA * 0.18
    for _ in range(random.randint(2, 3)):
        lung = RAZA * random.uniform(0.08, 0.13)
        if r + lung > RAZA * 0.55:
            break
        decupaje.append([(0, r), (0, r + lung), (random.uniform(6, 11), r + lung * random.uniform(0.3, 1.2))])
        r += lung + RAZA * random.uniform(0.03, 0.06)
    # crestături pe muchia de la 30° (între 0,15 și 0,50 din rază)
    r = RAZA * 0.15
    for _ in range(random.randint(2, 3)):
        lung = RAZA * random.uniform(0.07, 0.12)
        if r + lung > RAZA * 0.50:
            break
        decupaje.append([(30, r), (30, r + lung), (random.uniform(19, 24), r + lung * random.uniform(0.3, 1.2))])
        r += lung + RAZA * random.uniform(0.03, 0.06)
    return contur, decupaje


def fulg_desfacut(px, py, sc, contur, decupaje):
    """Fulgul întreg, alb pe un disc albastru, la scara sc."""
    r = RAZA * sc * 1.15
    forma(scribus.createEllipse(px - r, py - r, 2 * r, 2 * r), "Noapte")
    tot = []
    for f in range(FELII):
        ordine = contur if f % 2 == 0 else contur[::-1]
        tot += poligon(px, py, f, ordine, sc)
    forma(scribus.createPolygon(tot), "Alb")
    for f in range(FELII):
        for d in decupaje:
            forma(scribus.createPolygon(poligon(px, py, f, d, sc)), "Noapte")


def oglindit(puncte, unghi):
    """Oglindește punctele (x, y) față de dreapta prin origine aflată la unghiul dat."""
    c, s = math.cos(math.radians(unghi)), math.sin(math.radians(unghi))
    rez = []
    for (x, y) in puncte:
        p = x * c + y * s
        rez.append((2 * p * c - x, 2 * p * s - y))
    return rez


def pasi_fulg(contur, decupaje):
    """Pagina cu desenele pas cu pas."""
    titlu_pasi("FULG DE NEA - cum se face, pas cu pas", 210)
    W, H = 92.0, 84.0
    loc = [(10 + c * 98, 24 + r * 88) for r in range(3) for c in range(2)]

    def mutat(puncte, ox, oy):
        rez = []
        for (x, y) in puncte:
            rez += [ox + x, oy + y]
        return rez

    # 1. tăierea pătratului
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Taie pătratul",
                    "Taie foaia pe linia roșie punctată. Rămâne un pătrat cu desenul fulgului.")
    p = [cx - 23, cy - 23, cx + 23, cy - 23, cx + 23, cy + 23, cx - 23, cy + 23]
    hartie(p)
    l_taiere(p, True)
    foarfeca(cx - 23, cy + 12)

    # 2. îndoirea în două
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Îndoaie în două, pe linia 1",
                    "Jumătatea de sus vine peste cea de jos, prin spate: desenul rămâne în afară, la vedere.")
    hartie([cx - 23, cy - 23, cx + 23, cy - 23, cx + 23, cy + 23, cx - 23, cy + 23])
    l_indoire([cx - 23, cy, cx + 23, cy], False, 1.6)
    text(cx - 31, cy - 2, 6, 5, "1", 9, "Vale", 1, F_BOLD)
    sageata(arc_puncte(cx + 23, cy, 15, -75, 75))

    # 3. îndoirea în trei
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Îndoaie în trei, pe liniile 2",
                    "Partea din dreapta se îndoaie în față, cea din stânga în spate, ca un evantai. "
                    "Muchia îndoită este sus.")
    oy = cy - 16
    hartie([cx - 32, oy, cx + 32, oy, cx + 32, oy + 32, cx - 32, oy + 32])
    l_indoire([cx - 32, oy, cx + 32, oy], False, 1.6)
    d = 32 * math.tan(math.radians(30))
    l_indoire([cx, oy, cx + d, oy + 32], False, 1.2)
    l_indoire([cx, oy, cx - d, oy + 32], False, 1.2)
    text(cx + d - 1, oy + 33, 6, 5, "2", 9, "Vale", 1, F_BOLD)
    text(cx - d - 5, oy + 33, 6, 5, "2", 9, "Vale", 1, F_BOLD)
    sageata([cx + 28, oy + 10, cx + 20, oy + 4, cx + 9, oy + 9])
    text(cx + 16, oy - 6, 18, 5, "în față", 7.5, "PSageata", 0, F_BOLD)
    sageata([cx - 28, oy + 10, cx - 20, oy + 4, cx - 9, oy + 9])
    text(cx - 34, oy - 6, 18, 5, "în spate", 7.5, "PSageata", 2, F_BOLD)

    # 4. îndoirea în două, pe linia 3
    cx, cy = caseta(loc[3][0], loc[3][1], W, H, 4, "Îndoaie în două, pe linia 3",
                    "A rămas o felie lată. Îndoaie jumătatea stângă peste cea dreaptă, pe linia din mijloc.")
    oy, a = cy - 22, 28.0
    d = a * math.tan(math.radians(30))
    dreapta = [(0, 0), (a, 0), (a, a), (d, a)]
    stanga = [(0, 0), (-a, 0), (-a, a), (-d, a)]
    hartie(mutat(oglindit(stanga, 120), cx, oy), "PVerso")
    hartie(mutat(oglindit(dreapta, 60), cx, oy), "PVerso")
    hartie(mutat([(0, 0), (d, a), (-d, a)], cx, oy))
    l_indoire([cx, oy, cx, oy + a * 1.37], False, 0.9)
    text(cx - 3, oy + a * 1.37, 6, 5, "3", 9, "Vale", 1, F_BOLD)
    sageata([cx - 13, oy + 20, cx - 2, oy + 12, cx + 9, oy + 20])

    # 5. decuparea
    cx, cy = caseta(loc[4][0], loc[4][1], W, H, 5, "Taie tot ce este gri",
                    "Ține felia strâns și taie prin toate straturile: întâi crestăturile gri de pe "
                    "margini, apoi vârful.")
    ox, oy, sc = cx - 8, cy - 25, 0.52
    felie = 2                                             # felia dintre 60° și 90°
    hartie(poligon(ox, oy, felie, [(0, 0), (0, 94), (10, 94), (20, 94), (30, 94)], sc))
    rest = contur + [(30, 94), (20, 94), (10, 94), (0, 94)]
    forma(scribus.createPolygon(poligon(ox, oy, felie, rest, sc)), "PGri")
    for dec in decupaje:
        forma(scribus.createPolygon(poligon(ox, oy, felie, dec, sc)), "PGri")
        l_taiere(poligon(ox, oy, felie, dec, sc), True)
    l_taiere(poligon(ox, oy, felie, contur, sc))
    foarfeca(ox + 4, oy + 40)

    # 6. desfacerea
    cx, cy = caseta(loc[5][0], loc[5][1], W, H, 6, "Desfă fulgul",
                    "Desfă îndoiturile una câte una, fără să tragi. Netezește fulgul sub o carte grea.")
    fulg_desfacut(cx, cy, 0.24, contur, decupaje)


def main():
    try:
        samanta = int(intreaba("Fulg de nea", "Numărul de pornire (alt număr = alt fulg):", 7))
    except ValueError:
        samanta = 7
    random.seed(samanta)
    contur, decupaje = deseneaza_felia()

    document(210, 297, 10)
    linii_sablon()
    culoare("Gri", 212, 212, 212)
    culoare("Noapte", 20, 40, 90)
    culoare("Alb", 255, 255, 255)
    scribus.setRedraw(False)

    cx, cy, lat = 105.0, 105.0, 190.0
    # zonele care se taie, pe toate cele 12 felii
    rest = contur + [(30, 94), (20, 94), (10, 94), (0, 94)]
    for f in range(FELII):
        forma(scribus.createPolygon(poligon(cx, cy, f, rest)), "Gri")
        for d in decupaje:
            forma(scribus.createPolygon(poligon(cx, cy, f, d)), "Gri")
    # pătratul de decupat
    taiere([cx - lat / 2, cy - lat / 2, cx + lat / 2, cy - lat / 2,
            cx + lat / 2, cy + lat / 2, cx - lat / 2, cy + lat / 2], True)
    # liniile de îndoire, numerotate în ordinea îndoirii
    for unghi, pas in [(0, 1), (60, 2), (120, 2), (30, 3), (90, 3), (150, 3)]:
        u = math.radians(unghi)
        dx, dy = 94 * math.cos(u), 94 * math.sin(u)
        linie([cx - dx, cy - dy, cx + dx, cy + dy], "Vale", [0, 1.8, 1.2, 0.7][pas])
        for semn in (1, -1):
            ex, ey = cx + semn * 0.955 * dx, cy + semn * 0.955 * dy
            forma(scribus.createEllipse(ex - 2.6, ey - 2.6, 5.2, 5.2), "Alb", "Vale", 0.8)
            text(ex - 2.6, ey - 1.7, 5.2, 4, str(pas), 8, "Vale", 1, F_BOLD)

    # instrucțiuni
    text(10, 204, 120, 7, "FULG DE NEA nr. %d" % samanta, 15, "Noapte", 0, F_BOLD)
    text(10, 213, 122, 78,
         "1. Taie pătratul pe linia roșie punctată. Liniile albastre pline se îndoaie, nu se taie.\n"
         "2. Îndoaie în două pe linia 1 (cea mai groasă), cu desenul în afară.\n"
         "3. Îndoaie în trei pe cele două linii 2: o parte "
         "în față, cealaltă în spate, ca la un evantai.\n"
         "4. Îndoaie în două pe linia 3 (cea mai subțire). Rămâne o felie îngustă, "
         "cu desenul gri la vedere.\n"
         "5. Taie prin toate straturile tot ce este gri, apoi tot ce este în "
         "afara desenului.\n"
         "6. Desfă cu grijă și netezește fulgul sub o carte.\n\n"
         "Hârtia subțire (80 g/m² sau mai puțin) se taie mai ușor.", 9, "Black")

    # previzualizare: fulgul desfăcut
    fulg_desfacut(166.0, 249.0, 0.36, contur, decupaje)
    text(128, 289, 76, 5, "așa arată fulgul desfăcut", 8, "Noapte", 1)

    pasi_fulg(contur, decupaje)
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
