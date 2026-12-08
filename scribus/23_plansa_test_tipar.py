# -*- coding: utf-8 -*-
"""
23 - PLANȘĂ DE TEST PENTRU TIPAR
Construiește o planșă A4 cu elementele de control folosite în tipografie:
semne de tăiere și de registru, bara de culori CMYK cu suprapuneri,
scări de ton 10-100 %, echilibrul de gri, linii fine, text mic pozitiv
și negativ, steaua Siemens pentru claritate.

Ce învață elevii: culorile de tipar (CMYK), suprapunerea cernelurilor,
procentul de raster, la ce se uită tipograful pe coala de probă.
Rulare: Script > Execute Script... > 23_plansa_test_tipar.py
După rulare: File > Export > Save as PDF și tipărire la 100 %.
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


def cmyk(nume, c, m, y, k):
    """Culoare CMYK cu valori în procente (0-100)."""
    v = [int(round(p * 2.55)) for p in (c, m, y, k)]
    try:
        scribus.defineColorCMYK(nume, *v)
    except AttributeError:
        scribus.defineColor(nume, *v)
    return nume


def semn_registru(cx, cy):
    forma(scribus.createEllipse(cx - 2, cy - 2, 4, 4), "None", "Black", 0.3)
    forma(scribus.createLine(cx - 3.5, cy, cx + 3.5, cy), "None", "Black", 0.3)
    forma(scribus.createLine(cx, cy - 3.5, cx, cy + 3.5), "None", "Black", 0.3)


def main():
    L, H, d = 210.0, 297.0, 10.0          # d = distanța de la marginea colii la formatul tăiat
    document(L, H, d)
    cmyk("C", 100, 0, 0, 0)
    cmyk("M", 0, 100, 0, 0)
    cmyk("Y", 0, 0, 100, 0)
    cmyk("K", 0, 0, 0, 100)
    cmyk("M+Y", 0, 100, 100, 0)
    cmyk("C+Y", 100, 0, 100, 0)
    cmyk("C+M", 100, 100, 0, 0)
    cmyk("C+M+Y", 100, 100, 100, 0)
    cmyk("Gri CMY", 50, 40, 40, 0)
    cmyk("Hartie", 0, 0, 0, 0)
    scribus.setRedraw(False)

    # semne de tăiere în cele patru colțuri și semne de registru pe mijlocul laturilor
    for x in (d, L - d):
        for y in (d, H - d):
            sx = -1 if x == d else 1
            sy = -1 if y == d else 1
            forma(scribus.createLine(x + sx * 2, y, x + sx * 8, y), "None", "Black", 0.3)
            forma(scribus.createLine(x, y + sy * 2, x, y + sy * 8), "None", "Black", 0.3)
    for (x, y) in [(L / 2, 5), (L / 2, H - 5), (5, H / 2), (L - 5, H / 2)]:
        semn_registru(x, y)

    x0, lat = 20.0, 170.0
    text(x0, 16, lat, 10, "PLANȘĂ DE TEST PENTRU TIPAR", 20, "K", 0, F_BOLD)
    text(x0, 26, lat, 5, "Liceul Tehnologic „Grigore C. Moisil” Buzău - Producție media, clasa a XII-a",
         8, "K")

    # 1. bara de culori
    text(x0, 36, lat, 5, "1. Bara de culori: cerneluri pure și suprapuneri", 9, "K", 0, F_BOLD)
    bara = ["C", "M", "Y", "K", "M+Y", "C+Y", "C+M", "C+M+Y"]
    explic = ["cyan", "magenta", "galben", "negru", "roșu", "verde", "albastru", "negru din 3"]
    pas = lat / len(bara)
    for i, nume in enumerate(bara):
        forma(scribus.createRect(x0 + i * pas, 42, pas - 1.5, 14), nume)
        text(x0 + i * pas, 57, pas - 1.5, 4, nume, 7, "K", 1, F_BOLD)
        text(x0 + i * pas, 60.5, pas - 1.5, 4, explic[i], 6, "K", 1)

    # 2. scări de ton
    text(x0, 69, lat, 5, "2. Scări de ton (procent de raster)", 9, "K", 0, F_BOLD)
    for rand, nume in enumerate(["C", "M", "Y", "K"]):
        y = 75 + rand * 11
        text(x0, y + 2.5, 6, 5, nume, 9, "K", 0, F_BOLD)
        for i in range(10):
            p = scribus.createRect(x0 + 8 + i * 16.2, y, 15.2, 9)
            forma(p, nume, "K", 0.2)
            scribus.setFillShade((i + 1) * 10, p)
    for i in range(10):
        text(x0 + 8 + i * 16.2, 119.5, 15.2, 4, "%d %%" % ((i + 1) * 10), 6, "K", 1)

    # 3. echilibrul de gri
    text(x0, 128, 80, 5, "3. Echilibrul de gri", 9, "K", 0, F_BOLD)
    g = scribus.createRect(x0, 134, 38, 16)
    forma(g, "K")
    scribus.setFillShade(50, g)
    forma(scribus.createRect(x0 + 38, 134, 38, 16), "Gri CMY")
    text(x0, 151, 38, 4, "K 50 %", 6, "K", 1)
    text(x0 + 38, 151, 38, 4, "C 50  M 40  Y 40", 6, "K", 1)
    text(x0, 155.5, 76, 8, "Cele două câmpuri trebuie să arate la fel. "
         "Dacă cel din dreapta bate în culoare, o cerneală este în exces.", 6, "K")

    # 4. linii fine
    text(x0 + 92, 128, 78, 5, "4. Linii fine (grosime în puncte)", 9, "K", 0, F_BOLD)
    for i, gros in enumerate([0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0]):
        y = 135 + i * 4
        text(x0 + 92, y - 1.8, 10, 4, ("%.2f" % gros).replace(".", ","), 6, "K")
        forma(scribus.createLine(x0 + 103, y, x0 + 136, y), "None", "K", gros)
        negativ = scribus.createRect(x0 + 138, y - 2, 32, 4)
        forma(negativ, "K")
        forma(scribus.createLine(x0 + 140, y, x0 + 168, y), "None", "Hartie", gros)

    # 5. text mic, pozitiv și negativ
    text(x0, 170, lat, 5, "5. Text mic, pozitiv și negativ", 9, "K", 0, F_BOLD)
    forma(scribus.createRect(x0 + 86, 176, 84, 44), "K")
    y = 177.0
    for marime in [4, 5, 6, 7, 8, 10, 12]:
        rand = "%d pt  Țară, școală, învățătură" % marime
        inalt = marime * 0.353 * 1.5 + 0.6
        text(x0, y, 84, inalt, rand, marime, "K")
        text(x0 + 88, y, 80, inalt, rand, marime, "Hartie")
        y += inalt + 0.5

    # 6. steaua Siemens
    text(x0, 226, 80, 5, "6. Steaua Siemens (claritate)", 9, "K", 0, F_BOLD)
    cx, cy, r = x0 + 24, 258.0, 23.0
    raze = 36
    for i in range(raze):
        a1 = math.radians(i * 360.0 / raze)
        a2 = math.radians((i + 0.5) * 360.0 / raze)
        forma(scribus.createPolygon([cx, cy,
                                     cx + r * math.cos(a1), cy + r * math.sin(a1),
                                     cx + r * math.cos(a2), cy + r * math.sin(a2)]), "K")
    text(x0 + 54, 240, 116, 40,
         "Cum se citește planșa\n"
         "1 - cernelurile pure trebuie să fie uniforme, fără dungi.\n"
         "2 - treptele de 10 % și de 90 % trebuie să se deosebească de hârtie, respectiv de plin.\n"
         "3 - griul din trei culori arată cât de echilibrate sunt cernelurile.\n"
         "4, 5 - cea mai subțire linie și cel mai mic text care se mai citesc.\n"
         "6 - pata neclară din centrul stelei arată rezoluția reală a tiparului.",
         7.5, "K")

    scribus.setRedraw(True)
    scribus.docChanged(True)


if __name__ == "__main__":
    main()
