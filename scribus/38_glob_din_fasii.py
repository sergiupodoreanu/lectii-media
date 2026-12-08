# -*- coding: utf-8 -*-
"""
38 - GLOB DIN FÂȘII
Face șablonul unui glob de agățat în brad: 12 fâșii colorate, două discuri
cu raze numerotate (pe ele se lipesc capetele fâșiilor), două capace și o
agățătoare. Fâșiile se arcuiesc între cele două discuri și formează o sferă
cu diametrul de aproximativ 9,5 cm.

Ce învață elevii: împărțirea cercului în părți egale, legătura dintre
lungimea fâșiei și diametrul globului (jumătate de cerc), repetarea unui modul.
Rulare: Script > Execute Script... > 38_glob_din_fasii.py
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

N = 12                 # numărul de fâșii
LAT = 14.0             # lățimea unei fâșii, mm
LUNG = 150.0           # lungimea arcuită (între îndoituri), mm
CAPAT = 10.0           # capătul care se lipește pe disc, mm
RD = 17.0              # raza discului, mm


def fasii(x0, y0):
    random.seed(12)
    total = LUNG + 2 * CAPAT
    for i in range(N):
        x = x0 + i * LAT
        col = "Rosu" if i % 2 == 0 else "Verde"
        forma(scribus.createRect(x, y0, LAT, total), col)
        forma(scribus.createRect(x, y0, LAT, CAPAT), "Clapa")
        forma(scribus.createRect(x, y0 + total - CAPAT, LAT, CAPAT), "Clapa")
        text(x, y0 + 2.5, LAT, 5, str(i + 1), 8, "Black", 1, F_BOLD)
        text(x, y0 + total - 7, LAT, 5, str(i + 1), 8, "Black", 1, F_BOLD)
        y = y0 + CAPAT + 8                                   # decor: buline și romburi
        while y < y0 + total - CAPAT - 6:
            if i % 2 == 0:
                r = random.uniform(1.5, 3.0)
                forma(scribus.createEllipse(x + LAT / 2 - r, y - r, 2 * r, 2 * r), "Auriu")
            else:
                forma(scribus.createPolygon([x + LAT / 2, y - 3.5, x + LAT / 2 + 3, y, x + LAT / 2, y + 3.5,
                                             x + LAT / 2 - 3, y]), "PAlb")
            y += 11
    for i in range(N + 1):
        taiere([x0 + i * LAT, y0, x0 + i * LAT, y0 + total])
    taiere([x0, y0, x0 + N * LAT, y0])
    taiere([x0, y0 + total, x0 + N * LAT, y0 + total])
    indoire(x0, y0 + CAPAT, x0 + N * LAT, y0 + CAPAT)
    indoire(x0, y0 + total - CAPAT, x0 + N * LAT, y0 + total - CAPAT)


def disc(cx, cy, raze=True, k=1.0):
    r = RD * k
    forma(scribus.createEllipse(cx - r, cy - r, 2 * r, 2 * r), "Auriu" if not raze else "PAlb")
    if raze:
        for i in range(N):
            a = math.radians(i * 360.0 / N - 90)
            forma(scribus.createLine(cx + 3 * k * math.cos(a), cy + 3 * k * math.sin(a),
                                     cx + r * math.cos(a), cy + r * math.sin(a)), "None", "PContur", 0.4)
            if k == 1.0:
                text(cx + (r - 4.5) * math.cos(a + 0.26) - 2.5, cy + (r - 4.5) * math.sin(a + 0.26) - 1.6, 5, 4,
                     str(i + 1), 5.5, "Black", 1)
    else:
        for i in range(8):
            a = math.radians(i * 45)
            forma(scribus.createEllipse(cx + 0.6 * r * math.cos(a) - 1.5 * k, cy + 0.6 * r * math.sin(a) - 1.5 * k,
                                        3 * k, 3 * k), "Rosu")
    pct = arc_puncte(cx, cy, r, 0, 360, 48)
    return pct


def glob_desen(cx, cy, R, deschis=1.0):
    """Globul văzut din față: fâșiile ca arce între cei doi poli."""
    for i in range(7):
        fi = math.radians(-90 + i * 30)
        pct = []
        for j in range(25):
            t = math.radians(j * 7.5)
            pct += [cx + R * math.sin(t) * math.sin(fi) * deschis, cy - R * math.cos(t)]
        forma(scribus.createPolyLine(pct), "None", "Rosu" if i % 2 == 0 else "Verde", 3.2)
    for s in (-1, 1):
        forma(scribus.createEllipse(cx - 5, cy + s * R - 1.5, 10, 3), "Auriu", "PContur", 0.4)


def pasi_glob():
    titlu_pasi("GLOB DIN FÂȘII - cum se face, pas cu pas", 210)
    W, H = 92.0, 128.0
    loc = [(10 + c * 98, 24 + r * 132) for r in range(2) for c in range(2)]
    # 1
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Taie fâșiile și discurile",
                    "Taie cele 12 fâșii, cele două discuri cu raze, cele două capace aurii și "
                    "agățătoarea. Îndoaie capetele gri ale fâșiilor pe linia albastră.")
    for i in range(6):
        x = cx - 36 + i * 7
        forma(scribus.createRect(x, cy - 40, 5, 70), "Rosu" if i % 2 == 0 else "Verde")
        forma(scribus.createRect(x, cy - 40, 5, 5), "Clapa")
        forma(scribus.createRect(x, cy + 25, 5, 5), "Clapa")
        l_taiere([x, cy - 40, x + 5, cy - 40, x + 5, cy + 30, x, cy + 30], True)
        l_indoire([x, cy - 35, x + 5, cy - 35], False, 0.7)
        l_indoire([x, cy + 25, x + 5, cy + 25], False, 0.7)
    for (dy, raze) in ((-22, True), (14, False)):
        l_taiere(disc(cx + 26, cy + dy, raze, 0.8), True)
    foarfeca(cx - 6, cy + 40)
    # 2
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Lipește capetele de jos pe disc",
                    "Lipește un capăt al fiecărei fâșii pe un disc cu raze: fâșia 1 pe raza 1, "
                    "fâșia 2 pe raza 2 și tot așa. Iese un soare cu 12 raze. Vedere de sus:")
    for i in range(N):
        a = math.radians(i * 30 - 90)
        ux, uy = math.cos(a), math.sin(a)
        p = [cx + ux * 4 - uy * 3, cy + uy * 4 + ux * 3, cx + ux * 40 - uy * 3, cy + uy * 40 + ux * 3,
             cx + ux * 40 + uy * 3, cy + uy * 40 - ux * 3, cx + ux * 4 + uy * 3, cy + uy * 4 - ux * 3]
        hartie(p, "Rosu" if i % 2 == 0 else "Verde", 0.3)
    forma(scribus.createEllipse(cx - 9, cy - 9, 18, 18), "PAlb", "PContur", 0.5)
    # 3
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Ridică fâșiile și lipește-le sus",
                    "Ridică fâșiile una câte una și lipește capătul de sus pe al doilea disc, pe raza "
                    "cu același număr. Fâșiile se arcuiesc singure.")
    glob_desen(cx, cy + 4, 30, 0.75)
    sageata(arc_puncte(cx - 34, cy + 22, 16, 100, 200))
    sageata(arc_puncte(cx + 34, cy + 22, 16, 80, -20))
    # 4
    cx, cy = caseta(loc[3][0], loc[3][1], W, H, 4, "Capacele și agățătoarea",
                    "Îndoaie agățătoarea în buclă și lipește-i capetele pe discul de sus. Lipește "
                    "capacele aurii peste cele două discuri, ca să ascundă capetele.")
    glob_desen(cx, cy + 8, 30)
    forma(scribus.createEllipse(cx - 4, cy - 40, 8, 17), "None", "Auriu", 2.2)


def main():
    document(210, 297, 8)
    linii_sablon()
    culori_pasi()
    culoare("Clapa", 225, 225, 225)
    culoare("Rosu", 205, 35, 45)
    culoare("Verde", 25, 120, 65)
    culoare("Auriu", 240, 190, 60)
    scribus.setRedraw(False)

    text(10, 8, 190, 8, "GLOB DIN FÂȘII - %d fâșii de %g × %g mm" % (N, LAT, LUNG + 2 * CAPAT), 14,
         "Black", 0, F_BOLD)
    text(10, 17, 190, 5, "diametrul globului ≈ 2 × %g / π = %.0f mm (fiecare fâșie este o jumătate de cerc)"
         % (LUNG, 2 * LUNG / math.pi), 8, "Black")
    fasii((210 - N * LAT) / 2, 26)
    y = 26 + LUNG + 2 * CAPAT + 6 + RD
    for i, raze in enumerate((True, True, False, False)):
        cx = 30 + i * 40
        taiere(disc(cx, y, raze), True)
    text(12, y + RD + 1, 75, 5, "discuri cu raze (2 buc.)", 7, "Black", 1)
    text(92, y + RD + 1, 75, 5, "capace (2 buc.)", 7, "Black", 1)
    forma(scribus.createRect(172, y - RD, 8, 70), "Auriu")           # agățătoarea
    taiere([172, y - RD, 180, y - RD, 180, y - RD + 70, 172, y - RD + 70], True)
    text(182, y - RD + 2, 20, 12, "agăță-\ntoare", 7, "Black")
    legenda(12, y + RD + 10, False)

    pasi_glob()
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
