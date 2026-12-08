# -*- coding: utf-8 -*-
"""
32 - FIGURINE DE IARNĂ PE CON
Face desfășuratele a trei figurine care stau singure în picioare:
Moș Crăciun, om de zăpadă și pinguin. Fiecare este un semicerc cu raza de
130 mm, care se răsucește într-un con înalt de aproximativ 11 cm. Desenul
este construit direct pe desfășurată, din benzi circulare și buline.

Ce învață elevii: desfășurata conului, coordonate polare (unghi și
distanță de la vârf), construcția unui personaj din forme simple.
Rulare: Script > Execute Script... > 32_figurine_con.py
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

R = 130.0          # raza semicercului
J = 90.0           # jumătate din deschiderea sectorului


def mos_craciun():
    banda(0, R, -J, J, "Rosu")
    banda(36, 46, -J, J, "Alb")                    # blana căciulii
    banda(46, 62, -32, 32, "Piele")                # fața
    banda(62, 86, -36, 36, "Alb")                  # barba
    for a in range(-32, 33, 8):
        bulina(a, 86, 6.5, "Alb")
    for a in (-7, 7):
        bulina(a, 63, 5.5, "Alb")                  # mustața
    for a in (-11, 11):
        bulina(a, 53, 2.2, "Negru")                # ochii
    bulina(0, 59, 3.2, "Nas")
    banda(104, 113, -J, J, "Negru")                # cureaua
    banda(102, 115, -5.5, 5.5, "Galben")           # catarama
    banda(105.5, 111.5, -3, 3, "Negru")
    banda(122, R, -J, J, "Alb")                    # blana de jos
    return "MOȘ CRĂCIUN", "Lipește în vârf un ghemotoc de vată."


def om_de_zapada():
    banda(0, R, -J, J, "Zapada")
    banda(0, 40, -J, J, "Negru")                   # pălăria
    banda(30, 38, -J, J, "Rosu")                   # panglica pălăriei
    banda(40, 45, -J, J, "Gri")                    # borul
    for a in (-10, 10):
        bulina(a, 57, 2.6, "Negru")
    forma(scribus.createPolygon(pc(-2, 63) + pc(-2, 70) + pc(15, 67)), "Portocaliu")   # nasul
    for a in range(-12, 13, 6):                    # gura
        bulina(a, 79 - 4.0 * (a / 12.0) ** 2, 1.3, "Negru")
    banda(88, 98, -J, J, "Rosu")                   # fularul
    banda(98, 118, 18, 28, "Rosu")
    for r in (108, 119):
        bulina(0, r, 3.0, "Negru")                 # nasturii
    return "OM DE ZĂPADĂ", "Fularul se poate dubla cu o fâșie de hârtie creponată."


def pinguin():
    banda(0, R, -J, J, "Negru")
    banda(0, 26, -J, J, "Rosu")                    # căciula
    banda(26, 33, -J, J, "Alb")
    banda(44, R, -30, 30, "Alb")                   # fața și burta
    for a in (-12, 12):
        bulina(a, 49, 8.0, "Alb")                  # conturul rotunjit al feței
    for a in (-11, 11):
        bulina(a, 52, 2.6, "Negru")
    forma(scribus.createPolygon(pc(-7, 59) + pc(7, 59) + pc(0, 71)), "Portocaliu")     # ciocul
    banda(80, 88, -J, J, "Rosu")                   # fularul
    for (a1, a2) in ((-22, -7), (7, 22)):
        banda(121, R, a1, a2, "Portocaliu")        # labele
    return "PINGUIN", "Aripile: două ovale negre lipite pe laturi."


def pasi_figurina():
    """Pagina cu desenele pas cu pas."""
    titlu_pasi("FIGURINE PE CON - cum se fac, pas cu pas", 297)
    W, H = 90.0, 120.0
    loc = [(10 + c * 93.5, 26) for c in range(3)]
    # 1
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Decupează semicercul",
                    "Taie pe linia roșie punctată, cu tot cu clapa gri de pe marginea dreaptă de sus.")
    p = mini_sector(cx, cy - 16, 36, 180)
    hartie(p, "Rosu")
    hartie([cx + 6, cy - 16, cx + 32, cy - 16, cx + 29, cy - 20, cx + 9, cy - 20], "PGri")
    l_taiere(p[2:] + [cx, cy - 16, cx + 6, cy - 16, cx + 9, cy - 20, cx + 29, cy - 20,
                      cx + 32, cy - 16, cx + 36, cy - 16])
    l_indoire([cx + 6, cy - 16, cx + 32, cy - 16])
    foarfeca(cx - 26, cy + 20)
    # 2
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Răsucește în con și lipește",
                    "Adu cele două margini drepte una peste alta, cu desenul în afară. Îndoaie clapa "
                    "gri pe linia albastră și lipește-o pe dinăuntru.")
    hartie(mini_sector(cx, cy - 34, 26, 180), "Rosu")
    sageata(arc_puncte(cx - 14, cy - 32, 12, 170, 100))
    sageata(arc_puncte(cx + 14, cy - 32, 12, 10, 80))
    sageata([cx, cy - 4, cx, cy + 4])
    con_desen(cx, cy + 40, 15, 30, "Rosu")
    forma(scribus.createLine(cx, cy + 10, cx + 3, cy + 42), "None", "PContur", 0.5)
    # 3
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Figurina stă în picioare",
                    "Conul stă singur pe masă. Fața figurinei este în partea opusă lipiturii.")
    con_desen(cx, cy + 32, 28, 56, "Rosu")
    for s in (-1, 1):
        forma(scribus.createEllipse(cx + s * 5 - 1.4, cy - 1.4, 2.8, 2.8), "Negru")
    forma(scribus.createEllipse(cx - 2, cy + 4, 4, 4), "Nas")


def main():
    care = intreaba("Figurine pe con", "Ce figurină: 1 = Moș Crăciun, 2 = om de zăpadă, "
                    "3 = pinguin, 0 = toate:", 0).strip()
    figurine = [mos_craciun, om_de_zapada, pinguin]
    if care in ("1", "2", "3"):
        figurine = [figurine[int(care) - 1]]

    document(297, 210, 8)
    linii_sablon()
    culoare("Clapa", 235, 235, 235)
    culoare("Alb", 255, 255, 255)
    culoare("Negru", 25, 25, 30)
    culoare("Gri", 70, 70, 75)
    culoare("Rosu", 205, 35, 45)
    culoare("Piele", 250, 215, 185)
    culoare("Nas", 235, 120, 120)
    culoare("Galben", 245, 195, 50)
    culoare("Portocaliu", 245, 140, 30)
    culoare("Zapada", 244, 248, 252)
    scribus.setRedraw(False)

    for nr, figurina in enumerate(figurine):
        if nr:
            scribus.newPage(-1)
        nume, sfat = figurina()
        linii_con(R, 2 * J, puncte_con(R, 2 * J))
        text(10, 8, 150, 8, "FIGURINĂ PE CON - %s" % nume, 14, "Black", 0, F_BOLD)
        legenda(10, 184, False)
        text(128, 182, 160, 20,
             "1. Decupează semicercul pe linia roșie punctată, cu tot cu clapa gri.   2. Răsucește-l în con, cu "
             "desenul în afară, și lipește clapa pe dinăuntru.   3. %s" % sfat, 8, "Black")

    pasi_figurina()
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
