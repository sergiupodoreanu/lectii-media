# -*- coding: utf-8 -*-
"""
37 - GHIRLANDĂ DE BRAZI ȘI DE OAMENI DE ZĂPADĂ
Face două benzi pe o foaie A4: una cu patru brazi, una cu patru oameni de
zăpadă. Fiecare bandă se îndoaie în armonică (8 părți), se taie conturul
o singură dată, prin toate straturile, și la desfacere iese un șir de
figuri care se țin una de alta. Mai multe benzi se pot lipi cap la cap.

Ce învață elevii: simetria față de o axă, repetarea unui modul, de ce
figurile rămân legate (locul unde nu se taie).
Rulare: Script > Execute Script... > 37_ghirlanda.py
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

PARTI = 8
P = 297.0 / PARTI           # lățimea unei părți
S = 88.0                    # înălțimea benzii


def jumatate_brad():
    """Jumătate de brad: u = distanța de la axă (0..P), y de sus în jos."""
    return [(0, 6), (11, 24), (6, 24), (20, 44), (12, 44), (P, 64), (P, 76), (5, 76), (5, 86), (0, 86)]


def jumatate_om():
    """Jumătate de om de zăpadă, cu brațul întins până la margine."""
    pct = [(0, 5), (6, 5), (6, 14), (9, 14), (9, 17)]
    for a in range(40, 141, 20):                      # capul: centru (0, 26), raza 10
        pct.append((10 * math.sin(math.radians(a)), 26 - 10 * math.cos(math.radians(a))))
    for a in range(25, 56, 15):                       # corpul: centru (0, 60), raza 24
        pct.append((24 * math.sin(math.radians(a)), 60 - 24 * math.cos(math.radians(a))))
    pct += [(P, 44), (P, 54)]                         # brațul: aici figurile rămân legate
    for a in range(85, 161, 15):
        pct.append((24 * math.sin(math.radians(a)), 60 - 24 * math.cos(math.radians(a))))
    pct += [(8, 86), (0, 86)]
    return pct


def figura(jum, ax, y0, k=1.0):
    """Conturul întreg al unei figuri cu axa pe x = ax."""
    dr = [(ax + k * u, y0 + k * y) for (u, y) in jum]
    st = [(ax - k * u, y0 + k * y) for (u, y) in reversed(jum)]
    return dr + st


def banda(y0, jum, col, decor, titlu):
    forma(scribus.createRect(0, y0, 297, S), "Rest")
    for i in range(PARTI // 2):
        ax = (2 * i + 1) * P
        forma(scribus.createPolygon(plat(figura(jum, ax, y0))), col)
        decor(ax, y0)
    for i in range(PARTI // 2):
        ax = (2 * i + 1) * P
        for s in (1, -1):                              # conturul se taie, fără locul de legătură
            pct = [(ax + s * u, y0 + y) for (u, y) in jum]
            leg = [n for n, (u, y) in enumerate(jum) if abs(u - P) < 0.01]
            taiere(plat(pct[:leg[0] + 1]))
            taiere(plat(pct[leg[-1]:]))
    taiere([0, y0, 297, y0, 297, y0 + S, 0, y0 + S], True)
    for i in range(1, PARTI):
        indoire(i * P, y0, i * P, y0 + S, i % 2 == 1)
        numar_linie(i * P, y0 + 4, i, "Munte" if i % 2 == 1 else "Vale")
    for i in range(0, PARTI + 1, 2):                   # locurile de legătură
        leg = [y for (u, y) in jum if abs(u - P) < 0.01]
        forma(scribus.createRect(i * P - 1.2, y0 + leg[0], 2.4, leg[-1] - leg[0]), "PSageata")
    text(6, y0 + S + 1.2, 285, 5, titlu, 7, "Black", 0, F_BOLD)


def decor_brad(ax, y0):
    random.seed(int(ax))
    for (u, y) in ((0, 30), (-6, 40), (7, 52), (-12, 60), (3, 66), (16, 68), (-22, 70)):
        forma(scribus.createEllipse(ax + u - 1.8, y0 + y - 1.8, 3.6, 3.6),
              random.choice(["Rosu", "Galben", "PAlb"]))
    forma(scribus.createPolygon([ax - 5, y0 + 76, ax + 5, y0 + 76, ax + 5, y0 + 86, ax - 5, y0 + 86]), "Maro")


def decor_om(ax, y0):
    forma(scribus.createPolygon([ax - 9, y0 + 5, ax + 9, y0 + 5, ax + 9, y0 + 17, ax - 9, y0 + 17]), "PNumar")
    forma(scribus.createRect(ax - 6, y0 + 11, 12, 3), "Rosu")
    for u in (-4, 4):
        forma(scribus.createEllipse(ax + u - 1.2, y0 + 23, 2.4, 2.4), "PNumar")
    forma(scribus.createPolygon([ax, y0 + 27, ax, y0 + 30, ax + 7, y0 + 29]), "Portocaliu")
    for y in (48, 58, 68):
        forma(scribus.createEllipse(ax - 1.6, y0 + y, 3.2, 3.2), "PNumar")


def pasi_ghirlanda():
    titlu_pasi("GHIRLANDĂ - cum se face, pas cu pas", 297)
    W, H = 136.0, 88.0
    loc = [(10 + c * 141, 24 + r * 91) for r in range(2) for c in range(2)]
    jum = jumatate_brad()
    # 1
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Taie banda",
                    "Taie banda întreagă pe dreptunghiul roșu punctat. Figurile nu se taie încă.")
    k = 0.4
    ox, oy = cx - 297 * k / 2, cy - S * k / 2
    forma(scribus.createRect(ox, oy, 297 * k, S * k), "Rest")
    for i in range(4):
        forma(scribus.createPolygon(plat(figura(jum, ox + (2 * i + 1) * P * k, oy, k))), "Verde")
    l_taiere([ox, oy, ox + 297 * k, oy, ox + 297 * k, oy + S * k, ox, oy + S * k], True)
    foarfeca(ox + 2, oy + S * k + 4)
    # 2
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Îndoaie în armonică",
                    "Îndoaie pe cele 7 linii, pe rând: una cu muchia în sus (mov), următoarea cu "
                    "muchia în jos (albastru). Vedere de sus:")
    zig = []
    for i in range(PARTI + 1):
        zig += [cx - 48 + i * 12, cy + (8 if i % 2 == 0 else -8)]
    forma(scribus.createPolyLine(zig), "None", "Verde", 2.4)
    for i in range(1, PARTI):
        x, y = cx - 48 + i * 12, cy + (8 if i % 2 == 0 else -8)
        forma(scribus.createEllipse(x - 1.8, y - 1.8, 3.6, 3.6), "Munte" if i % 2 == 1 else "Vale")
        text(x - 3, y + (4 if i % 2 == 0 else -9), 6, 5, str(i), 7.5, "PContur", 1)
    sageata([cx - 60, cy, cx - 52, cy])
    sageata([cx + 62, cy, cx + 54, cy])
    # 3
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Taie conturul, dar nu și legătura",
                    "Ține pachetul strâns și taie conturul prin toate straturile. La semnul portocaliu "
                    "NU se taie: acolo figurile rămân legate între ele.")
    k = 0.58
    ox, oy = cx - P * k / 2, cy - S * k / 2
    forma(scribus.createRect(ox, oy, P * k, S * k), "Rest", "PContur", 0.5)
    pct = [(ox + P * k - k * u, oy + k * y) for (u, y) in jum]
    forma(scribus.createPolygon(plat(pct + [(ox + P * k, oy + 86 * k), (ox + P * k, oy + 6 * k)])), "Verde")
    leg = [n for n, (u, y) in enumerate(jum) if abs(u - P) < 0.01]
    l_taiere(plat(pct[:leg[0] + 1]))
    l_taiere(plat(pct[leg[-1]:]))
    forma(scribus.createRect(ox - 1.2, oy + jum[leg[0]][1] * k, 2.4, (jum[leg[-1]][1] - jum[leg[0]][1]) * k),
          "PSageata")
    sageata([ox - 22, oy + 70 * k, ox - 4, oy + 70 * k])
    text(ox - 46, oy + 70 * k - 9, 40, 5, "aici nu se taie", 7.5, "PSageata", 2, F_BOLD)
    text(ox + P * k + 3, oy + 40 * k, 34, 10, "muchia îndoită\n(axa bradului)", 7, "PContur", 0)
    foarfeca(ox + 6, oy + 14 * k)
    # 4
    cx, cy = caseta(loc[3][0], loc[3][1], W, H, 4, "Desfă ghirlanda",
                    "Desfă cu grijă: ies patru figuri care se țin una de alta. Lipește mai multe "
                    "benzi cap la cap pentru o ghirlandă lungă.")
    k = 0.4
    ox, oy = cx - 297 * k / 2, cy - S * k / 2
    for i in range(4):
        hartie(plat(figura(jum, ox + (2 * i + 1) * P * k, oy, k)), "Verde", 0.4)


def main():
    document(297, 210, 0)
    linii_sablon()
    culori_pasi()
    culoare("Rest", 228, 228, 228)
    culoare("Verde", 30, 130, 70)
    culoare("Zapada", 250, 252, 255)
    culoare("Rosu", 215, 30, 40)
    culoare("Galben", 250, 205, 70)
    culoare("Maro", 120, 75, 40)
    culoare("Portocaliu", 245, 140, 30)
    scribus.setRedraw(False)

    text(6, 4, 285, 7, "GHIRLANDĂ - se taie numai liniile roșii punctate; semnul portocaliu = aici figurile "
         "rămân legate, nu se taie", 9, "Black", 0, F_BOLD)
    banda(13, jumatate_brad(), "Verde", decor_brad,
          "brazi: îndoaie în armonică pe liniile 1-7, apoi taie conturul")
    banda(13 + S + 7, jumatate_om(), "Zapada", decor_om,
          "oameni de zăpadă: îndoaie în armonică pe liniile 1-7, apoi taie conturul")

    pasi_ghirlanda()
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
