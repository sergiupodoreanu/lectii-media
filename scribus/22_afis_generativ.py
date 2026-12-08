# -*- coding: utf-8 -*-
"""
22 - AFIȘ GENERATIV (PLĂCI TRUCHET)
Afiș A3 al cărui desen se compune singur: o grilă de plăci pătrate, fiecare
cu două arce de cerc, rotite la întâmplare. Arcele se leagă între ele și
formează benzi și bucle. Același număr de pornire dă mereu același afiș;
alt număr dă alt afiș.

Ce învață elevii: grila ca bază a compoziției, modul repetat, paletă
restrânsă de culori, hazard controlat (numărul de pornire).
Rulare: Script > Execute Script... > 22_afis_generativ.py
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

PALETE = [
    # fond, bandă lată, bandă subțire, text
    ((18, 38, 70), (240, 190, 60), (230, 70, 60), (250, 245, 230)),
    ((245, 240, 228), (25, 95, 110), (235, 110, 50), (25, 30, 40)),
    ((30, 30, 34), (235, 60, 90), (250, 240, 230), (250, 240, 230)),
    ((228, 60, 45), (250, 240, 225), (25, 35, 60), (250, 240, 225)),
]


def arc(cx, cy, raza, grosime, a1, pasi=14):
    """Bandă în sfert de cerc cu centrul în (cx, cy), începând de la unghiul a1."""
    pct = []
    r1, r2 = raza - grosime / 2.0, raza + grosime / 2.0
    for i in range(pasi + 1):
        a = math.radians(a1 + 90.0 * i / pasi)
        pct += [cx + r2 * math.cos(a), cy + r2 * math.sin(a)]
    for i in range(pasi, -1, -1):
        a = math.radians(a1 + 90.0 * i / pasi)
        pct += [cx + r1 * math.cos(a), cy + r1 * math.sin(a)]
    return pct


def main():
    try:
        samanta = int(intreaba("Afiș generativ", "Numărul de pornire (orice număr întreg):", 2026))
    except ValueError:
        samanta = 2026
    try:
        coloane = max(3, min(20, int(intreaba("Afiș generativ", "Câte plăci pe lățime (3-20):", 9))))
    except ValueError:
        coloane = 9
    titlu = intreaba("Afiș generativ", "Titlul afișului:", "EXPOZIȚIE DE GRAFICĂ")

    random.seed(samanta)
    fond, lat, subtire, scris = random.choice(PALETE)

    L, H = 297.0, 420.0
    document(L, H, 0)
    culoare("Fond", *fond)
    culoare("Banda", *lat)
    culoare("Fir", *subtire)
    culoare("Scris", *scris)
    scribus.setRedraw(False)

    forma(scribus.createRect(0, 0, L, H), "Fond")
    s = L / coloane                       # latura unei plăci
    randuri = int(330.0 / s)
    for rand in range(randuri):
        for col in range(coloane):
            x, y = col * s, rand * s
            if random.random() < 0.5:      # arce în colțurile stânga-sus și dreapta-jos
                centre = [(x, y, 0), (x + s, y + s, 180)]
            else:                          # arce în colțurile dreapta-sus și stânga-jos
                centre = [(x + s, y, 90), (x, y + s, 270)]
            for (cx, cy, a1) in centre:
                forma(scribus.createPolygon(arc(cx, cy, s / 2, s * 0.42, a1)), "Banda")
            for (cx, cy, a1) in centre:
                forma(scribus.createPolygon(arc(cx, cy, s / 2, s * 0.10, a1)), "Fir")

    # caseta de titlu
    y0 = randuri * s
    forma(scribus.createRect(0, y0, L, H - y0), "Fond")
    forma(scribus.createRect(18, y0 + 12, 30, 3), "Fir")
    text(18, y0 + 20, L - 36, 34, titlu, 40, "Scris", 0, F_BOLD)
    text(18, H - 30, L - 36, 8, "Liceul Tehnologic „Grigore C. Moisil” Buzău  ·  clasa a XII-a A",
         14, "Scris", 0)
    text(18, H - 20, L - 36, 6, "afișul nr. %d  ·  %d × %d plăci" % (samanta, coloane, randuri),
         10, "Banda", 0)

    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
