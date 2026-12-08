# -*- coding: utf-8 -*-
"""
19 - DIPLOME ÎN SERIE
Face câte o diplomă A4 (pe lat) pentru fiecare elev dintr-o listă.
Lista se ia dintr-un fișier CSV (nume;clasa;premiu) sau, dacă apeși
Cancel la alegerea fișierului, din lista de exemplu de mai jos.

Ce învață elevii: documente în serie (date + machetă), ierarhia textului,
chenare și ornamente construite din forme simple.
Rulare: Script > Execute Script... > 19_diplome_in_serie.py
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

ELEVI_EXEMPLU = [
    ("Ionescu Maria", "a XII-a A", "PREMIUL I"),
    ("Stan Andrei", "a XII-a A", "PREMIUL II"),
    ("Dumitru Ioana", "a XI-a B", "PREMIUL III"),
    ("Radu Mihai", "a XII-a A", "MENȚIUNE"),
]


def citeste_csv(cale):
    """Citește liniile nume;clasa;premiu dintr-un fișier CSV (UTF-8)."""
    elevi = []
    with open(cale, encoding="utf-8-sig") as f:
        for linie in f:
            p = [c.strip() for c in linie.replace(",", ";").split(";")]
            if len(p) >= 3 and p[0] and p[0].lower() != "nume":
                elevi.append((p[0], p[1], p[2]))
    return elevi


def stea(cx, cy, r_ext, r_int, colturi):
    """Punctele unei stele cu numărul dat de colțuri."""
    pct = []
    for i in range(colturi * 2):
        r = r_ext if i % 2 == 0 else r_int
        a = math.pi * i / colturi - math.pi / 2
        pct += [cx + r * math.cos(a), cy + r * math.sin(a)]
    return pct


def diploma(nume, clasa, premiu, concurs, data):
    L, H = 297.0, 210.0
    forma(scribus.createRect(0, 0, L, H), "Crem")
    forma(scribus.createRect(8, 8, L - 16, H - 16), "None", "Albastru", 4)
    forma(scribus.createRect(11.5, 11.5, L - 23, H - 23), "None", "Auriu", 1)

    # ornamente în colțuri: romburi aurii și albastre
    for (x, y) in [(8, 8), (L - 8, 8), (8, H - 8), (L - 8, H - 8)]:
        for raza, col in [(9, "Albastru"), (6, "Auriu"), (3, "Crem")]:
            forma(scribus.createPolygon(
                [x, y - raza, x + raza, y, x, y + raza, x - raza, y]), col)

    # friză de puncte sub titlu
    for i in range(41):
        x = L / 2 - 80 + i * 4
        r = 0.6 if i % 5 else 1.1
        forma(scribus.createEllipse(x - r, 71 - r, 2 * r, 2 * r), "Auriu")

    text(20, 20, L - 40, 8, "LICEUL TEHNOLOGIC „GRIGORE C. MOISIL” BUZĂU",
         13, "Albastru", 1, F_BOLD)
    text(20, 34, L - 40, 30, "DIPLOMĂ", 72, "Albastru", 1, F_BOLD)
    text(20, 78, L - 40, 8, "se acordă", 15, "Gri", 1)
    text(20, 90, L - 40, 18, nume, 40, "Black", 1, F_BOLD)
    forma(scribus.createLine(L / 2 - 70, 108, L / 2 + 70, 108), "None", "Auriu", 1.2)
    text(30, 113, L - 60, 8, "din clasa %s, pentru" % clasa, 15, "Gri", 1)
    text(30, 123, L - 60, 14, premiu, 28, "Rosu", 1, F_BOLD)
    text(30, 139, L - 60, 8, "la concursul „%s”" % concurs, 15, "Gri", 1)

    # sigiliu: stea aurie cu panglici
    cx, cy = L / 2, 170
    forma(scribus.createPolygon([cx - 9, cy, cx - 15, cy + 27, cx - 8, cy + 22,
                                 cx - 3, cy + 28, cx, cy]), "Rosu")
    forma(scribus.createPolygon([cx + 9, cy, cx + 15, cy + 27, cx + 8, cy + 22,
                                 cx + 3, cy + 28, cx, cy]), "Rosu")
    forma(scribus.createPolygon(stea(cx, cy, 15, 12.5, 28)), "Auriu")
    forma(scribus.createEllipse(cx - 10, cy - 10, 20, 20), "Crem", "Auriu", 1)
    forma(scribus.createPolygon(stea(cx, cy, 7, 3, 5)), "Auriu")

    # semnături
    for x, functie in [(30, "Director,"), (L - 100, "Profesor coordonator,")]:
        text(x, 165, 70, 7, functie, 12, "Gri", 1)
        forma(scribus.createLine(x + 5, 185, x + 65, 185), "None", "Gri", 0.5)
    text(30, 189, 70, 6, "Buzău, %s" % data, 10, "Gri", 1)


def main():
    cale = scribus.fileDialog("Lista elevilor (CSV: nume;clasa;premiu) - Cancel = exemplu",
                              "Fișiere CSV (*.csv *.txt)")
    elevi = citeste_csv(cale) if cale else ELEVI_EXEMPLU
    if not elevi:
        scribus.messageBox("Diplome", "Nu am găsit niciun elev în fișier.")
        return
    concurs = intreaba("Diplome", "Numele concursului:", "Grafică pe calculator")
    data = intreaba("Diplome", "Data de pe diplomă:", "15 decembrie 2026")

    document(297, 210, 8)
    culoare("Crem", 253, 249, 238)
    culoare("Albastru", 22, 52, 110)
    culoare("Auriu", 196, 155, 60)
    culoare("Rosu", 170, 30, 40)
    culoare("Gri", 70, 70, 70)

    scribus.setRedraw(False)
    for nr, (nume, clasa, premiu) in enumerate(elevi):
        if nr > 0:
            scribus.newPage(-1)
        diploma(nume, clasa, premiu, concurs, data)
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)
    scribus.statusMessage("Gata: %d diplome." % len(elevi))


if __name__ == "__main__":
    main()
