# -*- coding: utf-8 -*-
"""
26 - LABIRINT
Generează un labirint cu un singur drum între intrare (stânga-sus) și
ieșire (dreapta-jos). De fiecare dată iese altul. Rezolvarea este desenată
pe stratul „Rezolvare”, care rămâne ascuns: se afișează din
Windows > Layers, bifând ochiul din dreptul stratului.

Ce învață elevii: straturi vizibile / ascunse, pagină de activități
pentru o revistă, cum un algoritm simplu produce un desen complicat.
Rulare: Script > Execute Script... > 26_labirint.py
"""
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


def genereaza(coloane, randuri):
    """Întoarce mulțimea trecerilor deschise dintre celule vecine."""
    vizitat = {(0, 0)}
    drum = [(0, 0)]
    treceri = set()
    while drum:
        x, y = drum[-1]
        vecini = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if 0 <= x + dx < coloane and 0 <= y + dy < randuri
                  and (x + dx, y + dy) not in vizitat]
        if vecini:
            urm = random.choice(vecini)
            treceri.add(frozenset(((x, y), urm)))
            vizitat.add(urm)
            drum.append(urm)
        else:
            drum.pop()
    return treceri


def rezolva(coloane, randuri, treceri):
    """Drumul de la (0, 0) la ultima celulă, căutat din aproape în aproape."""
    tinta = (coloane - 1, randuri - 1)
    parinte = {(0, 0): None}
    coada = [(0, 0)]
    while coada:
        c = coada.pop(0)
        if c == tinta:
            break
        x, y = c
        for v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if v not in parinte and frozenset((c, v)) in treceri:
                parinte[v] = c
                coada.append(v)
    drum, c = [], tinta
    while c is not None:
        drum.append(c)
        c = parinte[c]
    return drum[::-1]


def main():
    try:
        coloane = max(5, min(60, int(intreaba("Labirint", "Câte celule pe lățime (5-60):", 26))))
    except ValueError:
        coloane = 26
    titlu = intreaba("Labirint", "Titlul paginii:", "Găsește drumul!")

    L, H, m = 210.0, 297.0, 15.0
    document(L, H, m)
    culoare("Perete", 20, 40, 90)
    culoare("Drum", 225, 40, 40)
    culoare("Gri", 100, 100, 100)
    scribus.setRedraw(False)

    y0 = 38.0
    s = (L - 2 * m) / coloane                    # latura unei celule
    randuri = int((H - y0 - m - 8) / s)
    treceri = genereaza(coloane, randuri)
    gros = max(0.8, min(2.5, s * 0.45))          # grosimea pereților, în puncte

    text(m, 14, L - 2 * m, 12, titlu, 26, "Perete", 0, F_BOLD)
    text(m, 27, L - 2 * m, 6, "Intrarea este sus, în stânga; ieșirea este jos, în dreapta.",
         10, "Gri")

    def perete(x1, y1, x2, y2):
        p = scribus.createLine(m + x1 * s, y0 + y1 * s, m + x2 * s, y0 + y2 * s)
        forma(p, "None", "Perete", gros)
        try:
            scribus.setLineCap(scribus.CAP_SQUARE, p)
        except Exception:
            pass

    # pereți orizontali: segmentele vecine se unesc într-o singură linie
    for y in range(randuri + 1):
        start = None
        for x in range(coloane + 1):
            zid = x < coloane and (
                (y == 0 and x != 0) or (y == randuri and x != coloane - 1) or
                (0 < y < randuri and frozenset(((x, y - 1), (x, y))) not in treceri))
            if zid and start is None:
                start = x
            if not zid and start is not None:
                perete(start, y, x, y)
                start = None
    # pereți verticali
    for x in range(coloane + 1):
        start = None
        for y in range(randuri + 1):
            zid = y < randuri and (
                x == 0 or x == coloane or
                frozenset(((x - 1, y), (x, y))) not in treceri)
            if zid and start is None:
                start = y
            if not zid and start is not None:
                perete(x, start, x, y)
                start = None

    # săgețile de intrare și de ieșire
    forma(scribus.createPolygon([m + s * 0.2, y0 - 6, m + s * 0.8, y0 - 6,
                                 m + s * 0.5, y0 - 1.5]), "Drum")
    xe, ye = m + (coloane - 0.5) * s, y0 + randuri * s
    forma(scribus.createPolygon([xe - s * 0.3, ye + 1.5, xe + s * 0.3, ye + 1.5,
                                 xe, ye + 6]), "Drum")

    # rezolvarea, pe strat separat și ascuns
    scribus.createLayer("Rezolvare")
    scribus.setActiveLayer("Rezolvare")
    pct = [m + s * 0.5, y0 - 1.0]
    for (x, y) in rezolva(coloane, randuri, treceri):
        pct += [m + (x + 0.5) * s, y0 + (y + 0.5) * s]
    pct += [xe, ye + 1.0]
    forma(scribus.createPolyLine(pct), "None", "Drum", gros)
    scribus.setLayerVisible("Rezolvare", False)
    scribus.setLayerPrintable("Rezolvare", False)
    scribus.setActiveLayer(scribus.getLayers()[0])

    scribus.setRedraw(True)
    scribus.docChanged(True)
    scribus.statusMessage("Labirint %d × %d celule. Rezolvarea este pe stratul ascuns „Rezolvare”."
                          % (coloane, randuri))


if __name__ == "__main__":
    main()
