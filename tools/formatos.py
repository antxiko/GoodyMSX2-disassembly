#!/usr/bin/env python3
"""Las figuras, los decorados y las salas, leidos del disco (goodymsx2.dsk) igual que los lee el codigo."""
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(RAIZ, "goodymsx2.dsk"), "rb") as _f:
    DISCO = _f.read()
V = DISCO[512:257 * 512]                                     # sectores 1 a 256: la memoria de video entera, en SCREEN 8
M = bytes(0x100) + DISCO[257 * 512:345 * 512]                # sectores 257 a 344: el juego, de 0x0100 a 0xB0FF

DECORADOS, TABLA_DECORADOS, LETRAS, PIEZAS, FIGURAS = 0x0103, 0x1BAA, 0x1C36, 0x2426, 0x3388
TIPOS, SALAS, MARCADOR = 0x38A0, 0x395C, 0x45FC
COLUMNAS, FILAS = 40, 20                                     # losetas de 6 x 8 puntos: 240 x 160


def w(a):
    return M[a] | M[a + 1] << 8


def color(b):
    """Un byte de SCREEN 8 (tres bits de verde, tres de rojo y dos de azul) en RGB."""
    return (b >> 2 & 7) * 255 // 7, (b >> 5) * 255 // 7, (0, 2, 4, 7)[b & 3] * 255 // 7


RGB = [color(b) for b in range(256)]


RECTANGULOS, FIN_RECTANGULOS = 0x3572, 0x37EE


def _figuras():
    """{tipo: [direccion del rectangulo de cada postura]}. Cada lista acaba donde empieza otra, o donde empiezan los rectangulos."""
    ini = [w(FIGURAS + 2 * k) for k in range(46)]
    return {t: [w(a) for a in range(p, min([q for q in ini if q > p] + [RECTANGULOS]), 2)] for t, p in enumerate(ini)}


FIG = _figuras()


def rect(d):
    """El rectangulo d: donde esta en la memoria de video (x, y) y cuanto mide. La hoja empieza en la linea 276."""
    x, y, an, al = M[d:d + 4]
    return x, 256 + (y + 20 & 255), an, al


def dibujo(d):
    """(ancho, alto, [filas de bytes de color, 0 es transparente])"""
    x, y, an, al = rect(d)
    return an, al, [V[(y + j) * 256 + x:(y + j) * 256 + x + an] for j in range(al)]


def loseta(n):
    """Ocho filas de seis bytes: estan a partir de la linea 212 de la memoria de video, ocho por columna."""
    y, x = 212 + (n & 7) * 8, (n >> 3) * 6
    return [V[(y + j) * 256 + x:(y + j) * 256 + x + 6] for j in range(8)]


def letra(n):
    return [M[LETRAS + 48 * n + 6 * j:LETRAS + 48 * n + 6 * j + 6] for j in range(8)]


def decorado(n):
    """El mapa de losetas de un decorado, como lo monta el juego."""
    m = [[0] * COLUMNAS for _ in range(FILAS)]
    p = DECORADOS + w(TABLA_DECORADOS + 2 * n)
    for k in range(M[p]):
        x, y, z = M[p + 1 + 4 * k], M[p + 2 + 4 * k], PIEZAS + w(p + 3 + 4 * k)
        an, al = M[z], M[z + 1]
        for j in range(al):
            for i in range(an):
                v, q = M[z + 2 + j * an + i], (y + j) * COLUMNAS + x + i
                if v and q < FILAS * COLUMNAS:
                    m[q // COLUMNAS][q % COLUMNAS] = v
    return m


def sala(n):
    """([cuatro salidas y el decorado], [los nueve bytes de cada personaje], [rutinas propias])"""
    p = w(SALAS + 2 * n)
    sal, q = list(M[p:p + 5]), p + 6
    gente = [bytes(M[q + 9 * k:q + 9 * k + 9]) for k in range(M[p + 5])]
    q += 9 * len(gente)
    return sal, gente, [w(q + 1 + 2 * k) for k in range(M[q])]


def lista(a, n):
    """Las fichas de n bytes que hay en a, hasta el 0xFF."""
    r = []
    while M[a] != 0xFF:
        r.append(tuple(M[a:a + n]))
        a += n
    return r


CIFRAS = lista(0x3878, 3)                                    # sala, columna y fila, por su puesto en la combinacion
JARRAS = [(M[a], M[a + 2], M[a + 3]) for a in range(0x4493, 0x44C3, 4)]
BOLSAS = [(M[a], M[a + 2], M[a + 3]) for a in range(0x44C4, 0x44E8, 4)]
PUERTAS = [tuple(M[a:a + 6]) for a in range(0x4452, 0x4482, 6)]
TIENDA = [tuple(M[a:a + 8]) for a in range(0x4401, 0x4441, 8)]


def puntos(c, f):
    """Columna y fila, con su fraccion en 256 partes, en puntos: 6 por columna y 8 por fila, como 0xA113 y 0xA123."""
    return (c * 2 >> 8) + (c * 4 >> 8), f * 8 >> 8
