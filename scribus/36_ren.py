# -*- coding: utf-8 -*-
"""
36 - REN CARE STĂ ÎN PICIOARE
Face șablonul unui ren din două piese: corpul, care se îndoaie pe spinare
și stă pe cele patru picioare, și capul cu coarne, care se îndoaie în două
(ca să fie desenat pe ambele fețe) și se lipește între cele două jumătăți
ale corpului. Renul gata are aproximativ 13 cm lungime.

Ce învață elevii: piesă simetrică față de linia de îndoire, desen pe
ambele fețe prin oglindire, îmbinare prin lipire între două straturi.
Rulare: Script > Execute Script... > 36_ren.py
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

K = 1.3            # 1 unitate din desen = 1,3 mm

# jumătate de corp (o latură), în unități: x spre cap, y în jos de la spinare
CORP = [(0, 0), (-3, 9), (0, 28), (2, 60), (12, 60), (14, 34), (50, 32), (52, 60), (62, 60),
        (64, 30), (72, 14), (70, 0)]
BURTA = [(14, 34), (50, 32), (50, 26), (14, 28)]
COPITE = [[(2, 54), (12, 54), (12, 60), (2, 60)], [(52, 54), (62, 54), (62, 60), (52, 60)]]
COADA = [(0, 0), (-3, 9), (0, 14), (4, 6)]
# jumătate de cap (o față): x spre bot, y în sus negativ; muchia x = 0 este linia de îndoire
CAP = [(0, 18), (0, -30), (1, -37), (5, -35), (4, -38), (2, -52), (6, -50), (8, -58), (11, -49),
       (15, -54), (14, -44), (12, -38), (18, -36), (32, -30), (34, -24), (30, -20), (20, -18),
       (16, -8), (16, 18)]
COARNE = [(4, -38), (2, -52), (6, -50), (8, -58), (11, -49), (15, -54), (14, -44), (12, -38)]
LIPITURA = [(0, 0), (16, 0), (16, 18), (0, 18)]       # partea care intră în corp


def corp_latura(ox, oy, k, sus=False, culori=True):
    """O latură a corpului, cu spinarea pe dreapta y = oy; sus=True o desenează deasupra."""
    s = -1 if sus else 1

    def tr(p):
        return plat([(x, s * y) for (x, y) in p], ox, oy, k)
    forma(scribus.createPolygon(tr(CORP)), "Maro")
    if culori:
        forma(scribus.createPolygon(tr(BURTA)), "Crem")
        for c in COPITE:
            forma(scribus.createPolygon(tr(c)), "Inchis")
        forma(scribus.createPolygon(tr(COADA)), "Crem")
    return tr(CORP)


def corp(ox, oy, k, linii=True):
    """Corpul desfăcut: două laturi unite pe spinare. (ox, oy) = capătul din spate al spinării."""
    jos = corp_latura(ox, oy, k, False)
    sus = corp_latura(ox, oy, k, True)
    if linii:
        taiere(jos[2:] + [])                   # de la coadă, pe sub burtă, până la piept
        taiere(sus[2:] + [])
        taiere(jos[:4])
        taiere(sus[:4])
        indoire(ox, oy, ox + 70 * k, oy, True)


def cap_fata(ox, oy, k, oglindit=False):
    """O față a capului; muchia de îndoire este pe verticala x = ox."""
    s = -1 if oglindit else 1

    def tr(p):
        return plat([(s * x, y) for (x, y) in p], ox, oy, k)
    forma(scribus.createPolygon(tr(CAP)), "Maro")
    forma(scribus.createPolygon(tr(COARNE)), "Crem")
    forma(scribus.createPolygon(tr(LIPITURA)), "Clapa")
    e = tr([(17, -29)])
    forma(scribus.createEllipse(e[0] - 1.6 * k, e[1] - 1.6 * k, 3.2 * k, 3.2 * k), "Inchis")
    n = tr([(32.5, -25.5)])
    forma(scribus.createEllipse(n[0] - 3.2 * k, n[1] - 3.2 * k, 6.4 * k, 6.4 * k), "Rosu")
    return tr(CAP)


def cap(ox, oy, k, linii=True):
    """Capul desfăcut: două fețe în oglindă, unite pe muchia din spatele gâtului."""
    dr = cap_fata(ox, oy, k, False)
    st = cap_fata(ox, oy, k, True)
    if linii:
        taiere(dr[2:] + dr[:2] + dr[2:4])      # tot conturul unei fețe, fără muchia de îndoire
        taiere(st[2:] + st[:2] + st[2:4])
        indoire(ox, oy - 30 * k, ox, oy + 18 * k, True)


def pasi_ren():
    titlu_pasi("REN - cum se face, pas cu pas", 210)
    W, H = 92.0, 128.0
    loc = [(10 + c * 98, 24 + r * 132) for r in range(2) for c in range(2)]
    # 1
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Decupează corpul și capul",
                    "Taie pe liniile roșii punctate. Corpul este o singură piesă, cu două laturi; "
                    "capul la fel, cu două fețe. Liniile mov nu se taie.")
    corp(cx - 38, cy - 8, 0.5, False)
    l_indoire([cx - 38, cy - 8, cx - 3, cy - 8], True)
    cap(cx + 26, cy, 0.5, False)
    l_indoire([cx + 26, cy - 15, cx + 26, cy + 9], True)
    foarfeca(cx - 20, cy + 42)
    # 2
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Îndoaie corpul pe spinare",
                    "Îndoaie pe linia mov, cu desenul în afară. Văzut din față, corpul arată ca "
                    "litera A: spinarea sus, picioarele depărtate jos.")
    corp_latura(cx - 40, cy - 30, 0.62)
    l_indoire([cx - 40, cy - 30, cx - 40 + 70 * 0.62, cy - 30], True, 1.4)
    fx, fy = cx + 26, cy - 30
    forma(scribus.createPolyLine([fx - 11, fy + 38, fx, fy, fx + 11, fy + 38]), "None", "Maro", 3.0)
    forma(scribus.createEllipse(fx - 1.8, fy - 1.8, 3.6, 3.6), "Munte")
    text(fx - 16, fy + 40, 32, 5, "văzut din față", 7.5, "PContur", 1)
    # 3
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Îndoaie și lipește capul",
                    "Îndoaie capul pe linia mov, cu desenul în afară, și lipește cele două fețe una "
                    "de alta. Partea gri de jos rămâne nelipită deocamdată.")
    cap(cx - 20, cy + 14, 0.62, False)
    l_indoire([cx - 20, cy + 14 - 30 * 0.62, cx - 20, cy + 14 + 18 * 0.62], True, 1.4)
    sageata(arc_puncte(cx - 20, cy - 26, 13, 200, 340))
    cap_fata(cx + 18, cy + 14, 0.62)
    # 4
    cx, cy = caseta(loc[3][0], loc[3][1], W, H, 4, "Lipește capul în corp",
                    "Pune lipici pe partea gri a gâtului și bag-o între cele două laturi ale corpului, "
                    "în față, sub spinare. Strânge până se usucă.")
    k = 0.62
    ox, oy = cx - 34, cy + 4
    cap_fata(ox + 56 * k, oy, k)
    corp_latura(ox, oy, k)
    sageata([ox + 64 * k + 14, oy - 46 * k, ox + 64 * k + 14, oy - 26 * k])
    forma(scribus.createLine(ox - 6, oy + 60 * k, ox + 76 * k, oy + 60 * k), "None", "PContur", 0.6)


def main():
    document(210, 297, 8)
    linii_sablon()
    culori_pasi()
    culoare("Clapa", 225, 225, 225)
    culoare("Maro", 150, 95, 50)
    culoare("Crem", 235, 215, 180)
    culoare("Inchis", 50, 30, 20)
    culoare("Rosu", 215, 30, 40)
    scribus.setRedraw(False)

    text(10, 8, 190, 8, "REN CARE STĂ ÎN PICIOARE", 14, "Black", 0, F_BOLD)
    text(10, 17, 190, 5, "Stânga: corpul (se îndoaie pe spinare). Dreapta: capul (se îndoaie în două).", 8, "Black")
    corp(13, 110, K)
    cap(155, 92, K)
    text(131, 122, 48, 5, "partea gri intră în corp", 7, "Black", 1)
    legenda(10, 200)
    text(10, 222, 190, 40,
         "1. Decupează cele două piese pe liniile roșii punctate.\n"
         "2. Îndoaie corpul pe linia mov (spinarea), cu desenul în afară.\n"
         "3. Îndoaie capul pe linia mov și lipește cele două fețe, fără partea gri.\n"
         "4. Lipește partea gri a gâtului între cele două laturi ale corpului, în față.\n"
         "5. Depărtează puțin picioarele, ca renul să stea singur.", 8, "Black")

    pasi_ren()
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
