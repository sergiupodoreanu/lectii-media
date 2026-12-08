# -*- coding: utf-8 -*-
"""
28 - FELICITARE CU BRAD ÎN RELIEF (POP-UP)
Face șablonul unei felicitări A4 îndoite în două. Când se deschide la 90°,
din mijloc iese un brad în trepte. Bradul se obține numai din tăieturi
drepte și îndoiri, fără lipici.

Ce învață elevii: îndoirea „vale” și „munte”, mecanismul treptei în relief
(tăietură egală de o parte și de alta a îndoiturii), lucrul cu grila.
Rulare: Script > Execute Script... > 28_felicitare_brad_pop_up.py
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


def pasi_felicitare(adanc, latime, x0):
    """Pagina cu desenele pas cu pas."""
    titlu_pasi("FELICITARE CU BRAD - cum se face, pas cu pas", 210)
    W, H = 92.0, 128.0
    loc = [(10 + c * 98, 24 + r * 132) for r in range(2) for c in range(2)]
    sc = 0.27                                  # scara felicitării mici
    n = len(adanc)

    def mica(cx, cy, taieturi, indoiri, sc=0.27, detaliu=False):
        """Felicitarea desfăcută, în mic, cu mijlocul în (cx, cy).
        detaliu=True: numai zona bradului, mărită."""
        xl, xr, hh = (x0 - 15, x0 + n * latime + 15, 66.0) if detaliu else (0.0, 210.0, 148.5)

        def mx(X):
            return cx + (X - 105.0) * sc

        forma(scribus.createRect(mx(xl), cy - hh * sc, (xr - xl) * sc, hh * sc), "Noapte", "PContur", 0.6)
        forma(scribus.createRect(mx(xl), cy, (xr - xl) * sc, hh * sc), "Zapada", "PContur", 0.6)
        for i, d in enumerate(adanc):
            forma(scribus.createRect(mx(x0 + i * latime), cy - d * sc, latime * sc, 2 * d * sc), "Brad%d" % i)
        if indoiri:
            l_indoire([mx(xl), cy, mx(x0), cy])
            l_indoire([mx(x0 + n * latime), cy, mx(xr), cy])
            for i, d in enumerate(adanc):
                xa, xb = mx(x0 + i * latime), mx(x0 + (i + 1) * latime)
                l_indoire([xa, cy - d * sc, xb, cy - d * sc])
                l_indoire([xa, cy + d * sc, xb, cy + d * sc])
                l_indoire([xa, cy, xb, cy], True)
        if taieturi:
            for i in range(n + 1):
                d = max(adanc[i - 1] if i > 0 else 0, adanc[i] if i < n else 0)
                l_taiere([mx(x0 + i * latime), cy - d * sc, mx(x0 + i * latime), cy + d * sc])

    # 1. tăieturile
    cx, cy = caseta(loc[0][0], loc[0][1], W, H, 1, "Taie liniile roșii punctate",
                    "Detaliu din mijlocul foii. Taie cu cutterul, pe riglă, numai liniile roșii punctate. Sunt tăieturi "
                    "drepte, între fâșiile bradului. Marginea foii nu se taie.")
    mica(cx, cy, True, False, 0.52, True)

    # 2. apăsarea îndoiturilor
    cx, cy = caseta(loc[1][0], loc[1][1], W, H, 2, "Apasă liniile de îndoire",
                    "Albastru = vale (la capetele fâșiilor), mov = munte (la mijloc). Trage cu un pix fără pastă, pe riglă, peste liniile albastre și mov. "
                    "Hârtia se va îndoi exact pe ele.")
    mica(cx, cy, True, True, 0.52, True)

    # 3. îndoirea, văzută din lateral
    cx, cy = caseta(loc[2][0], loc[2][1], W, H, 3, "Îndoaie și împinge fâșiile",
                    "Vedere din lateral. Îndoaie felicitarea la 90° și împinge fiecare fâșie spre "
                    "tine: îndoiturile albastre rămân pe perete și pe podea, cea mov iese în față.")
    ox, oy = cx - 22, cy + 30
    forma(scribus.createLine(ox, oy, ox, oy - 62), "None", "PContur", 1.8)       # peretele
    forma(scribus.createLine(ox, oy, ox + 62, oy), "None", "PContur", 1.8)       # podeaua
    text(ox - 16, oy - 66, 14, 5, "perete", 7.5, "PContur", 2)
    text(ox + 46, oy + 2, 18, 5, "podea", 7.5, "PContur", 2)
    for i, d in enumerate((15, 30, 45)):
        forma(scribus.createPolyLine([ox, oy - d, ox + d, oy - d, ox + d, oy]), "None", "Brad%d" % (i * 2), 2.2)
        forma(scribus.createEllipse(ox - 1.6, oy - d - 1.6, 3.2, 3.2), "Vale")
        forma(scribus.createEllipse(ox + d - 1.6, oy - 1.6, 3.2, 3.2), "Vale")
        forma(scribus.createEllipse(ox + d - 1.9, oy - d - 1.9, 3.8, 3.8), "Munte")
    sageata([ox - 14, oy - 30, ox - 3, oy - 30])
    text(ox - 20, oy - 40, 18, 5, "împinge", 7.5, "PSageata", 0, F_BOLD)

    # 4. lipirea pe carton
    cx, cy = caseta(loc[3][0], loc[3][1], W, H, 4, "Lipește pe un carton colorat",
                    "Îndoaie un carton A4 în două și lipește felicitarea în el. Nu pune lipici "
                    "sub fâșiile bradului, altfel nu se mai ridică.")
    l, h = 210 * sc, 297 * sc
    forma(scribus.createRect(cx - l / 2 - 3, cy - h / 2 - 3, l + 6, h + 6), "Rosu", "PContur", 0.6)
    mica(cx, cy, False, False)
    xs = cx - l / 2
    for i, d in enumerate(adanc):                # bradul ridicat, văzut din față
        forma(scribus.createRect(xs + (x0 + i * latime) * sc, cy - d * sc, latime * sc, d * sc),
              "Brad%d" % i, "PContur", 0.4)
        forma(scribus.createRect(xs + (x0 + i * latime) * sc, cy, latime * sc, d * sc + 0.3), "Zapada")
    forma(scribus.createLine(xs, cy, xs + l, cy), "None", "PContur", 0.6)


def main():
    try:
        trepte = int(intreaba("Felicitare cu brad", "Numărul de fâșii ale bradului (5, 7, 9 sau 11):", 9))
    except ValueError:
        trepte = 9
    trepte = max(5, min(11, trepte)) | 1          # număr impar
    mesaj = intreaba("Felicitare cu brad", "Mesajul de pe felicitare:", "Crăciun fericit!")

    L, H = 210.0, 297.0
    c = H / 2                                     # îndoitura din mijloc
    document(L, H, 10)
    linii_sablon()
    culoare("Noapte", 22, 40, 86)
    culoare("Zapada", 240, 246, 252)
    culoare("Alb", 255, 255, 255)
    culoare("Rosu", 190, 30, 40)
    scribus.setRedraw(False)

    forma(scribus.createRect(0, 0, L, c), "Noapte")           # peretele din spate
    forma(scribus.createRect(0, c, L, H - c), "Zapada")       # podeaua
    random.seed(trepte)
    for _ in range(90):                                       # ninsoare
        r = random.uniform(0.4, 1.3)
        forma(scribus.createEllipse(random.uniform(3, L - 3), random.uniform(3, c - 70), 2 * r, 2 * r), "Alb")

    mijloc = trepte // 2
    latime = 126.0 / trepte                       # lățimea unei fâșii
    pas = 55.0 / (mijloc + 1)                     # cu cât crește adâncimea
    x0 = (L - trepte * latime) / 2
    adanc = [pas * (mijloc + 1 - abs(i - mijloc)) for i in range(trepte)]

    # fâșiile colorate ale bradului
    for i, d in enumerate(adanc):
        ton = 60 + int(120.0 * (i % 2)) // 3 + 8 * abs(i - mijloc)
        nume = culoare("Brad%d" % i, 15, min(170, ton + 40), 60)
        forma(scribus.createRect(x0 + i * latime, c - d, latime, 2 * d), nume)

    # tăieturile: între două fâșii vecine, până la adâncimea celei mai mari
    for i in range(trepte + 1):
        st = adanc[i - 1] if i > 0 else 0
        dr = adanc[i] if i < trepte else 0
        d = max(st, dr)
        taiere([x0 + i * latime, c - d, x0 + i * latime, c + d])

    # îndoirile
    indoire(0, c, x0, c)                          # îndoitura felicitării (vale)
    indoire(x0 + trepte * latime, c, L, c)
    for i, d in enumerate(adanc):
        xa, xb = x0 + i * latime, x0 + (i + 1) * latime
        indoire(xa, c - d, xb, c - d)             # vale, sus
        indoire(xa, c + d, xb, c + d)             # vale, jos
        indoire(xa, c, xb, c, True)               # munte, la mijloc

    text(10, c + 70, L - 20, 16, mesaj, 34, "Rosu", 1, F_BOLD)
    text(10, c + 92, L - 20, 6, "Liceul Tehnologic „Grigore C. Moisil” Buzău", 9, "Noapte", 1)
    legenda(8, c + 106)
    text(110, c + 104, 92, 40,
         "1. Taie cu cutterul, pe riglă, numai liniile roșii punctate.\n"
         "2. Apasă liniile de îndoire cu un pix fără pastă.\n"
         "3. Îndoaie felicitarea în două și împinge fâșiile spre interior: "
         "muchia mov vine spre tine.\n"
         "4. Lipește felicitarea pe un carton colorat A4 îndoit, fără lipici "
         "sub brad.", 8, "Black")

    pasi_felicitare(adanc, latime, x0)
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
