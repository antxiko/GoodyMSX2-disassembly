#!/usr/bin/env python3
"""Las imagenes de la web, dibujadas desde los datos del disco (tools/formatos.py): el mapa, las 85 salas, los personajes y los objetos.

Uso: imagenes.py carpeta
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formatos as F  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

AMARILLO, NEGRO, BLANCO, MORADO = (255, 230, 60), (0, 0, 0), (255, 255, 255), (230, 90, 255)
NOMBRE = {0: "goody", 1: "ladrillo", 4: "herramientas", 5: "lanzador", 6: "fajo", 7: "gorila", 11: "bolsa", 13: "vibora", 14: "policia", 15: "pez", 16: "amarillo", 18: "explosion", 19: "luna",
          20: "rotulos", 21: "jarra", 23: "helicoptero", 24: "camara", 25: "rata", 27: "gota", 28: "mano", 30: "charly", 31: "rubia", 32: "obrero", 34: "bomba", 35: "bola", 39: "pala",
          41: "oficinista", 44: "fantasma"}
HERRAMIENTAS = ("alicates", "taladro", "destornillador", "detonador", "llave", "llave_inglesa", "martillo", "soplete")


def pinta(im, filas, x, y, s=1, tapa=False):
    """Pinta filas de bytes de SCREEN 8; el color 0 deja ver lo de debajo, menos con tapa."""
    for r, f in enumerate(filas):
        for c, b in enumerate(f):
            if b or tapa:
                im.paste(F.RGB[b], (x + c * s, y + r * s, x + c * s + s, y + r * s + s))


def pinta_figura(im, d, x, y, s=1):
    pinta(im, F.dibujo(d)[2], x, y, s)


def sala(n, gente=True, extra=False):
    m = F.decorado(F.sala(n)[0][4])
    im = Image.new("RGB", (240, 160))
    for f in range(F.FILAS):
        for c in range(F.COLUMNAS):
            if m[f][c]:
                pinta(im, F.loseta(m[f][c]), c * 6, f * 8)
    if gente:
        for g in F.sala(n)[1]:
            v, q = F.FIG[g[1]], g[2]
            if g[1] == 20 and n in (63, 68, 71):             # el rotulo de la via lo pone el de la sala de antes (0x8C64)
                q = next(x[2] for x in F.sala(n - 1)[1] if x[1] == 20)
            pinta_figura(im, v[min(q, len(v) - 1)], *F.puntos(g[4] * 256 + g[3], g[6] * 256 + g[5]))
    if extra:                                                # lo que se coge: jarras, bolsas, cifras y herramientas
        for t, base, y0 in ((21, F.JARRAS, 0x20), (11, F.BOLSAS, 0x80)):
            for r, x, y in base:
                if r == n:
                    pinta_figura(im, F.FIG[t][0], *F.puntos(x * 256, y * 256 + y0))
        d = ImageDraw.Draw(im)
        for k, (r, x, y) in enumerate(F.CIFRAS):
            if r == n:
                d.rectangle((x * 6 - 5, y * 8 - 6, x * 6 + 13, y * 8 + 10), fill=AMARILLO, outline=NEGRO)
                d.text((x * 6 + 4, y * 8 + 2), str(k + 1), NEGRO, font=ImageFont.load_default(size=14), anchor="mm")
        for k, o in enumerate(F.PUERTAS):
            if o[0] == n:
                d.rectangle((o[2] * 6, o[3] * 8, (o[2] + o[4]) * 6 - 1, (o[3] + o[5]) * 8 - 1), outline=MORADO, width=2)
                x, y = max(2, min(217, (2 * o[2] + o[4]) * 3 - 10)), (2 * o[3] + o[5]) * 4 - 9
                d.rectangle((x, y, x + 21, y + 19), fill=NEGRO)
                pinta_figura(im, F.FIG[4][k], x + 2, y + 2)
        for r, _m, _t, q, _x, x, _y, y in F.TIENDA:
            if r == n:
                pinta_figura(im, F.FIG[4][q], x * 6, y * 8)
    return im


def salidas(n):
    return {k: v for k, v in zip(("izq", "abajo", "der", "arriba"), F.sala(n)[0]) if v < 85}


PLANO = [("LA GUARIDA Y EL PATIO", "THE HIDEOUT AND THE YARD", ["80 0 1 66 2 3 4 5"]),
         ("LA MANSION", "THE MANSION", [". . . 11 12", ". . . 10 60", "6 7 8 9 13"]),
         ("METRO DE OPERA A GONZO, Y LAS OBRAS", "SUBWAY FROM OPERA TO GONZO, AND THE BUILDING SITE", [". . . . 28 27 29 32", "62 63 64 24 25 26 30 31", "22 23 33"]),
         ("METRO DE GONZO A RETIRO, Y EL PARQUE", "SUBWAY FROM GONZO TO RETIRO, AND THE PARK", ["67 68 69 34 35 36 37 38", "39 40 41 42 43"]),
         ("METRO DE RETIRO A BANCO, Y EL BANCO", "SUBWAY FROM RETIRO TO BANCO, AND THE BANK", ["70 71 72 44 45 46 47 48", "49 50 51 52 53 54"]),
         ("EL SOTANO DEL BANCO Y LAS ALCANTARILLAS", "THE BANK'S CELLAR AND THE SEWERS", [". . 55", ". . 56", "59 58 57 61 73 79 74 17", "19 20 75 15 16 18 76 77", "78 21 14"]),
         ("DETENIDO", "UNDER ARREST", ["65 82"])]


def mapa(idioma="es"):
    k = ("es", "en").index(idioma)
    t = [dict(izq="izq.", der="der.", arriba="arriba", abajo="abajo"), dict(izq="left", der="right", arriba="up", abajo="down")][k]
    W, H, TI = 246, 190, 44
    filas = [f.split() for _a, _b, r in PLANO for f in r]
    assert sorted(int(x) for f in filas for x in f if x != ".") == list(range(81)) + [82]
    im = Image.new("RGB", (8 * W + 6, sum(TI + len(r) * H for *_x, r in PLANO) + 6), (24, 24, 32))
    d, gr, ti, pe = ImageDraw.Draw(im), ImageFont.load_default(size=20), ImageFont.load_default(size=28), ImageFont.load_default(size=15)
    y = 6
    for z in PLANO:
        d.text((8, y + 4), z[k], AMARILLO, font=ti)
        y += TI
        g = [f.split() for f in z[2]]
        en = {int(v): (i, j) for j, f in enumerate(g) for i, v in enumerate(f) if v != "."}
        for n, (i, j) in en.items():
            x, yy = 6 + i * W, y + j * H
            im.paste(sala(n, extra=True), (x, yy))
            d.text((x, yy + 161), str(n), BLANCO, font=gr)
            r = []
            for lado, v in salidas(n).items():
                dx, dy = dict(izq=(-1, 0), der=(1, 0), arriba=(0, -1), abajo=(0, 1))[lado]
                if en.get(v) != (i + dx, j + dy):
                    r.append("%s %d" % (t[lado], v))
            d.text((x + 34, yy + 165), "   ".join(r), AMARILLO, font=pe)
        y += len(g) * H
    return im


def tira(n, s=3):
    v = list(dict.fromkeys(F.FIG[n]))
    v = [d for d in v if F.dibujo(d)[0] > 1]                 # el de un punto por un punto es el de no verse
    an, al = max(F.dibujo(d)[0] for d in v), max(F.dibujo(d)[1] for d in v)
    por = max(1, min(len(v), 900 // ((an + 4) * s)))
    im = Image.new("RGB", ((an + 4) * s * por, (al + 4) * s * -(-len(v) // por)), (70, 70, 110))
    for i, d in enumerate(v):
        pinta_figura(im, d, ((an + 4) * (i % por) + 2) * s, ((al + 4) * (i // por) + 2) * s, s)
    return im


def vram(y0, y1, s=2):
    """Unas lineas de la memoria de video, tal como estan en el disco."""
    im = Image.new("RGB", (256, y1 - y0))
    im.putdata([F.RGB[b] for b in F.V[y0 * 256:y1 * 256]])
    return im.resize((256 * s, (y1 - y0) * s), Image.NEAREST)


def sin_usar():
    """Los rectangulos de la hoja que no pide ningun tipo."""
    u = {d for v in F.FIG.values() for d in v}
    return [d for d in range(F.RECTANGULOS, F.FIN_RECTANGULOS, 4) if d not in u]


def main(c):
    os.makedirs(os.path.join(c, "salas"), exist_ok=True)

    def g(n, im):
        im.quantize(256, dither=Image.Dither.NONE).save(os.path.join(c, n + ".png"), optimize=True)
    for n in range(85):
        g("salas/sala_%02d" % n, sala(n))
    for suf, i in (("", "es"), ("_en", "en")):
        m = mapa(i)
        g("mapa" + suf, m)
        g("mapa%s_peq" % suf, m.resize((m.width // 2, m.height // 2), Image.LANCZOS))
    for n, x in NOMBRE.items():
        g("fig_" + x, tira(n))
    for k, x in enumerate(HERRAMIENTAS):
        i = Image.new("RGB", (80, 72), (70, 70, 110))
        pinta_figura(i, F.FIG[4][k], 4, 4, 4)
        g("her_" + x, i)
    g("pantalla_carga", vram(0, 212))
    g("hoja_losetas", vram(212, 276))
    g("letras", letras())
    i = Image.new("RGB", (240, 40))
    i.putdata([F.RGB[b] for b in F.M[F.MARCADOR:F.MARCADOR + 9600]])
    g("marcador", i.resize((720, 120), Image.NEAREST))
    import partida
    j = partida.titulo()
    j.corre(330)
    j.foto(ya=True).resize((512, 424), Image.NEAREST).save(os.path.join(c, "pantalla_titulo.png"), optimize=True)


def letras(s=3):
    im = Image.new("RGB", (40 * 8 * s // 2, 2 * 10 * s), NEGRO)
    for k, n in enumerate(range(1, 40)):
        pinta(im, F.letra(n), (k % 20) * 8 * s, (k // 20) * 10 * s + s, s, True)
    return im


if __name__ == "__main__":
    main(sys.argv[1])
