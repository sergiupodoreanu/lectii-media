# -*- coding: utf-8 -*-
"""
29 - STEA ÎN RELIEF, DIN DOUĂ JUMĂTĂȚI
Face șablonul unei stele de agățat în brad sau la fereastră. Documentul are
două pagini cu aceeași stea; fiecare se îndoaie în relief (munte spre
vârfuri, vale spre scobituri), apoi cele două jumătăți se lipesc spate în
spate, cu clapele. Numărul de colțuri se alege la rulare.

Ce învață elevii: poligonul stelat, îndoirea munte / vale, clapele de
lipire și de ce jumătățile identice se potrivesc când una este întoarsă.
Rulare: Script > Execute Script... > 29_stea_3d.py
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


def varf(cx, cy, raza, unghi):
    u = math.radians(unghi - 90)
    return cx + raza * math.cos(u), cy + raza * math.sin(u)


def clapa(p, q, cx, cy, latime=7.0):
    """Clapă de lipire pe muchia p-q, spre exteriorul stelei."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    lung = math.hypot(dx, dy)
    ux, uy = dx / lung, dy / lung
    nx, ny = -uy, ux
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    if (mx - cx) * nx + (my - cy) * ny < 0:       # normala trebuie să iasă din stea
        nx, ny = -nx, -ny
    t = min(latime, lung * 0.25)
    return [p[0], p[1],
            p[0] + ux * t + nx * latime, p[1] + uy * t + ny * latime,
            q[0] - ux * t + nx * latime, q[1] - uy * t + ny * latime,
            q[0], q[1]]


def stea(cx, cy, colturi, R, r, deschis, inchis):
    pas = 180.0 / colturi
    pct = [varf(cx, cy, R if i % 2 == 0 else r, i * pas) for i in range(2 * colturi)]
    # fețele, în două tonuri, ca să se vadă relieful și pe hârtie
    for i in range(2 * colturi):
        p, q = pct[i], pct[(i + 1) % (2 * colturi)]
        forma(scribus.createPolygon([cx, cy, p[0], p[1], q[0], q[1]]),
              deschis if i % 2 == 0 else inchis)
    # conturul și clapele (o clapă pe fiecare a doua muchie)
    for i in range(2 * colturi):
        p, q = pct[i], pct[(i + 1) % (2 * colturi)]
        if i % 2 == 0:
            forma(scribus.createPolygon(clapa(p, q, cx, cy)), "Clapa")
            taiere(clapa(p, q, cx, cy))
            indoire(p[0], p[1], q[0], q[1])
        else:
            taiere([p[0], p[1], q[0], q[1]])
    # îndoirile din centru: munte spre vârfuri, vale spre scobituri
    for i, p in enumerate(pct):
        indoire(cx, cy, p[0], p[1], i % 2 == 0)


def pasi_stea(colturi, raport):
    """Pagina cu desenele pas cu pas."""
    titlu_pasi("STEA ÎN RELIEF - cum se face, pas cu pas", 210)
    W, H = 92.0, 84.0
    loc = [(10 + c * 98, 24 + r * 88) for r in range(3) for c in range(2)]
    n = 2 * colturi

    def mica(cx, cy, R, fete=None, clape=None, taie=False, indoiri=False):
        pct = [varf(cx, cy, R if i % 2 == 0 else R * raport, i * 180.0 / colturi) for i in range(n)]
        if clape:
            for i in range(0, n, 2):
                hartie(clapa(pct[i], pct[i + 1], cx, cy, 3.2), clape, 0.4)
        for i in range(n):
            p, q = pct[i], pct[(i + 1) % n]
            col = (fete[i % 2] if fete else "PHartie")
            forma(scribus.createPolygon([cx, cy, p[0], p[1], q[0], q[1]]), col)
        if indoiri:
            for i, p in enumerate(pct):
                l_indoire([cx, cy, p[0], p[1]], i % 2 == 0, 0.8)
        for i in range(n):
            p, q = pct[i], pct[(i + 1) % n]
            if taie:
                l_taiere(clapa(p, q, cx, cy, 3.2) if (i % 2 == 0 and clape) else [p[0], p[1], q[0], q[1]])
            if i % 2 == 0 and clape and indoiri:
                l_indoire([p[0], p[1], q[0], q[1]], False, 0.8)
        return pct

    # 1
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Decupează steaua",
                    "Taie pe linia roșie punctată, cu tot cu clapele gri. Clapele nu se taie de pe stea.")
    mica(cx, cy + 2, 23, None, "PGri", True)
    foarfeca(cx - 26, cy + 18)
    # 2
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Apasă liniile de îndoire",
                    "Trage cu un pix fără pastă, pe riglă, peste toate liniile pline: din centru spre "
                    "vârfuri, din centru spre scobituri și la baza clapelor.")
    mica(cx, cy + 2, 23, None, "PGri", False, True)
    # 3
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Îndoaie în relief",
                    "Liniile mov (spre vârfuri) se îndoaie cu muchia în sus, cele albastre (spre "
                    "scobituri) cu muchia în jos. Steaua se ridică.")
    mica(cx - 14, cy + 2, 21, ("Aur1", "Aur2"), None, False, True)
    zx, zy = cx + 16, cy + 4
    forma(scribus.createPolyLine([zx, zy + 5, zx + 6, zy - 5, zx + 12, zy + 5, zx + 18, zy - 5, zx + 24, zy + 5]),
          "None", "PContur", 1.4)
    for i in range(5):
        forma(scribus.createEllipse(zx + 6 * i - 1.6, zy + (5 if i % 2 == 0 else -5) - 1.6, 3.2, 3.2),
              "Vale" if i % 2 == 0 else "Munte")
    text(zx - 4, zy - 15, 32, 5, "mov = în sus", 7.5, "Munte", 1, F_BOLD)
    text(zx - 4, zy + 9, 32, 5, "albastru = în jos", 7.5, "Vale", 1, F_BOLD)
    # 4
    cx, cy = caseta(loc[3][0], loc[3][1], W, H, 4, "Îndoaie clapele spre spate",
                    "Toate clapele gri se îndoaie în jos, sub stea. Pe ele se pune lipiciul.")
    pct = mica(cx, cy + 2, 21, ("Aur1", "Aur2"), "PVerso")
    for i in range(0, n, 2):
        mx, my = (pct[i][0] + pct[i + 1][0]) / 2, (pct[i][1] + pct[i + 1][1]) / 2
        dx, dy = mx - cx, my - (cy + 2)
        d = math.hypot(dx, dy)
        sageata([mx + dx / d * 9, my + dy / d * 9, mx + dx / d * 6, my + dy / d * 6, mx + dx / d * 1.5, my + dy / d * 1.5])
    # 5
    cx, cy = caseta(loc[4][0], loc[4][1], W, H, 5, "Lipește cele două jumătăți",
                    "Fă la fel a doua stea. Pune-le spate în spate: fiecare clapă se lipește sub "
                    "muchia fără clapă a celeilalte jumătăți.")
    mica(cx - 22, cy + 2, 17, ("Aur1", "Aur2"), "PVerso")
    mica(cx + 22, cy + 2, 17, ("Rosu1", "Rosu2"), "PVerso")
    sageata(arc_puncte(cx, cy + 6, 13, 215, 325))
    # 6
    cx, cy = caseta(loc[5][0], loc[5][1], W, H, 6, "Prinde ața și agață steaua",
                    "Înainte de a lipi ultimul vârf, pune între cele două jumătăți capătul unei ațe.")
    pct = mica(cx, cy + 6, 20, ("Aur1", "Aur2"))
    forma(scribus.createLine(pct[0][0], pct[0][1], pct[0][0], cy - 24), "None", "PContur", 0.8)
    forma(scribus.createEllipse(pct[0][0] - 2, cy - 28, 4, 4), "None", "PContur", 0.8)


def main():
    try:
        colturi = max(4, min(12, int(intreaba("Stea în relief", "Numărul de colțuri (4-12):", 5))))
    except ValueError:
        colturi = 5

    document(210, 297, 10)
    linii_sablon()
    culoare("Clapa", 235, 235, 235)
    culoare("Aur1", 250, 205, 70)
    culoare("Aur2", 225, 165, 30)
    culoare("Rosu1", 225, 60, 60)
    culoare("Rosu2", 180, 25, 40)
    scribus.setRedraw(False)

    R = 88.0
    r = R * (0.40 if colturi <= 6 else 0.55)
    for pagina, (c1, c2) in enumerate([("Aur1", "Aur2"), ("Rosu1", "Rosu2")]):
        if pagina:
            scribus.newPage(-1)
        text(12, 10, 186, 8, "STEA CU %d COLȚURI - jumătatea %d din 2" % (colturi, pagina + 1),
             14, "Black", 0, F_BOLD)
        stea(105, 118, colturi, R, r, c1, c2)
        legenda(10, 222)
        text(108, 220, 94, 66,
             "1. Decupează steaua pe linia roșie punctată, cu tot cu clapele gri.\n"
             "2. Apasă toate liniile de îndoire cu un pix fără pastă.\n"
             "3. Îndoaie liniile mov cu muchia în sus și pe cele albastre din "
             "centru cu muchia în jos: steaua se ridică în relief.\n"
             "4. Îndoaie clapele spre spate.\n"
             "5. Fă la fel a doua jumătate, pune-le spate în spate și lipește "
             "fiecare clapă sub muchia fără clapă a celeilalte.\n"
             "6. Prinde o ață între două vârfuri înainte de a lipi.", 8, "Black")
    pasi_stea(colturi, r / R)
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
