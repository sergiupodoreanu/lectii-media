# -*- coding: utf-8 -*-
"""
20 - CERCUL CROMATIC ȘI ARMONIILE DE CULOARE
Desenează cercul cromatic cu 24 de nuanțe pe trei inele (deschis, pur,
închis) și, pentru nuanța aleasă, cinci armonii: complementară,
complementară divizată, triadă, analogă și tetradă. Sub fiecare mostră
apar valorile RGB (hex) și CMYK aproximative.

Ce învață elevii: modelul HSV, relațiile dintre culori pe cerc,
legătura RGB - CMYK, forme construite din puncte calculate.
Rulare: Script > Execute Script... > 20_cerc_cromatic_armonii.py
"""
import math
import colorsys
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

NUANTE = 24


def rgb_din_hsv(nuanta, saturatie, valoare):
    """nuanta în grade (0-359); întoarce (r, g, b) cu valori 0-255."""
    r, g, b = colorsys.hsv_to_rgb((nuanta % 360) / 360.0, saturatie, valoare)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def cmyk_din_rgb(r, g, b):
    """Conversie simplă RGB -> CMYK, în procente (fără profil de culoare)."""
    k = 1 - max(r, g, b) / 255.0
    if k >= 1:
        return 0, 0, 0, 100
    c = (1 - r / 255.0 - k) / (1 - k)
    m = (1 - g / 255.0 - k) / (1 - k)
    y = (1 - b / 255.0 - k) / (1 - k)
    return tuple(int(round(v * 100)) for v in (c, m, y, k))


def sector(cx, cy, r1, r2, a1, a2, pasi=8):
    """Punctele unui sector de inel între razele r1, r2 și unghiurile a1, a2
    (grade, 0 = sus, sens orar)."""
    pct = []
    for i in range(pasi + 1):
        a = math.radians(a1 + (a2 - a1) * i / pasi - 90)
        pct += [cx + r2 * math.cos(a), cy + r2 * math.sin(a)]
    for i in range(pasi, -1, -1):
        a = math.radians(a1 + (a2 - a1) * i / pasi - 90)
        pct += [cx + r1 * math.cos(a), cy + r1 * math.sin(a)]
    return pct


def mostra(x, y, latura, nuanta, nr):
    r, g, b = rgb_din_hsv(nuanta, 1, 1)
    nume = culoare("Armonie%d" % nr, r, g, b)
    forma(scribus.createRect(x, y, latura, latura), nume, "Alb", 1)
    text(x, y + latura + 1, latura, 4, "#%02X%02X%02X" % (r, g, b), 7, "Black", 1, F_BOLD)
    text(x - 8, y + latura + 4.5, latura + 16, 4, "C%d M%d Y%d K%d" % cmyk_din_rgb(r, g, b),
         5.5, "Gri", 1)


def main():
    try:
        baza = float(intreaba("Cercul cromatic",
                              "Nuanța de bază, în grade (0 = roșu, 120 = verde, 240 = albastru):",
                              210)) % 360
    except ValueError:
        baza = 210.0

    document(210, 297, 12)
    culoare("Alb", 255, 255, 255)
    culoare("Gri", 90, 90, 90)
    scribus.setRedraw(False)

    text(12, 12, 186, 12, "CERCUL CROMATIC", 26, "Black", 1, F_BOLD)
    text(12, 24, 186, 6, "24 de nuanțe: inel exterior deschis, inel mijlociu pur, inel interior închis",
         9, "Gri", 1)

    cx, cy = 105.0, 92.0
    pas = 360.0 / NUANTE
    inele = [(46, 58, 0.45, 1.0), (30, 46, 1.0, 1.0), (18, 30, 1.0, 0.55)]
    for i in range(NUANTE):
        nuanta = i * pas
        for j, (r1, r2, s, v) in enumerate(inele):
            r, g, b = rgb_din_hsv(nuanta, s, v)
            nume = culoare("Cerc_%02d_%d" % (i, j), r, g, b)
            forma(scribus.createPolygon(
                sector(cx, cy, r1, r2, nuanta - pas / 2, nuanta + pas / 2)), nume, "Alb", 0.5)
        if i % 2 == 0:
            a = math.radians(nuanta - 90)
            text(cx + 63 * math.cos(a) - 6, cy + 63 * math.sin(a) - 2, 12, 4,
                 "%d°" % nuanta, 6.5, "Gri", 1)

    armonii = [
        ("Complementară", [0, 180]),
        ("Complementară divizată", [0, 150, 210]),
        ("Triadă", [0, 120, 240]),
        ("Analogă", [-30, 0, 30]),
        ("Tetradă (dreptunghi)", [0, 60, 180, 240]),
    ]

    # săgeată spre nuanța de bază și puncte pe nuanțele triadei
    a = math.radians(baza - 90)
    forma(scribus.createLine(cx, cy, cx + 16 * math.cos(a), cy + 16 * math.sin(a)),
          "None", "Black", 1.5)
    forma(scribus.createEllipse(cx - 2, cy - 2, 4, 4), "Black")

    text(12, 162, 186, 8, "Armonii pentru nuanța de %d°" % baza, 16, "Black", 0, F_BOLD)
    forma(scribus.createLine(12, 171, 198, 171), "None", "Gri", 0.5)
    nr = 0
    for rand, (nume, decalaje) in enumerate(armonii):
        y = 175 + rand * 23
        text(12, y + 5, 58, 6, nume, 11, "Black", 0, F_BOLD)
        text(12, y + 11, 58, 5, "decalaje: " + ", ".join("%+d°" % d for d in decalaje),
             7, "Gri", 0)
        for k, d in enumerate(decalaje):
            mostra(74 + k * 31, y, 13, baza + d, nr)
            nr += 1

    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
