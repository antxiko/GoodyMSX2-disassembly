#!/usr/bin/env python3
"""Saca del disco sus piezas y vuelve a montar el disco, byte a byte, con lo reensamblado.

    monta.py extrae          work/arranque.raw, work/imagen.raw, work/juego.raw y work/viejo.raw
    monta.py monta CARPETA   el disco, con los .bin de esa carpeta (arranque, juego y viejo) y la imagen de la memoria de video

El disco no tiene ficheros. Va por sectores de 512 bytes:
    0          el arranque, que se ejecuta en 0xC01E
    1 a 256    la memoria de video entera, 128 KB: el dibujo de la carga, las losetas y los personajes
    257 a 344  el juego, de 0x0100 a 0xB0FF
    345 a 352  otra vez lo que hay de 0xA200 a 0xB0FF y, en los 256 bytes ultimos, el programa con el que se grababa el disco
    353 a 719  sin usar: 0xE5
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
DISCO, W = os.path.join(RAIZ, "goodymsx2.dsk"), os.path.join(RAIZ, "work")
ORG = 0x0100
TROZOS = {"arranque": (0, 0x200), "imagen": (0x200, 0x20000), "juego": (0x20200, 0xB000), "viejo": (0x2C100, 0x100)}


def lee(f):
    with open(f, "rb") as g:
        return g.read()


def extrae():
    d = lee(DISCO)
    for n, (a, t) in TROZOS.items():
        with open(os.path.join(W, n + ".raw"), "wb") as g:
            g.write(d[a:a + t])


def disco(c):
    p = {n: lee(os.path.join(c, n + ".bin")) for n in ("arranque", "juego", "viejo")}
    p["imagen"] = lee(os.path.join(W, "imagen.raw"))
    for n, (_a, t) in TROZOS.items():
        assert len(p[n]) == t, (n, len(p[n]), t)
    d = p["arranque"] + p["imagen"] + p["juego"] + p["juego"][0xA200 - ORG:] + p["viejo"]
    return d + b"\xE5" * (720 * 512 - len(d))


def monta(c):
    igual = disco(c) == lee(DISCO)
    print("  goodymsx2.dsk: %d bytes, %s" % (720 * 512, "IDENTICO al original" if igual else "DISTINTO"))
    return 0 if igual else 1


if __name__ == "__main__":
    sys.exit(monta(sys.argv[2]) if sys.argv[1] == "monta" else extrae())
