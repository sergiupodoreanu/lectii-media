# -*- coding: utf-8 -*-
"""
35 - CĂSUȚĂ DE IARNĂ
Face șablonul unei căsuțe: o bandă cu cei patru pereți (doi cu fronton) și
un acoperiș separat, cu zăpadă. Dimensiunile se cer la rulare. Căsuța nu
are podea, așa că se poate pune peste o lumânare cu LED.

Ce învață elevii: desfășurata unei prisme cu acoperiș în două ape,
calculul lungimii pantei, clape de lipire.
Rulare: Script > Execute Script... > 35_casuta_de_iarna.py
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


def numar(mesaj, implicit, minim, maxim):
    try:
        return max(minim, min(maxim, float(intreaba("Căsuță de iarnă", mesaj, implicit).replace(",", "."))))
    except ValueError:
        return float(implicit)


def pereti(x0, yb, k, w, d, h, g, linii=True):
    """Banda cu pereții: clapă | lateral | față | lateral | spate. (x0, yb) = colțul din stânga-jos."""
    c = 8.0 * k
    xs = [x0 + c]
    for lat in (d, w, d, w):
        xs.append(xs[-1] + lat * k)
    yt, yp = yb - h * k, yb - (h + g) * k
    nume = ("Zid2", "Zid", "Zid2", "Zid")
    for i in range(4):
        forma(scribus.createRect(xs[i], yt, xs[i + 1] - xs[i], h * k), nume[i])
    contur = [xs[0], yb, xs[4], yb, xs[4], yt, xs[3], yt]
    indoiri = []
    for i in (2, 0):                               # pereții laterali, cu fronton
        a, b = (xs[i + 1], yt), (xs[i], yt)
        varf = ((a[0] + b[0]) / 2, yp)
        forma(scribus.createPolygon([a[0], a[1], varf[0], varf[1], b[0], b[1]]), "Zid2")
        mijloc = (varf[0], yt)
        for (p, q) in ((a, varf), (varf, b)):
            cl = clapa_lipire(p, q, mijloc, 7 * k)
            forma(scribus.createPolygon(cl), "Clapa")
            contur += cl[2:]
            indoiri.append((p, q))
        if i == 2:
            contur += [xs[1], yt]
    cl = [xs[0], yt, x0, yt + 5 * k, x0, yb - 5 * k, xs[0], yb]
    forma(scribus.createPolygon(cl), "Clapa")
    contur += cl[2:]
    # ușa și ferestrele
    xf = xs[1]
    forma(scribus.createRect(xf + (w / 2 - 6) * k, yb - 26 * k, 12 * k, 26 * k), "Usa")
    forma(scribus.createEllipse(xf + (w / 2 + 2.5) * k, yb - 14 * k, 2 * k, 2 * k), "Lumina")
    ferestre = [(xf + 6 * k, yt + 8 * k), (xf + (w - 18) * k, yt + 8 * k),
                (xs[0] + (d / 2 - 6) * k, yt + 10 * k), (xs[2] + (d / 2 - 6) * k, yt + 10 * k),
                (xs[3] + (w / 2 - 6) * k, yt + 10 * k)]
    for (fx, fy) in ferestre:
        forma(scribus.createRect(fx, fy, 12 * k, 14 * k), "Lumina", "Usa", 1.2 * k)
        forma(scribus.createLine(fx + 6 * k, fy, fx + 6 * k, fy + 14 * k), "None", "Usa", 0.8 * k)
        forma(scribus.createLine(fx, fy + 7 * k, fx + 12 * k, fy + 7 * k), "None", "Usa", 0.8 * k)
    if linii:
        taiere(contur, True)
        for i in range(4):
            indoire(xs[i], yt, xs[i], yb)
        for (p, q) in indoiri:
            indoire(p[0], p[1], q[0], q[1])
    return xs


def acoperis(x0, y0, k, w, panta, linii=True):
    """Acoperișul: dreptunghi îndoit pe mijloc (coama). (x0, y0) = colțul din stânga-sus."""
    lung, lat = (w + 10) * k, 2 * (panta + 4) * k
    forma(scribus.createRect(x0, y0, lung, lat), "Tigla")
    random.seed(5)
    for margine in (y0, y0 + lat):                 # zăpada de la streașină
        s = 1 if margine == y0 else -1
        forma(scribus.createRect(x0, min(margine, margine + s * 5 * k), lung, 5 * k), "PAlb")
        x = x0
        while x < x0 + lung - 1:
            r = random.uniform(3.0, 5.5) * k
            r = min(r, (x0 + lung - x) / 2)
            forma(scribus.createEllipse(x, margine + s * 5 * k - r, 2 * r, 2 * r), "PAlb")
            x += 2 * r
    for _ in range(40):
        r = random.uniform(0.4, 1.0) * k
        forma(scribus.createEllipse(x0 + random.uniform(2, lung / k - 2) * k,
                                    y0 + random.uniform(12, lat / k - 12) * k, 2 * r, 2 * r), "PAlb")
    if linii:
        taiere([x0, y0, x0 + lung, y0, x0 + lung, y0 + lat, x0, y0 + lat], True)
        indoire(x0, y0 + lat / 2, x0 + lung, y0 + lat / 2, True)
        text(x0 + lung / 2 - 20, y0 + lat / 2 - 6, 40, 5, "coama acoperișului", 7, "PAlb", 1, F_BOLD)
    return lung, lat


def casa_3d(cx, cy, k, w, d, h, g, cu_acoperis=True):
    """Căsuța văzută din față-lateral, schematic."""
    def iz(X, Y, Z):
        return [cx + (X - Y * 0.5) * k, cy - Z * k + Y * 0.35 * k]
    # peretele lateral (cu fronton) și fața
    hartie(iz(w, 0, 0) + iz(w, -d, 0) + iz(w, -d, h) + iz(w, -d / 2, h + g) + iz(w, 0, h), "Zid2")
    hartie(iz(0, 0, 0) + iz(w, 0, 0) + iz(w, 0, h) + iz(0, 0, h), "Zid")
    forma(scribus.createPolygon(iz(w / 2 - 6, 0, 0) + iz(w / 2 + 6, 0, 0) + iz(w / 2 + 6, 0, 26) + iz(w / 2 - 6, 0, 26)), "Usa")
    if cu_acoperis:
        hartie(iz(-5, 2, h - 3) + iz(w + 5, 2, h - 3) + iz(w + 5, -d / 2, h + g + 1) + iz(-5, -d / 2, h + g + 1), "Tigla")
        hartie(iz(-5, 2, h - 3) + iz(w + 5, 2, h - 3) + iz(w + 5, 0.5, h + 1) + iz(-5, 0.5, h + 1), "PAlb", 0.3)


def pasi_casa(w, d, h, g, panta):
    titlu_pasi("CĂSUȚĂ DE IARNĂ - cum se face, pas cu pas", 297)
    W, H = 136.0, 88.0
    loc = [(10 + c * 141, 24 + r * 91) for r in range(2) for c in range(2)]
    k = 105.0 / (2 * w + 2 * d + 8)
    # 1
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Decupează pereții și acoperișul",
                    "Taie pe linia roșie punctată banda cu pereții, cu tot cu clapele gri, și "
                    "dreptunghiul acoperișului.")
    xs = pereti(cx - 62, cy + 18, k * 0.82, w, d, h, g, False)
    acoperis(cx + 32, cy - 14, k * 0.5, w, panta, False)
    foarfeca(cx - 44, cy + 24)
    # 2
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Îndoaie pereții și clapele",
                    "Îndoaie spre spate toate liniile albastre: cele trei dintre pereți, clapa de pe "
                    "margine și cele patru clape de pe frontoane.")
    pereti(cx - 58, cy + 18, k, w, d, h, g, False)
    kk = k
    x = cx - 58 + 8 * kk
    for lat in (0, d, w, d):
        x += lat * kk
        l_indoire([x, cy + 18 - h * kk, x, cy + 18], False, 1.2)
    # 3
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Lipește pereții",
                    "Închide banda într-un dreptunghi și lipește clapa de pe margine pe dinăuntrul "
                    "peretelui din spate.")
    casa_3d(cx - 18, cy + 22, 0.55, w, d, h, g, False)
    # 4
    cx, cy = caseta(loc[3][0], loc[3][1], W, H, 4, "Lipește acoperișul",
                    "Îndoaie acoperișul pe mijloc, cu zăpada în afară. Pune lipici pe cele patru clape "
                    "de pe frontoane și așază acoperișul peste ele.")
    casa_3d(cx - 18, cy + 24, 0.55, w, d, h, g, True)
    sageata([cx + 34, cy - 24, cx + 22, cy - 12])


def main():
    w = numar("Lungimea casei (peretele cu ușa), în mm (40-70):", 60, 40, 70)
    d = numar("Lățimea casei (peretele cu fronton), în mm (30-55):", 45, 30, 55)
    h = numar("Înălțimea pereților, în mm (35-50):", 45, 35, 50)
    g = round(d * 0.55)                              # înălțimea frontonului
    panta = math.sqrt((d / 2) ** 2 + g ** 2)         # lungimea pantei acoperișului

    document(297, 210, 8)
    linii_sablon()
    culori_pasi()
    culoare("Clapa", 235, 235, 235)
    culoare("Zid", 235, 100, 80)
    culoare("Zid2", 215, 80, 65)
    culoare("Usa", 95, 55, 30)
    culoare("Lumina", 255, 225, 110)
    culoare("Tigla", 120, 45, 45)
    scribus.setRedraw(False)

    text(10, 8, 200, 8, "CĂSUȚĂ DE IARNĂ %g × %g × %g mm" % (w, d, h), 14, "Black", 0, F_BOLD)
    text(10, 17, 277, 5, "frontonul are %g mm înălțime; panta acoperișului = √((%g/2)² + %g²) = %.1f mm"
         % (g, d, g, panta), 8, "Black")
    pereti(12, 34 + (h + g) + 8, 1.0, w, d, h, g)
    acoperis(12, 34 + (h + g) + 22, 1.0, w, panta)
    legenda(150, 150)
    text(150, 172, 135, 26, "Ferestrele galbene se pot decupa cu cutterul înainte de lipire; cu o "
         "lumânare cu LED înăuntru, căsuța luminează. Nu se folosește lumânare cu flacără.", 8, "Black")

    pasi_casa(w, d, h, g, panta)
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
