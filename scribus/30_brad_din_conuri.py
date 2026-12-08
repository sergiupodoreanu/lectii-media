# -*- coding: utf-8 -*-
"""
30 - BRAD DIN TREI CONURI
Face desfășuratele a trei conuri (câte unul pe pagină) cu marginea de jos
tăiată în colți. Conurile au deschideri diferite, așa că, puse unul peste
altul, se opresc la înălțimi diferite și formează un brad în trei etaje,
înalt de aproximativ 17 cm. Globurile și ghirlandele se desenează singure.

Ce învață elevii: desfășurata conului (sector de cerc), legătura dintre
unghiul sectorului și raza bazei, coordonate polare.
Rulare: Script > Execute Script... > 30_brad_din_conuri.py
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


# ---- desfășurata conului: un sector de cerc cu vârful în (CX, CY) ----
# Un punct se dă prin unghi (grade, 0 = mijlocul din față al figurinei)
# și prin distanța de la vârf, în mm.
CX, CY = 148.5, 38.0


def pc(unghi, r):
    u = math.radians(90 + unghi)
    return [CX + r * math.cos(u), CY + r * math.sin(u)]


def banda(r1, r2, a1, a2, col, pasi=None):
    """Porțiune de inel între razele r1, r2 și unghiurile a1, a2."""
    pasi = pasi or max(4, int(abs(a2 - a1) / 4))
    pct = []
    for i in range(pasi + 1):
        pct += pc(a1 + (a2 - a1) * i / float(pasi), r2)
    for i in range(pasi, -1, -1):
        pct += pc(a1 + (a2 - a1) * i / float(pasi), r1)
    return forma(scribus.createPolygon(pct), col)


def bulina(unghi, r, raza, col):
    x, y = pc(unghi, r)
    return forma(scribus.createEllipse(x - raza, y - raza, 2 * raza, 2 * raza), col)


def puncte_con(R, deschidere, zimti=0):
    """Punctele conturului sectorului (vârful, apoi marginea de jos).
    zimti > 0: marginea de jos se taie în colți (pentru brad)."""
    jum = deschidere / 2.0
    pct = [CX, CY]
    if zimti:
        for i in range(2 * zimti + 1):
            a = -jum + deschidere * i / (2.0 * zimti)
            pct += pc(a, R if i % 2 == 0 else R - 7)
    else:
        n = max(8, int(deschidere / 3))
        for i in range(n + 1):
            pct += pc(-jum + deschidere * i / float(n), R)
    return pct


def linii_con(R, deschidere, pct):
    """Liniile de tăiere și de îndoire; se apelează după ce desenul este gata,
    ca liniile să rămână deasupra."""
    jum = deschidere / 2.0
    ex, ey = pc(-jum, 1)[0] - CX, pc(-jum, 1)[1] - CY            # direcția muchiei
    nx, ny = pc(-jum - 90, 1)[0] - CX, pc(-jum - 90, 1)[1] - CY  # spre exterior
    a, b = pc(-jum, 12), pc(-jum, R - 12)
    c = [CX + ex * (R - 18) + nx * 7, CY + ey * (R - 18) + ny * 7]
    d = [CX + ex * 18 + nx * 7, CY + ey * 18 + ny * 7]
    forma(scribus.createPolygon(a + b + c + d), "Clapa")       # clapa de lipire, 7 mm
    taiere(b + pct[2:] + [CX, CY] + a + d + c + b)             # tot conturul, cu clapa
    indoire(a[0], a[1], b[0], b[1])                            # îndoirea clapei

CONURI = [  # nume, raza sectorului (generatoarea conului) în mm, deschiderea în grade
    ("etajul de jos", 120.0, 210.0),
    ("etajul din mijloc", 110.0, 150.0),
    ("vârful", 100.0, 100.0),
]


def pasi_brad():
    """Pagina cu desenele pas cu pas."""
    titlu_pasi("BRAD DIN CONURI - cum se face, pas cu pas", 297)
    W, H = 136.0, 88.0
    loc = [(10 + c * 141, 24 + r * 91) for r in range(2) for c in range(2)]
    # 1
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Decupează cele trei bucăți",
                    "Taie pe linia roșie punctată, cu tot cu colții de jos și cu clapa gri de pe margine. "
                    "Sunt trei bucăți, câte una pe pagină.")
    p = mini_sector(cx, cy - 12, 36, 210, 10)
    hartie(p, "Verde0")
    l_taiere(p, True)
    foarfeca(cx - 40, cy + 6)
    # 2
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Răsucește în con și lipește",
                    "Adu cele două margini drepte una peste alta, cu desenul în afară. Clapa gri se "
                    "îndoaie pe linia albastră și se lipește pe dinăuntru.")
    hartie(mini_sector(cx - 34, cy - 8, 24, 210, 10, 1.8), "Verde0")
    sageata([cx - 6, cy, cx + 10, cy])
    con_desen(cx + 36, cy + 20, 17, 40, "Verde0", 7)
    forma(scribus.createLine(cx + 36, cy - 20, cx + 40, cy + 20), "None", "PContur", 0.5)
    # 3
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Îndoaie colții în afară",
                    "Îndoaie puțin fiecare colț de la poale spre exterior. Așa etajele bradului "
                    "se văd mai bine.")
    con_desen(cx, cy + 16, 22, 40, "Verde1", 8)
    for s in (-1, 1):
        sageata([cx + s * 12, cy + 12, cx + s * 19, cy + 17, cx + s * 30, cy + 19])
    # 4
    cx, cy = caseta(loc[3][0], loc[3][1], W, H, 4, "Așază conurile unul peste altul",
                    "Jos conul cel mai larg, la mijloc cel mijlociu, sus cel mai îngust. Fiecare se "
                    "oprește singur la înălțimea lui.")
    k, yb = 0.3, cy + 26
    con_desen(cx, yb, 70 * k, 97 * k, "Verde0", 9)
    con_desen(cx, yb - 33.5 * k, 45.8 * k, 100 * k, "Verde1", 7)
    con_desen(cx, yb - 72.8 * k, 27.8 * k, 96 * k, "Verde2", 5)


def main():
    global CY
    CY = 52.0
    try:
        samanta = int(intreaba("Brad din conuri", "Numărul de pornire pentru decorațiuni:", 24))
    except ValueError:
        samanta = 24
    random.seed(samanta)

    document(297, 210, 8)
    linii_sablon()
    culoare("Clapa", 235, 235, 235)
    culoare("Alb", 255, 255, 255)
    culoare("Aur", 245, 195, 50)
    globuri = [culoare("Glob1", 215, 40, 50), culoare("Glob2", 245, 195, 50),
               culoare("Glob3", 60, 120, 220), culoare("Glob4", 235, 235, 240)]
    scribus.setRedraw(False)

    for nr, (nume, R, desch) in enumerate(CONURI):
        if nr:
            scribus.newPage(-1)
        verde = culoare("Verde%d" % nr, 20, 110 + 22 * nr, 60)
        jum = desch / 2
        pct = puncte_con(R, desch, zimti=int(desch / 10))
        scribus.setFillColor(verde, scribus.createPolygon(pct))
        # ghirlande: șiruri de mărgele pe arce ondulate
        for rg in (R * 0.45, R * 0.72):
            a = -jum + 4
            while a < jum - 4:
                bulina(a, rg + 3.5 * math.sin(math.radians(a * 9)), 1.1, "Aur")
                a += 150.0 / rg
        # globuri și fulgi
        for _ in range(int(desch / 9)):
            bulina(random.uniform(-jum + 8, jum - 8), random.uniform(R * 0.3, R - 14),
                   random.uniform(2.5, 4.0), random.choice(globuri))
        for _ in range(int(desch / 4)):
            bulina(random.uniform(-jum + 4, jum - 4), random.uniform(R * 0.15, R - 9),
                   random.uniform(0.4, 0.9), "Alb")
        linii_con(R, desch, pct)

        raza_bazei = R * desch / 360.0
        inalt = math.sqrt(R * R - raza_bazei * raza_bazei)
        text(10, 8, 150, 8, "BRAD DIN CONURI - %s (%d din 3)" % (nume, nr + 1), 14, "Black", 0, F_BOLD)
        text(10, 17, 150, 5, "sector de %d°, raza %d mm  →  con cu raza bazei %.0f mm și înălțimea %.0f mm"
             % (desch, R, raza_bazei, inalt), 8, "Black")
        legenda(10, 186, False)
        text(128, 184, 160, 20,
             "1. Decupează pe linia roșie punctată, cu tot cu clapa gri.   2. Răsucește sectorul în con și lipește "
             "clapa pe dinăuntru.   3. Îndoaie ușor colții în afară.   4. Așază conurile unul peste altul: "
             "jos cel mai larg, sus cel mai îngust.", 8, "Black")

    pasi_brad()
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
