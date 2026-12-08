# -*- coding: utf-8 -*-
"""
25 - COD DE BARE EAN-13
Primește primele 12 cifre ale unui cod EAN-13, calculează cifra de control
și desenează codul de bare corect: o dată mărit, pentru explicații, și o
dată la mărimea reală (modul 0,33 mm), pe o etichetă de produs.
Prefixul 594 este al României.

Ce învață elevii: structura codului EAN-13, cifra de control, de ce
codul de bare se desenează vectorial, în negru 100 %, cu zone libere.
Rulare: Script > Execute Script... > 25_cod_bare_ean13.py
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

TIP_L = ["0001101", "0011001", "0010011", "0111101", "0100011",
         "0110001", "0101111", "0111011", "0110111", "0001011"]
TIP_G = ["0100111", "0110011", "0011011", "0100001", "0011101",
         "0111001", "0000101", "0010001", "0001001", "0010111"]
TIP_R = ["1110010", "1100110", "1101100", "1000010", "1011100",
         "1001110", "1010000", "1000100", "1001000", "1110100"]
PARITATE = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG",
            "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"]


def cifra_control(c12):
    """Suma cifrelor de pe pozițiile impare + 3 × suma celor de pe pozițiile pare."""
    s = sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(c12))
    return (10 - s % 10) % 10


def module(cod):
    """Șirul celor 95 de module (1 = bară, 0 = spațiu) pentru codul de 13 cifre."""
    par = PARITATE[int(cod[0])]
    bare = "101"
    for i in range(6):
        cifra = int(cod[1 + i])
        bare += TIP_L[cifra] if par[i] == "L" else TIP_G[cifra]
    bare += "01010"
    for i in range(6):
        bare += TIP_R[int(cod[7 + i])]
    return bare + "101"


def cod_bare(x, y, cod, modul):
    """Desenează codul cu colțul stânga-sus al primei bare în (x, y)."""
    inaltime = 69.24 * modul                 # 22,85 mm la modul 0,33 mm
    sir = module(cod)
    de_garda = set(list(range(0, 3)) + list(range(45, 50)) + list(range(92, 95)))
    i = 0
    while i < 95:
        if sir[i] == "1":
            j = i
            while j < 95 and sir[j] == "1":
                j += 1
            h = inaltime + (5 * modul if i in de_garda else 0)
            forma(scribus.createRect(x + i * modul, y, (j - i) * modul, h), "Black")
            i = j
        else:
            i += 1
    marime = modul * 28                       # mărimea cifrelor, în puncte
    yt = y + inaltime + modul
    text(x - 10 * modul, yt, 8 * modul, 14 * modul, cod[0], marime, "Black", 1)
    text(x + 3 * modul, yt, 42 * modul, 14 * modul, cod[1:7], marime, "Black", 1)
    text(x + 50 * modul, yt, 42 * modul, 14 * modul, cod[7:], marime, "Black", 1)


def main():
    c12 = "".join(ch for ch in intreaba("Cod de bare EAN-13",
                                        "Primele 12 cifre ale codului:", "594123456789")
                  if ch.isdigit())
    if len(c12) != 12:
        scribus.messageBox("Cod de bare EAN-13", "Trebuie exact 12 cifre. Folosesc codul de exemplu.")
        c12 = "594123456789"
    control = cifra_control(c12)
    cod = c12 + str(control)

    document(210, 297, 15)
    culoare("Gri", 100, 100, 100)
    culoare("Miere", 235, 170, 30)
    culoare("Maro", 90, 50, 20)
    culoare("Alb", 255, 255, 255)
    scribus.setRedraw(False)

    text(15, 15, 180, 11, "CODUL DE BARE EAN-13", 24, "Black", 0, F_BOLD)
    text(15, 27, 180, 6, "Codul %s  -  mărit de 3 ori" % cod, 11, "Gri")
    cod_bare(60, 42, cod, 0.99)

    # calculul cifrei de control, scris pas cu pas
    impare = [int(c) for c in c12[0::2]]
    pare = [int(c) for c in c12[1::2]]
    s = sum(impare) + 3 * sum(pare)
    text(15, 135, 180, 7, "Cifra de control", 14, "Black", 0, F_BOLD)
    text(15, 144, 180, 34,
         "Suma cifrelor de pe pozițiile impare:  %s = %d\n"
         "Suma cifrelor de pe pozițiile pare:  %s = %d\n"
         "Total:  %d + 3 × %d = %d\n"
         "Cifra de control completează totalul până la multiplul de 10 următor:  %d"
         % (" + ".join(map(str, impare)), sum(impare),
            " + ".join(map(str, pare)), sum(pare),
            sum(impare), sum(pare), s, control), 10, "Black")
    text(15, 176, 180, 12,
         "Structura: prima cifră stabilește tiparul celor 6 cifre din stânga (%s); "
         "barele lungi sunt barele de gardă de la început, mijloc și sfârșit."
         % PARITATE[int(cod[0])], 9, "Gri")

    # eticheta de produs, cu codul la mărimea reală
    text(15, 197, 180, 7, "Pe etichetă, la mărimea reală", 14, "Black", 0, F_BOLD)
    ex, ey = 45.0, 208.0
    forma(scribus.createRect(ex, ey, 120, 62), "Miere", "Maro", 1)
    forma(scribus.createRect(ex + 4, ey + 4, 112, 54), "None", "Maro", 0.5)
    text(ex + 8, ey + 9, 60, 12, "MIERE", 30, "Maro", 0, F_BOLD)
    text(ex + 8, ey + 23, 60, 7, "de salcâm", 15, "Maro")
    text(ex + 8, ey + 44, 60, 6, "400 g  ·  produs în România", 8, "Maro")
    forma(scribus.createRect(ex + 72, ey + 22, 41, 32), "Alb")   # zona liberă din jurul codului
    cod_bare(ex + 77.5, ey + 25, cod, 0.33)

    scribus.setRedraw(True)
    scribus.docChanged(True)
    scribus.statusMessage("EAN-13: %s (cifra de control %d)" % (cod, control))


if __name__ == "__main__":
    main()
