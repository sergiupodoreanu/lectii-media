# -*- coding: utf-8 -*-
"""
34 - SANIA LUI MOȘ CRĂCIUN
Face șablonul unei sănii din trei piese: două laturi cu tălpi (în oglindă)
și o bandă care formează spătarul, podeaua și partea din față. Banda se
îndoaie în formă de U și se lipește cu clapele între cele două laturi.
Sania gata are aproximativ 15 cm lungime și se poate umple cu bomboane.

Ce învață elevii: piese în oglindă, clape de lipire, legătura dintre
conturul unei laturi și lungimea benzii care o urmează.
Rulare: Script > Execute Script... > 34_sania_lui_mos_craciun.py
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

K = 1.3                       # scara: 1 unitate din desen = 1,3 mm
SPATAR, PODEA, FATA = 45.0, 80.0, 30.0       # bucățile benzii, în unități
LATIME = 46.0                 # lățimea saniei, în unități

# conturul unei laturi (corp + picioare + talpă), în unități; x spre față, y în jos
CONTUR = [(4, 2), (12, 0), (16, 6), (18, 30), (40, 36), (70, 32), (88, 16), (100, 8), (108, 12),
          (106, 22), (98, 30), (96, 56), (80, 56), (80, 66), (98, 66), (110, 60), (115, 50),
          (119, 51), (113, 63), (100, 70), (-2, 70), (-2, 66), (20, 66), (20, 56), (6, 56), (2, 30)]
GOL = [(26, 56), (74, 56), (74, 66), (26, 66)]            # golul dintre picioare
CORP = CONTUR[:12] + [(6, 56), (2, 30)]
# linia pe care se lipește banda: spătar, podea, față
LIPIRE = [(10, 5), (10, 50), (90, 50), (90, 20)]


def latura(ox, oy, k, oglindit=False, linii=True, ghid=True):
    """Desenează o latură a saniei cu colțul de referință în (ox, oy)."""
    def tr(puncte):
        return plat([((117 - x) if oglindit else x, y) for (x, y) in puncte], ox, oy, k)
    forma(scribus.createPolygon(tr(CONTUR)), "Auriu")
    forma(scribus.createPolygon(tr(CORP)), "Rosu")
    forma(scribus.createPolygon(tr([(8, 8), (12, 6), (14, 30), (40, 40), (70, 36), (90, 20), (100, 12),
                                    (104, 14), (94, 30), (92, 52), (10, 52)])), "Rosu2")
    forma(scribus.createPolygon(tr(GOL)), "PAlb")
    for (x, y) in ((30, 46), (50, 47), (70, 45)):
        c = tr([(x, y)])
        forma(scribus.createEllipse(c[0] - 2.2 * k, c[1] - 2.2 * k, 4.4 * k, 4.4 * k), "Auriu")
    if ghid:
        g = forma(scribus.createPolyLine(tr(LIPIRE)), "None", "PAlb", 0.6)
        scribus.setLineStyle(scribus.LINE_DASH, g)
    if linii:
        taiere(tr(CONTUR), True)
        taiere(tr(GOL), True)


def banda(ox, oy, k, linii=True):
    """Banda spătar-podea-față, cu clape pe ambele margini; pornește din (ox, oy)."""
    w = LATIME * k
    y = oy
    centru = (ox + w / 2, oy + (SPATAR + PODEA + FATA) * k / 2)
    contur_st, contur_dr = [], []
    for nume, lung, col in (("SPĂTAR", SPATAR, "Rosu"), ("PODEA", PODEA, "Auriu"), ("FAȚĂ", FATA, "Rosu")):
        h = lung * k
        forma(scribus.createRect(ox, y, w, h), col)
        st = clapa_lipire((ox, y), (ox, y + h), centru, 7 * k / 1.3)
        dr = clapa_lipire((ox + w, y), (ox + w, y + h), centru, 7 * k / 1.3)
        forma(scribus.createPolygon(st), "Clapa")
        forma(scribus.createPolygon(dr), "Clapa")
        contur_st += st
        contur_dr += dr
        if linii:
            indoire(ox, y, ox, y + h)
            indoire(ox + w, y, ox + w, y + h)
            if nume != "SPĂTAR":
                indoire(ox, y, ox + w, y)
            text(ox, y + h / 2 - 3, w, 6, nume, 10, "PAlb" if col == "Rosu" else "PNumar", 1, F_BOLD)
        y += h
    if linii:
        taiere(contur_st)
        taiere(contur_dr)
        taiere([ox, oy, ox + w, oy])
        taiere([ox, y, ox + w, y])


def pasi_sanie():
    titlu_pasi("SANIA LUI MOȘ CRĂCIUN - cum se face, pas cu pas", 210)
    W, H = 92.0, 128.0
    loc = [(10 + c * 98, 24 + r * 132) for r in range(2) for c in range(2)]
    # 1
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Decupează cele trei piese",
                    "Taie pe liniile roșii punctate: două laturi (cu golul dintre picioare) și banda, "
                    "cu tot cu clapele gri.")
    latura(cx - 36, cy - 44, 0.6, False, False, False)
    l_taiere(plat(CONTUR, cx - 36, cy - 44, 0.6), True)
    l_taiere(plat(GOL, cx - 36, cy - 44, 0.6), True)
    banda(cx + 8, cy + 6, 0.28, False)
    foarfeca(cx - 22, cy + 24)
    # 2
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Îndoaie banda în formă de U",
                    "Îndoaie toate clapele gri în sus. Apoi ridică spătarul și partea din față, pe cele "
                    "două linii albastre de pe lățime. Vedere din lateral:")
    ox, oy = cx - 26, cy + 22
    forma(scribus.createPolyLine([ox, oy - SPATAR * 0.6, ox, oy, ox + PODEA * 0.6, oy,
                                  ox + PODEA * 0.6, oy - FATA * 0.6]), "None", "Rosu", 3.0)
    text(ox - 20, oy - 22, 18, 5, "spătar", 7.5, "PContur", 2)
    text(ox, oy + 2, PODEA * 0.6, 5, "podea", 7.5, "PContur", 1)
    text(ox + PODEA * 0.6 + 2, oy - 12, 14, 5, "față", 7.5, "PContur", 0)
    sageata(arc_puncte(ox - 2, oy - 4, 12, 170, 250))
    sageata(arc_puncte(ox + PODEA * 0.6 + 2, oy - 4, 12, 10, -70))
    # 3
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Lipește banda pe prima latură",
                    "Pune lipici pe clapele dintr-o parte și lipește banda pe spatele unei laturi, "
                    "pe linia albă întreruptă: spătarul în spate, podeaua jos, fața în față.")
    latura(cx - 38, cy - 22, 0.65, False, False, False)
    forma(scribus.createPolyLine(plat(LIPIRE, cx - 38, cy - 22, 0.65)), "None", "PSageata", 2.4)
    # 4
    cx, cy = caseta(loc[3][0], loc[3][1], W, H, 4, "Lipește a doua latură",
                    "Lipește a doua latură pe clapele rămase, exact în dreptul primei. Tălpile "
                    "trebuie să stea amândouă pe masă.")
    forma(scribus.createPolygon(plat(CONTUR, cx - 32, cy - 28, 0.65)), "PVerso", "PContur", 0.5)
    latura(cx - 40, cy - 20, 0.65, False, False, False)
    forma(scribus.createPolygon(plat(CONTUR, cx - 40, cy - 20, 0.65)), "None", "PContur", 0.5)


def main():
    document(210, 297, 8)
    linii_sablon()
    culori_pasi()
    culoare("Clapa", 235, 235, 235)
    culoare("Rosu", 200, 30, 40)
    culoare("Rosu2", 225, 60, 60)
    culoare("Auriu", 235, 185, 60)
    scribus.setRedraw(False)

    text(12, 8, 186, 8, "SANIA LUI MOȘ CRĂCIUN - cele două laturi", 14, "Black", 0, F_BOLD)
    latura(28, 24, K, False)
    latura(28, 132, K, True)
    text(12, 232, 186, 12, "Linia albă întreruptă arată unde vine lipită banda (pe spatele laturii). "
         "Latura de jos este în oglindă, ca desenul să rămână în afară pe amândouă părțile.", 8, "Black")
    legenda(12, 250, False)

    scribus.newPage(-1)
    text(12, 8, 186, 8, "SANIA LUI MOȘ CRĂCIUN - banda (spătar, podea, față)", 14, "Black", 0, F_BOLD)
    banda(60, 26, K)
    text(138, 30, 62, 60, "Clapele gri de pe margini se îndoaie toate în aceeași parte, în sus. "
         "Liniile albastre dintre spătar, podea și față se îndoaie tot în sus, ca banda să "
         "ia forma literei U.", 8, "Black")
    legenda(12, 262, False)

    pasi_sanie()
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
