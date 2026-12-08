# -*- coding: utf-8 -*-
"""
21 - CATALOG DE FONTURI (SPECIMEN TIPOGRAFIC)
Parcurge fonturile instalate pe calculator și scrie cu fiecare același
text de probă, cu diacriticele românești. Se vede imediat care fonturi
au ă, â, î, ș, ț și care nu.

Ce învață elevii: familii de fonturi, importanța diacriticelor corecte,
parcurgerea unei liste și paginarea automată.
Rulare: Script > Execute Script... > 21_specimen_fonturi.py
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

PE_PAGINA = 18


def main():
    proba = intreaba("Specimen de fonturi", "Textul de probă:",
                     "Școala țărănească și învățătură - ăâîșț ĂÂÎȘȚ 0123456789")
    try:
        maxim = int(intreaba("Specimen de fonturi",
                             "Câte fonturi să afișez (0 = toate):", 54))
    except ValueError:
        maxim = 54
    filtru = intreaba("Specimen de fonturi",
                      "Numai fonturile care conțin textul (gol = toate):", " ").strip().lower()

    fonturi = [f for f in scribus.getFontNames() if filtru in f.lower()]
    if maxim > 0:
        fonturi = fonturi[:maxim]
    if not fonturi:
        scribus.messageBox("Specimen de fonturi", "Niciun font nu corespunde filtrului.")
        return

    document(210, 297, 12)
    culoare("Gri", 110, 110, 110)
    culoare("Accent", 200, 40, 40)
    scribus.setRedraw(False)
    scribus.progressTotal(len(fonturi))

    pagini = (len(fonturi) + PE_PAGINA - 1) // PE_PAGINA
    for nr, font in enumerate(fonturi):
        pozitie = nr % PE_PAGINA
        if pozitie == 0:
            if nr > 0:
                scribus.newPage(-1)
            text(12, 10, 140, 9, "CATALOG DE FONTURI", 18, "Black", 0, F_BOLD)
            text(150, 12, 48, 6, "pagina %d din %d" % (nr // PE_PAGINA + 1, pagini),
                 8, "Gri", 2)
            forma(scribus.createLine(12, 21, 198, 21), "None", "Accent", 1.5)
        y = 25 + pozitie * 14.5
        text(12, y, 186, 4, "%d.  %s" % (nr + 1, font), 6.5, "Gri")
        try:
            text(12, y + 4, 186, 9, proba, 15, "Black", 0, font)
        except Exception:
            text(12, y + 4, 186, 9, "(fontul nu poate fi folosit)", 9, "Accent")
        forma(scribus.createLine(12, y + 13.5, 198, y + 13.5), "None", "Gri", 0.2)
        scribus.progressSet(nr + 1)

    scribus.progressReset()
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)
    scribus.statusMessage("Gata: %d fonturi pe %d pagini." % (len(fonturi), pagini))


if __name__ == "__main__":
    main()
