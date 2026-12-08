# -*- coding: utf-8 -*-
"""
33 - AVION DE HÂRTIE (SĂGEATA CLASICĂ)
Face o foaie A4 cu liniile de îndoire ale avionului clasic „săgeată”,
numerotate în ordinea îndoirii. Nu se taie nimic: se îndoaie toată foaia.
Pagina 2 este decorul pentru spatele foii (aripile avionului), pentru
tipărire față-verso. Pagina 3 are desenele pas cu pas.

Ce învață elevii: bisectoarea unui unghi prin îndoire (45°, 22,5°, 11,25°),
simetria față de o axă, tipărirea față-verso.
Rulare: Script > Execute Script... > 33_avion.py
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

L, H = 210.0, 297.0
NAS = (L / 2, 0.0)
Y3 = (L / 2) / math.tan(math.radians(22.5))        # unde ajunge linia 3 pe marginea foii
X4 = L / 2 - H * math.tan(math.radians(11.25))     # unde ajunge linia 4 pe marginea de jos
Y3C = (L / 2) * math.tan(math.radians(22.5))       # linia 3 pe colțul îndoit


def sablon():
    """Pagina 1: liniile de îndoire, cu fața în sus."""
    linie([L / 2, 0, L / 2, H], "Vale", 1.8)
    numar_linie(L / 2, 150, 1)
    for s in (-1, 1):
        def x(v):
            return L / 2 + s * (L / 2 - v)
        linie([L / 2, 0, x(0), L / 2], "Vale", 1.4)                 # linia 2
        numar_linie((L / 2 + x(0)) / 2, L / 4, 2)
        linie([L / 2, 0, x(0), Y3], "Vale", 1.0)                    # linia 3
        linie([L / 2, 0, x(0), Y3C], "Vale", 1.0)
        numar_linie(L / 2 + s * 62, 62 / math.tan(math.radians(22.5)), 3)
        linie([L / 2, 0, x(X4), H], "Munte", 1.0)                   # linia 4
        numar_linie(L / 2 + s * 40, 40 / math.tan(math.radians(11.25)), 4, "Munte")
    text(70, 222, 70, 8, "AVION", 16, "PNumar", 1, F_BOLD)
    text(63, 232, 84, 60,
         "1. Îndoaie foaia în două pe linia 1, apoi desfă.\n"
         "2. Îndoaie cele două colțuri de sus la linia 1 (liniile 2).\n"
         "3. Îndoaie încă o dată marginile oblice la linia 1 (liniile 3).\n"
         "4. Îndoaie avionul în două pe linia 1, cu îndoiturile înăuntru.\n"
         "5. Îndoaie fiecare aripă în afară, pe linia 4 (mov).", 7, "Black")


def decor():
    """Pagina 2: spatele foii, adică partea de deasupra a aripilor."""
    scribus.newPage(-1)
    for s in (-1, 1):
        def p(x, y):
            return [L / 2 + s * (L / 2 - x), y]
        forma(scribus.createPolygon(p(L / 2, 0) + p(X4, H) + p(0, H) + p(0, Y3)), "Cer")       # aripa
        forma(scribus.createPolygon(p(L / 2, 0) + p(0, Y3) + p(0, Y3 + 16) + p(12, H) + p(26, H)), "Rosu")
        forma(scribus.createPolygon(p(L / 2, 0) + p(L / 2, H) + p(X4, H)), "PNumar")            # fuzelajul
        for y in range(120, 281, 20):                                                          # hublourile
            xh = L / 2 - (L / 2 - X4) * y / H * 0.5
            c = p(xh, y)
            forma(scribus.createEllipse(c[0] - 3, c[1] - 3, 6, 6), "Galben")
        for (xs, ys) in ((30, 285), (22, 268), (38, 262), (16, 250)):                          # fulgi
            c = p(xs, ys)
            forma(scribus.createEllipse(c[0] - 1.2, c[1] - 1.2, 2.4, 2.4), "PAlb")
    text(75, 288, 60, 5, "decor pentru spatele foii", 6, "PAlb", 1)


def pasi_avion():
    titlu_pasi("AVION DE HÂRTIE - cum se face, pas cu pas", 210)
    W, Hc = 92.0, 84.0
    loc = [(10 + c * 98, 24 + r * 88) for r in range(3) for c in range(2)]
    k = 0.165
    foaie = [(0, 0), (L, 0), (L, H), (0, H)]
    dupa2 = [NAS, (L, L / 2), (L, H), (0, H), (0, L / 2)]
    dupa3 = [NAS, (L, Y3), (L, H), (0, H), (0, Y3)]

    # 1
    cx, cy = caseta(loc[0][0], loc[0][1], W, Hc, 1, "Îndoaie în două și desfă",
                    "Așază foaia cu liniile în sus. Îndoaie-o în lung, pe linia 1, apasă bine muchia "
                    "și desfă.")
    ox, oy = cx - L * k / 2, cy - H * k / 2
    hartie(plat(foaie, ox, oy, k))
    l_indoire(plat([(L / 2, 0), (L / 2, H)], ox, oy, k), False, 1.4)
    sageata(arc_puncte(cx, cy - 6, 15, 200, 340))
    # 2
    cx, cy = caseta(loc[1][0], loc[1][1], W, Hc, 2, "Colțurile de sus la mijloc",
                    "Îndoaie colțul din stânga și pe cel din dreapta până la linia 1, pe liniile 2. "
                    "Se formează un vârf.")
    ox, oy = cx - L * k / 2, cy - H * k / 2
    hartie(plat(foaie, ox, oy, k))
    l_indoire(plat([(L / 2, 0), (L / 2, H)], ox, oy, k), False, 0.6)
    for s in (-1, 1):
        l_indoire(plat([NAS, (L / 2 + s * L / 2, L / 2)], ox, oy, k), False, 1.3)
        sageata(plat([(L / 2 + s * 98, 6), (L / 2 + s * 12, 92)], ox, oy, k))
    # 3
    cx, cy = caseta(loc[2][0], loc[2][1], W, Hc, 3, "Marginile oblice la mijloc",
                    "Îndoaie încă o dată: marginea oblică din stânga și cea din dreapta vin la linia 1, "
                    "pe liniile 3. Vârful devine ascuțit.")
    ox, oy = cx - L * k / 2, cy - H * k / 2
    hartie(plat(dupa2, ox, oy, k))
    for s in (-1, 1):
        hartie(plat([NAS, (L / 2 + s * L / 2, L / 2), (L / 2, L / 2)], ox, oy, k), "PVerso", 0.4)
    for s in (-1, 1):
        l_indoire(plat([NAS, (L / 2 + s * L / 2, Y3)], ox, oy, k), False, 1.2)
        sageata(plat([(L / 2 + s * 92, 118), (L / 2 + s * 14, 150)], ox, oy, k))
    # 4
    cx, cy = caseta(loc[3][0], loc[3][1], W, Hc, 4, "Îndoaie avionul în două",
                    "Îndoaie pe linia 1, jumătatea stângă peste cea dreaptă. Îndoiturile de până acum "
                    "rămân înăuntru.")
    ox, oy = cx - L * k / 2, cy - H * k / 2
    hartie(plat(dupa3, ox, oy, k))
    for s in (-1, 1):
        hartie(plat([NAS, (L / 2 + s * L / 2, Y3), (L / 2, Y3 * 1.0)], ox, oy, k), "PVerso", 0.4)
    l_indoire(plat([(L / 2, 0), (L / 2, H)], ox, oy, k), False, 1.6)
    sageata(arc_puncte(cx, cy + 10, 13, 200, 340))
    # 5
    cx, cy = caseta(loc[4][0], loc[4][1], W, Hc, 5, "Îndoaie aripile",
                    "Îndoaie aripa de deasupra în afară, pe linia 4 (mov), până la muchia din stânga. "
                    "Întoarce avionul și fă la fel cu cealaltă aripă.")
    jum = [NAS, (L, Y3), (L, H), (L / 2, H)]
    ox, oy = cx - L * 0.75 * k, cy - H * k / 2
    hartie(plat(jum, ox, oy, k))
    l_indoire(plat([NAS, (L - X4, H)], ox, oy, k), True, 1.3)
    sageata(plat([(L - 22, 250), (L - 52, 225), (L / 2 + 16, 245)], ox, oy, k))
    # 6
    cx, cy = caseta(loc[5][0], loc[5][1], W, Hc, 6, "Ridică aripile și lansează",
                    "Ridică aripile la orizontală. Ține avionul de dedesubt, aproape de vârf, și "
                    "aruncă-l ușor, drept înainte.")
    ox, oy = cx - L * k / 2, cy - H * k / 2
    u = math.radians(11.25)
    for s in (-1, 1):
        aripa = []
        for (x, y) in [NAS, (X4, H), (0, H), (0, Y3)]:
            dx, dy = x - NAS[0], y
            xr = dx * math.cos(u) - dy * math.sin(u)
            yr = dx * math.sin(u) + dy * math.cos(u)
            aripa.append((L / 2 - s * xr, yr))
        hartie(plat(aripa, ox, oy, k), "Cer")
    forma(scribus.createLine(cx, oy, cx, oy + H * k / math.cos(u)), "None", "PContur", 1.0)
    sageata([cx + 26, cy + 4, cx + 26, cy - 22])


def main():
    document(L, H, 0)
    linii_sablon()
    culori_pasi()
    culoare("Cer", 170, 215, 245)
    culoare("Rosu", 205, 35, 45)
    culoare("Galben", 250, 205, 70)
    scribus.setRedraw(False)
    sablon()
    decor()
    pasi_avion()
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
