# -*- coding: utf-8 -*-
"""
40 - FELICITĂRI CU COD QR PENTRU TOATĂ CLASA
Face câte o felicitare cu cod QR pentru fiecare rând dintr-un fișier CSV
(pentru_cine;de_la_cine;mesaj;tema), câte patru pe o pagină A4, cu linii de
tăiere. Dacă apeși Cancel la alegerea fișierului, folosește lista de exemplu.
Fiecare cod duce la aceeași pagină animată, dar cu alt nume și alt mesaj.
Tema: 1 = brad, 2 = om de zăpadă, 3 = artificii.

Ce învață elevii: documente în serie cu date variabile, coduri QR
generate din date, pregătirea colii pentru tăiere.
Rulare: Script > Execute Script... > 40_felicitari_qr_clasa.py
"""
import math
import random
from urllib.parse import quote_plus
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



# =====================================================================
#  GENERATOR DE COD QR (scris în Python simplu, fără biblioteci)
#  Mod „octeți”, nivel de corecție M (se pot reface aprox. 15 % din
#  module), versiunile 1-15 (cel mult 412 octeți).
# =====================================================================
# pentru fiecare versiune: (octeți de corecție pe bloc, [(număr de blocuri, octeți de date pe bloc), ...])
QR_BLOCURI = {
    1: (10, [(1, 16)]), 2: (16, [(1, 28)]), 3: (26, [(1, 44)]), 4: (18, [(2, 32)]),
    5: (24, [(2, 43)]), 6: (16, [(4, 27)]), 7: (18, [(4, 31)]), 8: (22, [(2, 38), (2, 39)]),
    9: (22, [(3, 36), (2, 37)]), 10: (26, [(4, 43), (1, 44)]), 11: (30, [(1, 50), (4, 51)]),
    12: (22, [(6, 36), (2, 37)]), 13: (22, [(8, 37), (1, 38)]), 14: (24, [(4, 40), (5, 41)]),
    15: (24, [(5, 41), (5, 42)]),
}
# pozițiile reperelor de aliniere
QR_REPERE = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34], 7: [6, 22, 38],
             8: [6, 24, 42], 9: [6, 26, 46], 10: [6, 28, 50], 11: [6, 30, 54], 12: [6, 32, 58],
             13: [6, 34, 62], 14: [6, 26, 46, 66], 15: [6, 26, 48, 70]}

# tabelele corpului Galois GF(256), folosite la codul Reed-Solomon
QR_EXP = [0] * 512
QR_LOG = [0] * 256
_x = 1
for _i in range(255):
    QR_EXP[_i] = _x
    QR_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    QR_EXP[_i] = QR_EXP[_i - 255]


def qr_corectie(date, n):
    """Cei n octeți de corecție Reed-Solomon pentru lista de octeți „date”."""
    gen = [1]
    for i in range(n):                                  # polinomul generator
        urm = [0] * (len(gen) + 1)
        for j, c in enumerate(gen):
            urm[j] ^= c
            if c:
                urm[j + 1] ^= QR_EXP[QR_LOG[c] + i]
        gen = urm
    rest = [0] * n
    for b in date:
        f = b ^ rest[0]
        rest = rest[1:] + [0]
        if f:
            for j in range(n):
                if gen[j + 1]:
                    rest[j] ^= QR_EXP[QR_LOG[gen[j + 1]] + QR_LOG[f]]
    return rest


def qr_bch(valoare, biti, generator):
    """Restul împărțirii folosit la informația de format și de versiune."""
    lung = generator.bit_length()
    v = valoare << (lung - 1)
    while v.bit_length() >= lung:
        v ^= generator << (v.bit_length() - lung)
    return (valoare << (lung - 1)) | v


def qr_matrice(text):
    """Întoarce codul QR al textului ca listă de rânduri cu True (negru) / False (alb)."""
    octeti = list(text.encode("utf-8"))
    # 1. cea mai mică versiune în care încape textul
    for versiune in range(1, 16):
        ec, grupuri = QR_BLOCURI[versiune]
        capacitate = sum(nr * lung for nr, lung in grupuri)
        antet = 12 if versiune < 10 else 20             # 4 biți mod + 8 sau 16 biți lungime
        if len(octeti) * 8 + antet <= capacitate * 8:
            break
    else:
        raise ValueError("Textul este prea lung pentru codul QR (maximum 412 octeți).")

    # 2. șirul de biți: mod, lungime, date, terminator, completare
    biti = [0, 1, 0, 0]
    nb = 8 if versiune < 10 else 16
    biti += [(len(octeti) >> i) & 1 for i in range(nb - 1, -1, -1)]
    for o in octeti:
        biti += [(o >> i) & 1 for i in range(7, -1, -1)]
    biti += [0] * min(4, capacitate * 8 - len(biti))
    biti += [0] * (-len(biti) % 8)
    date = [int("".join(map(str, biti[i:i + 8])), 2) for i in range(0, len(biti), 8)]
    completare = [0xEC, 0x11]
    while len(date) < capacitate:
        date.append(completare[(len(date) - len(biti) // 8) % 2])

    # 3. împărțirea în blocuri, corecția și întrețeserea
    blocuri, corectii, poz = [], [], 0
    for nr, lung in grupuri:
        for _ in range(nr):
            bloc = date[poz:poz + lung]
            poz += lung
            blocuri.append(bloc)
            corectii.append(qr_corectie(bloc, ec))
    sir = []
    for i in range(max(len(b) for b in blocuri)):
        sir += [b[i] for b in blocuri if i < len(b)]
    for i in range(ec):
        sir += [c[i] for c in corectii]

    # 4. matricea și modulele fixe
    n = 17 + 4 * versiune
    m = [[None] * n for _ in range(n)]

    def pune(r, c, v):
        if 0 <= r < n and 0 <= c < n:
            m[r][c] = v

    for (r0, c0) in ((0, 0), (0, n - 7), (n - 7, 0)):   # cele trei repere mari, cu marginea albă
        for r in range(-1, 8):
            for c in range(-1, 8):
                negru = 0 <= r <= 6 and 0 <= c <= 6 and (r in (0, 6) or c in (0, 6) or (2 <= r <= 4 and 2 <= c <= 4))
                pune(r0 + r, c0 + c, negru)
    rep = QR_REPERE[versiune]
    for r0 in rep:                                      # reperele de aliniere (nu și în colțuri)
        for c0 in rep:
            if m[r0][c0] is None:
                for r in range(-2, 3):
                    for c in range(-2, 3):
                        m[r0 + r][c0 + c] = max(abs(r), abs(c)) != 1
    for i in range(8, n - 8):                           # liniile de sincronizare
        if m[6][i] is None:
            m[6][i] = (i % 2 == 0)
        if m[i][6] is None:
            m[i][6] = (i % 2 == 0)
    m[n - 8][8] = True                                  # modulul mereu negru
    # locurile rezervate pentru informația de format (se completează la pasul 6)
    rezervat = [(8, i) for i in range(9)] + [(i, 8) for i in range(9)] + \
               [(8, n - 1 - i) for i in range(8)] + [(n - 1 - i, 8) for i in range(7)]
    for (r, c) in rezervat:
        if m[r][c] is None:
            m[r][c] = False
    if versiune >= 7:                                   # informația de versiune
        v = qr_bch(versiune, 6, 0x1F25)
        for i in range(18):
            bit = bool((v >> i) & 1)
            m[i // 3][n - 11 + i % 3] = bit
            m[n - 11 + i % 3][i // 3] = bit
    fix = [[x is not None for x in rand] for rand in m]

    # 5. așezarea datelor, în zigzag, de la colțul din dreapta-jos
    bsir = []
    for o in sir:
        bsir += [(o >> i) & 1 for i in range(7, -1, -1)]
    k, sus, c = 0, True, n - 1
    while c > 0:
        if c == 6:
            c -= 1
        for r in (range(n - 1, -1, -1) if sus else range(n)):
            for cc in (c, c - 1):
                if not fix[r][cc]:
                    m[r][cc] = bool(bsir[k]) if k < len(bsir) else False
                    k += 1
        sus = not sus
        c -= 2

    # 6. alegerea măștii cu cea mai mică penalizare și informația de format
    masti = [lambda r, c: (r + c) % 2 == 0, lambda r, c: r % 2 == 0, lambda r, c: c % 3 == 0,
             lambda r, c: (r + c) % 3 == 0, lambda r, c: (r // 2 + c // 3) % 2 == 0,
             lambda r, c: (r * c) % 2 + (r * c) % 3 == 0, lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
             lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0]

    def cu_masca(nr):
        q = [[(m[r][c] != masti[nr](r, c)) if not fix[r][c] else m[r][c] for c in range(n)] for r in range(n)]
        f = qr_bch(nr, 5, 0x537) ^ 0x5412               # nivelul M are biții 00
        fb = [bool((f >> i) & 1) for i in range(15)]    # fb[0] = bitul cel mai puțin semnificativ
        for i in range(6):                              # prima copie, lângă reperul din stânga-sus
            q[i][8] = fb[i]
        q[7][8], q[8][8], q[8][7] = fb[6], fb[7], fb[8]
        for i in range(9, 15):
            q[8][14 - i] = fb[i]
        for i in range(8):                              # a doua copie, împărțită între celelalte două repere
            q[8][n - 1 - i] = fb[i]
        for i in range(8, 15):
            q[n - 15 + i][8] = fb[i]
        q[n - 8][8] = True
        return q

    def penalizare(q):
        p = 0
        linii = q + [list(col) for col in zip(*q)]
        for linie in linii:                             # șiruri de 5 sau mai multe module la fel
            lung = 1
            for i in range(1, n):
                if linie[i] == linie[i - 1]:
                    lung += 1
                else:
                    if lung >= 5:
                        p += lung - 2
                    lung = 1
            if lung >= 5:
                p += lung - 2
            s = "".join("1" if x else "0" for x in linie)
            p += 40 * (s.count("10111010000") + s.count("00001011101"))
        for r in range(n - 1):                          # pătrate 2 × 2 de aceeași culoare
            for c in range(n - 1):
                if q[r][c] == q[r][c + 1] == q[r + 1][c] == q[r + 1][c + 1]:
                    p += 3
        negre = sum(sum(1 for x in rand if x) for rand in q)
        p += 10 * (abs(negre * 20 - n * n * 10) // (n * n))
        return p

    return min((cu_masca(i) for i in range(8)), key=penalizare)


def deseneaza_qr(text_qr, x, y, latura, col="Black"):
    """Desenează codul QR al textului într-un pătrat cu latura dată (mm), cu tot cu
    marginea albă de 4 module. Modulele vecine se unesc în dreptunghiuri."""
    q = qr_matrice(text_qr)
    n = len(q)
    mod = latura / float(n + 8)
    piese, deschise = [], {}
    for r in range(n + 1):
        siruri = set()
        if r < n:
            c = 0
            while c < n:
                if q[r][c]:
                    c0 = c
                    while c < n and q[r][c]:
                        c += 1
                    siruri.add((c0, c))
                else:
                    c += 1
        for s in list(deschise):                        # dreptunghiuri care nu mai continuă
            if s not in siruri:
                piese.append((s[0], deschise.pop(s), s[1], r))
        for s in siruri:
            deschise.setdefault(s, r)
    nume = [forma(scribus.createRect(x, y, latura, latura), "White")]
    for (c0, r0, c1, r1) in piese:
        nume.append(forma(scribus.createRect(x + (c0 + 4) * mod, y + (r0 + 4) * mod,
                                             (c1 - c0) * mod, (r1 - r0) * mod), col))
    scribus.groupObjects(nume)
    return n



# ---- felicitarea animată: adresa paginii și desenele comune ----
# Pagina care arată felicitarea. Datele (nume, mesaj) stau după semnul #,
# deci rămân în telefonul celui care scanează și nu ajung la server.
ADRESA = "https://sergiupodoreanu.github.io/lectii-media/felicitare.html"
TEME = {"1": "brad", "2": "om de zăpadă", "3": "artificii"}


def adresa_felicitare(catre, dela, mesaj, tema="1"):
    """Adresa completă care se pune în codul QR."""
    parti = []
    for cheie, valoare in (("c", catre), ("d", dela), ("m", mesaj)):
        valoare = valoare.strip()
        if valoare:
            parti.append(cheie + "=" + quote_plus(valoare, safe=""))
    parti.append("t=" + (tema if tema in TEME else "1"))
    return ADRESA + "#" + "&".join(parti)


def culori_felicitare():
    culoare("Noapte", 14, 30, 72)
    culoare("Noapte2", 28, 63, 122)
    culoare("Auriu", 255, 215, 106)
    culoare("Alb", 255, 255, 255)
    culoare("Rosu", 212, 42, 58)
    culoare("Maro", 107, 66, 38)
    for i, v in enumerate((107, 128, 148, 168)):
        culoare("Brad%d" % i, 15 + 3 * i, v, 60 + 7 * i)


def ninsoare(x, y, w, h, cati, samanta):
    random.seed(samanta)
    for _ in range(cati):
        r = random.uniform(0.3, 1.1)
        forma(scribus.createEllipse(x + random.uniform(2, w - 2), y + random.uniform(2, h - 2), 2 * r, 2 * r), "Alb")


def brad_mic(cx, jos, s):
    """Brad cu stea, cu baza trunchiului la (cx, jos) și înălțimea s (mm)."""
    forma(scribus.createRect(cx - s * 0.06, jos - s * 0.12, s * 0.12, s * 0.12), "Maro")
    for i, (lat, y1, y2) in enumerate(((0.50, 0.12, 0.42), (0.42, 0.34, 0.60), (0.33, 0.54, 0.78), (0.23, 0.74, 0.98))):
        forma(scribus.createPolygon([cx - s * lat, jos - s * y1, cx + s * lat, jos - s * y1, cx, jos - s * y2]),
              "Brad%d" % i)
    random.seed(int(s * 10))
    for _ in range(14):
        h = random.uniform(0.16, 0.85)
        lat = 0.5 * (1 - (h - 0.12) / 0.9) * 0.8
        r = s * 0.02
        forma(scribus.createEllipse(cx + random.uniform(-lat, lat) * s - r, jos - h * s - r, 2 * r, 2 * r),
              random.choice(["Auriu", "Rosu", "Alb"]))
    pct = []
    for i in range(10):
        u = math.radians(i * 36 - 90)
        q = s * (0.08 if i % 2 == 0 else 0.035)
        pct += [cx + q * math.cos(u), jos - s + q * math.sin(u)]
    forma(scribus.createPolygon(pct), "Auriu")

EXEMPLU = [
    ("Maria", "Andrei", "Sărbători cu zăpadă, colinde și multe bucurii!", "1"),
    ("Ioana", "Mihai", "Să ai o vacanță de poveste!", "2"),
    ("doamna dirigintă", "clasa a XII-a A", "Vă mulțumim pentru răbdare. La mulți ani!", "3"),
    ("bunica", "Elena", "Abia aștept cozonacul tău. Te iubesc!", "1"),
    ("Radu", "Cristi", "Să ne vedem la săniuș!", "2"),
]


def citeste_csv(cale):
    lista = []
    with open(cale, encoding="utf-8-sig") as f:
        for linie in f:
            p = [c.strip() for c in linie.rstrip("\n").split(";")]
            if len(p) >= 2 and p[0] and p[0].lower() not in ("pentru_cine", "pentru"):
                p += ["", ""]
                lista.append((p[0], p[1], p[2][:120], p[3] or "1"))
    return lista


def felicitare(x, y, w, h, catre, dela, mesaj, tema, nr):
    """O felicitare în dreptunghiul dat (105 × 148,5 mm)."""
    forma(scribus.createRect(x, y, w, 56), "Noapte")
    ninsoare(x, y, w, 50, 45, nr + 1)
    forma(scribus.createEllipse(x + w - 42, y + 44, 60, 22), "Alb")
    forma(scribus.createRect(x, y + 55, w, 2), "Alb")
    brad_mic(x + w - 20, y + 53, 38)
    text(x + 6, y + 12, w - 44, 9, "Crăciun fericit,", 15, "Alb", 0, F_BOLD)
    text(x + 6, y + 22, w - 44, 22, catre + "!", 19, "Auriu", 0, F_BOLD)
    latura = 58.0
    deseneaza_qr(adresa_felicitare(catre, dela, mesaj, tema), x + (w - latura) / 2, y + 62, latura, "Noapte")
    text(x + 5, y + 122, w - 10, 6, "Scanează codul cu camera telefonului", 9, "Noapte", 1, F_BOLD)
    text(x + 5, y + 129, w - 10, 5, "și felicitarea ta prinde viață", 8, "Noapte", 1)
    text(x + 5, y + 137, w - 10, 6, "cu drag, " + dela, 11, "Rosu", 1, F_BOLD)


def main():
    cale = scribus.fileDialog("Lista (CSV: pentru_cine;de_la_cine;mesaj;tema) - Cancel = exemplu",
                              "Fișiere CSV (*.csv *.txt)")
    lista = citeste_csv(cale) if cale else EXEMPLU
    if not lista:
        scribus.messageBox("Felicitări cu QR", "Nu am găsit niciun rând în fișier.")
        return

    L, H = 210.0, 297.0
    document(L, H, 0)
    linii_sablon()
    culori_felicitare()
    scribus.setRedraw(False)
    scribus.progressTotal(len(lista))

    w, h = L / 2, H / 2
    sarite = []
    for nr, (catre, dela, mesaj, tema) in enumerate(lista):
        loc = nr % 4
        if loc == 0 and nr > 0:
            scribus.newPage(-1)
        try:
            felicitare((loc % 2) * w, (loc // 2) * h, w, h, catre, dela, mesaj, tema, nr)
        except ValueError:
            sarite.append(catre)
        if loc == 3 or nr == len(lista) - 1:           # liniile de tăiere, peste desen
            taiere([w, 0, w, H])
            taiere([0, h, L, h])
        scribus.progressSet(nr + 1)

    scribus.progressReset()
    scribus.gotoPage(1)
    scribus.setRedraw(True)
    scribus.docChanged(True)
    if sarite:
        scribus.messageBox("Felicitări cu QR", "Mesaj prea lung, fără cod QR la: " + ", ".join(sarite))
    scribus.statusMessage("Gata: %d felicitări pe %d pagini." % (len(lista), (len(lista) + 3) // 4))


if __name__ == "__main__":
    main()
