# -*- coding: utf-8 -*-
"""
31 - CUTIUȚĂ ORIGAMI CU CAPAC (MASU)
Face două pătrate cu liniile de îndoire ale cutiei tradiționale japoneze
„masu”: unul pentru cutie și unul, cu 8 mm mai mare, pentru capac. Cutia se
face numai din îndoiri, fără tăieturi în interior și fără lipici. Liniile
tipărite rămân în interiorul cutiei, deci se poate tipări pe hârtie colorată.

Ce învață elevii: tiparul de îndoituri (crease pattern), împărțirea
diagonalei în 8 părți, cum rezultă dimensiunile cutiei din latura foii.
Rulare: Script > Execute Script... > 31_cutiuta_origami.py
"""
import math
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


def linie_oblica(cx, cy, h, c, familie, pas):
    """Linie la 45° prin pătratul cu centrul (cx, cy) și jumătatea laturii h.
    familie 0: x + y = c;  familie 1: x - y = c."""
    if familie == 0:
        p = (c - h, h, h, c - h) if c >= 0 else (-h, c + h, c + h, -h)
    else:
        p = (c - h, -h, h, h - c) if c >= 0 else (-h, -h - c, h + c, h)
    linie([cx + p[0], cy + p[1], cx + p[2], cy + p[3]], "Vale", 1.7 if pas == 1 else 0.9)


def numar(x, y, n):
    forma(scribus.createEllipse(x - 2.6, y - 2.6, 5.2, 5.2), "Alb", "Vale", 0.8)
    text(x - 2.6, y - 1.7, 5.2, 4, str(n), 8, "Vale", 1, F_BOLD)


def patrat(a, nume):
    h = a / 2.0
    cx, cy = 105.0, 8.0 + h
    # fundul cutiei
    forma(scribus.createPolygon([cx - h / 2, cy, cx, cy - h / 2, cx + h / 2, cy, cx, cy + h / 2]), "Fund")
    taiere([cx - h, cy - h, cx + h, cy - h, cx + h, cy + h, cx - h, cy + h], True)
    for familie in (0, 1):
        for j in (-3, -2, -1, 1, 2, 3):          # diagonala împărțită în 8
            linie_oblica(cx, cy, h, j * h / 2.0, familie, 1 if abs(j) == 2 else 2)
    # liniile 3: colțurile pereților
    for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        linie([cx + dx * h / 2, cy + dy * h / 2, cx + dx * h, cy + dy * h], "Munte", 1.1)
        numar(cx + dx * h * 0.8, cy + dy * h * 0.8, 3)
    for (dx, dy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        numar(cx + dx * h * 0.5, cy + dy * h * 0.5, 1)
        numar(cx + dx * h * 0.25, cy + dy * h * 0.25, 2)
        numar(cx + dx * h * 0.75, cy + dy * h * 0.75, 2)
    latura = a / (2 * math.sqrt(2))
    text(cx - 30, cy - 7, 60, 7, nume, 13, "Vale", 1, F_BOLD)
    text(cx - 30, cy + 1, 60, 5, "%.0f × %.0f × %.0f mm" % (latura, latura, latura / 2), 8, "Vale", 1)

    y = 8 + a + 3
    text(10, y, 190, 6, "%s - pătrat de %.0f mm" % (nume, a), 12, "Black", 0, F_BOLD)
    text(10, y + 7, 190, 297 - y - 12,
         "1. Taie pătratul pe linia roșie punctată și ține-l cu liniile în sus. Toate celelalte linii se îndoaie: albastru gros = liniile 1, albastru subțire = liniile 2, mov = liniile 3.\n"
         "2. Îndoaie cele patru colțuri la centru, pe liniile 1. Rămâne un pătrat mai mic.\n"
         "3. Îndoaie două laturi opuse ale pătratului mic până la centru (liniile 2), apoi desfă. "
         "Fă la fel cu celelalte două laturi.\n"
         "4. Desfă două colțuri opuse; celelalte două rămân îndoite la centru.\n"
         "5. Ridică în picioare, pe liniile 2, cei doi pereți care au rămas îndoiți.\n"
         "6. Ridică al treilea perete: capetele pereților se strâng spre interior pe liniile 3 "
         "(mov), iar colțul foii trece peste perete și se culcă pe fund. La fel al patrulea perete.",
         8, "Black")


def pasi_cutie():
    """Pagina cu desenele pas cu pas."""
    titlu_pasi("CUTIUȚĂ ORIGAMI - cum se face, pas cu pas", 210)
    W, H = 92.0, 84.0
    loc = [(10 + c * 98, 24 + r * 88) for r in range(3) for c in range(2)]
    u = 11.0                                   # jumătate din latura pătratului mic

    def desfacut(cx, cy, pereti=False):
        """Pătratul mic cu două colțuri opuse desfăcute (stânga și dreapta)."""
        hartie([cx - 2 * u, cy, cx - u, cy - u, cx + u, cy - u, cx + 2 * u, cy, cx + u, cy + u, cx - u, cy + u])
        if pereti:
            for s in (-1, 1):
                hartie([cx - u, cy + s * u, cx + u, cy + s * u, cx + 1.5 * u, cy + s * u / 2,
                        cx - 1.5 * u, cy + s * u / 2], "PVerso", 0.4)
        for s in (-1, 1):                      # colțurile rămase îndoite, sus și jos
            forma(scribus.createPolyLine([cx - u, cy + s * u, cx, cy, cx + u, cy + s * u]), "None", "PContur", 0.5)
            l_indoire([cx - 1.5 * u, cy + s * u / 2, cx + 1.5 * u, cy + s * u / 2])
            l_indoire([cx + s * u / 2, cy - u, cx + s * u / 2, cy + u])

    # 1
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Taie pătratul",
                    "Taie pe linia roșie punctată și așază pătratul cu liniile în sus.")
    p = [cx - 22, cy - 22, cx + 22, cy - 22, cx + 22, cy + 22, cx - 22, cy + 22]
    hartie(p)
    l_taiere(p, True)
    foarfeca(cx - 22, cy + 12)

    # 2
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Colțurile la centru (liniile 1)",
                    "Îndoaie pe rând cele patru colțuri până în centrul foii, pe liniile albastre "
                    "groase. Rămâne un pătrat mai mic.")
    hartie([cx - 22, cy - 22, cx + 22, cy - 22, cx + 22, cy + 22, cx - 22, cy + 22])
    l_indoire([cx - 22, cy, cx, cy - 22, cx + 22, cy, cx, cy + 22, cx - 22, cy], False, 1.5)
    for (sx, sy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        sageata([cx + sx * 20, cy + sy * 20, cx + sx * 4, cy + sy * 4])

    # 3
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Laturile la centru (liniile 2)",
                    "Îndoaie latura de sus și latura de jos până la centru, apoi desfă-le. Rotește "
                    "pătratul un sfert de tură și fă la fel.")
    a = 16.0
    hartie([cx - a, cy - a, cx + a, cy - a, cx + a, cy + a, cx - a, cy + a])
    forma(scribus.createLine(cx - a, cy - a, cx + a, cy + a), "None", "PContur", 0.5)
    forma(scribus.createLine(cx - a, cy + a, cx + a, cy - a), "None", "PContur", 0.5)
    for s in (-1, 1):
        l_indoire([cx - a, cy + s * a / 2, cx + a, cy + s * a / 2])
        sageata(arc_puncte(cx + a + 2, cy + s * a / 2, a / 2, s * 80, -s * 80))
    text(cx - a - 20, cy - a / 2 - 2, 18, 5, "linia 2", 7.5, "Vale", 2, F_BOLD)
    text(cx - a - 20, cy + a / 2 - 2, 18, 5, "linia 2", 7.5, "Vale", 2, F_BOLD)

    # 4
    cx, cy = caseta(loc[3][0], loc[3][1], W, H, 4, "Desfă două colțuri opuse",
                    "Desfă colțul din stânga și pe cel din dreapta. Colțurile de sus și de jos "
                    "rămân îndoite la centru.")
    desfacut(cx, cy)
    for s in (-1, 1):
        sageata([cx + s * 3, cy, cx + s * 1.6 * u, cy])

    # 5
    cx, cy = caseta(loc[4][0], loc[4][1], W, H, 5, "Ridică primii doi pereți",
                    "Ridică în picioare, pe liniile 2, fâșia de sus și fâșia de jos (mai închise "
                    "în desen). Sunt pereții lungi ai cutiei.")
    desfacut(cx, cy, True)
    for s in (-1, 1):
        sageata(arc_puncte(cx + 2.3 * u, cy + s * u * 0.75, u * 0.45, s * 100, -s * 60))
        text(cx + 2.95 * u, cy + s * u * 0.75 - 2, 16, 5, "ridică", 7.5, "PSageata", 0, F_BOLD)

    # 6
    cx, cy = caseta(loc[5][0], loc[5][1], W, H, 6, "Ridică ultimii doi pereți",
                    "Ridică un capăt: colțurile se strâng înăuntru pe liniile 3, iar vârful foii trece "
                    "peste perete și se culcă pe fund. La fel la celălalt capăt.")
    k, a, c = 1.0, 20.0, 10.0

    def iz(X, Y, Z):
        return [cx + (X - Y) * 0.866 * k, cy + 6 + (X + Y) * 0.5 * k - a * 0.5 - Z * k]

    hartie(iz(0, 0, 0) + iz(a, 0, 0) + iz(a, 0, c) + iz(0, 0, c), "PVerso")       # pereții din spate
    hartie(iz(0, 0, 0) + iz(0, a, 0) + iz(0, a, c) + iz(0, 0, c), "PVerso")
    hartie(iz(0, 0, 0) + iz(a, 0, 0) + iz(a, a, 0) + iz(0, a, 0))                 # fundul
    forma(scribus.createLine(*(iz(0, 0, 0) + iz(a, a, 0))), "None", "PContur", 0.5)
    forma(scribus.createLine(*(iz(a, 0, 0) + iz(0, a, 0))), "None", "PContur", 0.5)
    hartie(iz(a, 0, 0) + iz(a, a, 0) + iz(a, a, c) + iz(a, 0, c))                 # pereții din față
    hartie(iz(0, a, 0) + iz(a, a, 0) + iz(a, a, c) + iz(0, a, c))
    v = iz(a / 2, 0, c)                                                           # peste peretele din spate
    sageata([v[0] + 12, v[1] - 13, v[0] + 4, v[1] - 14, v[0] - 1, v[1] - 3, iz(a / 2, a * 0.3, 0)[0],
             iz(a / 2, a * 0.3, 0)[1]])


def main():
    try:
        a = float(intreaba("Cutiuță origami", "Latura pătratului pentru cutie, în mm (80-190):", 190))
    except ValueError:
        a = 190.0
    a = max(80.0, min(190.0, a))

    document(210, 297, 8)
    linii_sablon()
    culoare("Fund", 225, 235, 250)
    culoare("Alb", 255, 255, 255)
    scribus.setRedraw(False)
    patrat(a, "CUTIE")
    scribus.newPage(-1)
    patrat(a + 8, "CAPAC")
    pasi_cutie()
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
