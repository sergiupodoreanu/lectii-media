# -*- coding: utf-8 -*-
"""
24 - DESFĂȘURATA UNEI CUTII (AMBALAJ)
Desenează desfășurata unei cutii pliante cu capace cu limbă, la dimensiunile
cerute: lungime, lățime, înălțime. Liniile de tăiere sunt roșii, continue,
pe stratul „Taiere”; liniile de biguire (îndoire) sunt albastre, întrerupte,
pe stratul „Biguire”. Grafica ambalajului se pune pe stratul „Grafica”.

Ce învață elevii: desfășurata unui ambalaj, diferența tăiere / biguire,
lucrul pe straturi, document cu format calculat din dimensiuni.
Rulare: Script > Execute Script... > 24_desfasurata_cutie.py
Tipărit pe carton la 100 %, se poate tăia și lipi.
"""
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


def numar(mesaj, implicit):
    try:
        return max(10.0, float(intreaba("Desfășurata cutiei", mesaj, implicit).replace(",", ".")))
    except ValueError:
        return float(implicit)


def taiere(*puncte):
    p = scribus.createPolyLine(list(puncte))
    forma(p, "None", "Taiere", 0.7)
    return p


def biguire(x1, y1, x2, y2):
    p = scribus.createLine(x1, y1, x2, y2)
    forma(p, "None", "Biguire", 0.7)
    scribus.setLineStyle(scribus.LINE_DASH, p)
    return p


def main():
    Lc = numar("Lungimea cutiei L, în mm:", 80)
    lc = numar("Lățimea cutiei l, în mm:", 40)
    Hc = numar("Înălțimea cutiei H, în mm:", 120)

    m = 15.0                 # marginea colii
    g = 14.0                 # clapa de lipire
    t = 14.0                 # limba capacului
    cl = min(lc, Lc) * 0.5   # adâncimea clapelor laterale de praf

    latime = 2 * m + g + 2 * Lc + 2 * lc
    inaltime = 2 * m + Hc + 2 * (lc + t) + 22
    document(latime, inaltime, m)
    culoare("Taiere", 220, 0, 0)
    culoare("Biguire", 0, 70, 200)
    culoare("Gri", 120, 120, 120)
    scribus.setRedraw(False)

    # coordonatele liniilor verticale și orizontale ale corpului cutiei
    x0 = m + g
    x1, x2 = x0 + Lc, x0 + Lc + lc
    x3, x4 = x2 + Lc, x2 + Lc + lc
    ys = m + lc + t          # muchia de sus a corpului
    yj = ys + Hc             # muchia de jos a corpului

    # ---- stratul cu grafica: numele fețelor ----
    scribus.createLayer("Grafica")
    scribus.setActiveLayer("Grafica")
    fete = [(x0, Lc, "FAȚĂ"), (x1, lc, "LATERAL"), (x2, Lc, "SPATE"), (x3, lc, "LATERAL")]
    for (x, w, nume) in fete:
        text(x, ys + Hc / 2 - 4, w, 8, nume, 10, "Gri", 1, F_BOLD)
        text(x, ys + Hc / 2 + 3, w, 5, "%g × %g mm" % (w, Hc), 7, "Gri", 1)
    text(x0, ys - lc / 2 - 3, Lc, 6, "CAPAC", 9, "Gri", 1, F_BOLD)
    text(x2, yj + lc / 2 - 3, Lc, 6, "FUND", 9, "Gri", 1, F_BOLD)

    # ---- stratul de biguire ----
    scribus.createLayer("Biguire")
    scribus.setActiveLayer("Biguire")
    for x in (x0, x1, x2, x3):
        biguire(x, ys, x, yj)
    biguire(x0, ys, x1, ys)              # capac
    biguire(x0, ys - lc, x1, ys - lc)    # limba capacului
    biguire(x2, yj, x3, yj)              # fund
    biguire(x2, yj + lc, x3, yj + lc)    # limba fundului
    for (xa, xb) in ((x1, x2), (x3, x4)):
        biguire(xa, ys, xb, ys)          # clapele laterale de sus
        biguire(xa, yj, xb, yj)          # clapele laterale de jos

    # ---- stratul de tăiere ----
    scribus.createLayer("Taiere")
    scribus.setActiveLayer("Taiere")
    c = 3.0                              # teșitura limbilor și a clapelor
    # clapa de lipire
    taiere(x0, ys, x0 - g, ys + g * 0.5, x0 - g, yj - g * 0.5, x0, yj)
    # capacul cu limbă (pe față, sus)
    taiere(x0, ys, x0, ys - lc, x0 + c, ys - lc - t, x1 - c, ys - lc - t, x1, ys - lc, x1, ys)
    # fundul cu limbă (pe spate, jos)
    taiere(x2, yj, x2, yj + lc, x2 + c, yj + lc + t, x3 - c, yj + lc + t, x3, yj + lc, x3, yj)
    # clapele laterale de praf, sus și jos
    for (xa, xb) in ((x1, x2), (x3, x4)):
        taiere(xa, ys, xa + 1, ys - cl + c, xa + c + 1, ys - cl, xb - c - 1, ys - cl,
               xb - 1, ys - cl + c, xb, ys)
        taiere(xa, yj, xa + 1, yj + cl - c, xa + c + 1, yj + cl, xb - c - 1, yj + cl,
               xb - 1, yj + cl - c, xb, yj)
    taiere(x0, yj, x1, yj)               # muchia de jos a feței
    taiere(x2, ys, x3, ys)               # muchia de sus a spatelui
    taiere(x4, ys, x4, yj)               # muchia liberă din dreapta

    # ---- legenda ----
    yl = inaltime - m - 12
    text(m, yl - 8, latime - 2 * m, 6,
         "Desfășurată cutie %g × %g × %g mm (L × l × H)" % (Lc, lc, Hc), 11, "Black", 0, F_BOLD)
    taiere(m, yl + 2, m + 20, yl + 2)
    text(m + 23, yl, 60, 5, "linie de tăiere", 8, "Black")
    biguire(m, yl + 8, m + 20, yl + 8)
    text(m + 23, yl + 6, 60, 5, "linie de biguire (îndoire)", 8, "Black")

    scribus.setActiveLayer("Grafica")
    scribus.setRedraw(True)
    scribus.docChanged(True)
    scribus.statusMessage("Format coală: %.0f × %.0f mm" % (latime, inaltime))


if __name__ == "__main__":
    main()
