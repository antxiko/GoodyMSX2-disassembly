#!/usr/bin/env python3
"""Los GIF: el juego ejecutado (tools/maquina.py) y las imagenes que pinta el haz, a su ritmo (50 cuadros por segundo, como un MSX2 europeo).

Para llegar a cada escena se escribe en la memoria la situacion de partida; TOCADO dice que en cada una.
Uso: escenas.py carpeta [escena ...]
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partida as P  # noqa: E402

J, R, VUELTA = P.JUGADOR, P.R, P.VUELTA


class Camara:
    def __init__(self, g):
        self.g, self.im, self.t, self.k = g, [], [], 0

    def foto(self):
        i = np.ctypeslib.as_array(self.g.px).reshape(212, 512)[:, ::2]
        if not self.im or (i != self.im[-1]).any():
            self.im.append(i.copy())
            self.t.append(self.k)
        self.k += 1

    def limpia(self):
        self.im, self.t, self.k = [], [], 0

    def cuadros(self, n):
        for _ in range(n):
            self.g.un_cuadro()
            self.foto()

    def hasta(self, *pcs, tope=20000):
        """Hasta que el juego pase por una de esas direcciones."""
        for _ in range(tope):
            r = self.g.un_cuadro(*pcs)
            if r is not None and r in pcs:
                return r
            self.foto()
        raise RuntimeError("no llega a " + " ".join("%04X" % p for p in pcs))

    def vueltas(self, n=1):
        for _ in range(n):
            self.hasta(VUELTA)

    def guarda(self, ruta, cola=1.0):
        """El GIF cuenta en centesimas y un cuadro son dos. Los colores, los de SCREEN 8, con una sola paleta."""
        t = [2 * k for k in self.t] + [2 * self.k + int(100 * cola)]
        usados = np.unique(np.concatenate([np.unique(i) for i in self.im]))
        pal = [v for c in usados for v in ((int(c) >> 3 & 7) * 255 // 7, (int(c) >> 6 & 7) * 255 // 7, (int(c) & 7) * 255 // 7)]
        ims = []
        for i in self.im:
            q = Image.fromarray(np.searchsorted(usados, i).astype(np.uint8), "P").resize((512, 424), Image.NEAREST)
            q.putpalette(pal + [0] * (768 - len(pal)))
            ims.append(q)
        ims[0].save(ruta, save_all=True, append_images=ims[1:], duration=[10 * (b - a) for a, b in zip(t, t[1:])], loop=0, disposal=1, optimize=False)


def _solo(c, *deja):
    """Quita de la sala a todos menos a esos tipos."""
    for f in P.fichas(c.g):
        if f != J and c.g.mem[f + 0x0F] not in deja:
            c.g.mem[f] |= 0x10
    c.vueltas(2)
    for d in (0x24, 0x11, 2):                                # por si alguno ya le habia dado
        c.g.mem[J + d] = 0
    c.limpia()


def _hasta(c, cond, tope=300, cola=20):
    for _ in range(tope):
        c.vueltas()
        if cond():
            break
    else:
        raise AssertionError("no pasa")
    c.vueltas(cola)


def _ve(c, n, x, y, mira=1):
    P.a_sala(c.g, n, x, y, mira)
    P.pon(c.g, J, x, P.en_el_suelo(c.g, x, y))
    c.vueltas(3)
    c.limpia()


def _teclas(c, *pasos):
    for t, n in pasos:
        c.g.tecla(*t)
        c.vueltas(n)
    c.g.tecla()


def _lleva(g, *h):
    for k in range(4):
        g.mem[P.LLEVA + k] = h[3 - k] if k >= 4 - len(h) else 0xFF
    g.llama(R["pinta_herramientas"])


def _llama_a(c, rutina, tipo, tope=4000):
    """Los que entran al azar: se llama a su rutina hasta que sale."""
    for _ in range(tope):
        c.g.llama(rutina)
        f = P.fichas(c.g, tipo)
        if f:
            return f[0]
    raise AssertionError("no sale")


def titulo(c):
    c.cuadros(50 * 26)


def paseo(c):
    _teclas(c, (("derecha",), 10), ((), 6), (("izquierda",), 6), (("arriba",), 2), ((), 14), (("abajo",), 6), ((), 4), (("derecha",), 9), (("derecha", "arriba"), 2), ((), 14))


def escalera(c):
    _ve(c, 20, 30, 15, -1)
    _solo(c)
    _teclas(c, (("return",), 2), ((), 8), (("arriba",), 26), ((), 6), (("abajo",), 26), ((), 6), (("return",), 2), ((), 15))


def ladrillo(c):
    _ve(c, 30, 22, 16, -1)
    _solo(c, 19)
    for f in (6, 14, 22):
        _teclas(c, ((" ",), f), ((), 34))


def tienda(c):
    g = c.g
    g.mem[P.DINERO] = 4
    P.a_sala(g, 66, 5, 14)
    P.pon(g, J, 5, P.en_el_suelo(g, 5, 14))
    g.llama(R["pinta_dinero"])
    c.vueltas(3)
    c.limpia()
    m = P.fichas(g, 28)[0]
    for x, y in ((9, 7), (28, 7), (25, 7), (13, 7)):
        for _ in range(90):
            dx, dy = x + 1 - g.mem[m + 0x0C], y + 1 - g.mem[m + 0x0E]
            if not dx and not dy:
                break
            g.tecla(" ", *([("izquierda" if dx < 0 else "derecha")] if dx else [("arriba" if dy < 0 else "abajo")]))
            c.vueltas()
        g.tecla(" ")
        c.vueltas(4)
        g.tecla()
        c.vueltas(12)


def bolsa(c):
    P.a_sala(c.g, 80, 8, 3)
    P.pon(c.g, J, 5, P.en_el_suelo(c.g, 5, 4))
    c.g.tecla("derecha")
    _hasta(c, lambda: c.g.mem[P.DINERO] > 0, 120, 25)


def montacargas(c):
    _ve(c, 10, 20, 1)
    P.pon(c.g, J, 20, c.g.mem[0xAEDA] - 3)
    _solo(c)
    _teclas(c, (("abajo",), 2), ((), 90), (("abajo",), 2), ((), 25), (("abajo",), 2), ((), 60))


def rubia(c):
    _ve(c, 7, 5, 16)
    c.vueltas(110)


def ladron(c):
    c.g.mem[P.DINERO] = 6
    c.g.llama(R["pinta_dinero"])
    _ve(c, 34, 20, 13)
    _solo(c)
    _llama_a(c, R["sale_ladron"], 30)
    _hasta(c, lambda: not c.g.mem[P.DINERO], 900, 60)


def policia(c):
    _ve(c, 33, 25, 16)
    _solo(c)
    _llama_a(c, R["sale_policia"], 38)
    v = c.g.mem[P.VIDAS]
    _hasta(c, lambda: c.g.mem[P.VIDAS] < v, 900, 25)


def gorila(c):
    _ve(c, 37, 24, 16)
    _solo(c)
    _llama_a(c, R["sale_gorila"], 7)
    v = c.g.mem[P.VIDAS]
    _hasta(c, lambda: c.g.mem[P.VIDAS] < v, 900, 25)


def helicoptero(c):
    _ve(c, 33, 30, 16)
    _solo(c)
    _llama_a(c, R["sale_helicoptero"], 23)
    v = c.g.mem[P.VIDAS]
    _hasta(c, lambda: c.g.mem[P.VIDAS] < v or bool(P.fichas(c.g, 33)), 1500, 60)


def rata(c):
    _ve(c, 25, 20, 16)
    _solo(c)
    _llama_a(c, R["rata_del_cubo"], 37, 60000)
    c.vueltas(90)


def camara(c):
    _ve(c, 48, 18, 9)
    _hasta(c, lambda: bool(P.fichas(c.g, 36)), 900, 90)


def pez(c):
    _ve(c, 57, 13, 8)
    c.vueltas(140)


def agua(c):
    _ve(c, 53, 10, 12)
    _solo(c, 15)
    v = c.g.mem[P.VIDAS]
    c.g.tecla("derecha")
    _hasta(c, lambda: c.g.mem[P.VIDAS] < v, 200, 20)


def estanque(c):
    P.a_sala(c.g, 40, 34, 15)
    c.vueltas(120)


def mansion(c):
    _ve(c, 7, 6, 16)
    _solo(c, 44, 16)
    c.g.tecla("derecha")
    c.vueltas(60)


def tablon(c):
    _ve(c, 58, 3, 8)
    c.vueltas(120)


def banco(c):
    _ve(c, 52, 30, 7)
    c.vueltas(120)


def obras(c):
    _ve(c, 26, 2, 3)
    c.vueltas(110)


def tren(c):
    P.a_sala(c.g, 62, 35, 15)
    _ve(c, 63, 3, 14)
    c.g.tecla("derecha")
    c.cuadros(50 * 14)


def _herramienta(c, n, sala, x, y, ok=True):
    g = c.g
    _lleva(g, n, 2, 5, 1)
    _ve(c, sala, x, y)
    _solo(c)
    g.tecla(" ")
    c.vueltas(3)
    g.tecla()
    c.vueltas(30)


def alicates(c):
    _herramienta(c, 0, 44, 28, 11)
    _teclas(c, (("derecha",), 9), ((), 25))


def se_equivoca(c):
    _herramienta(c, 3, 44, 28, 11)
    c.cuadros(50 * 5)


def calabozo(c):
    _lleva(c.g, 4, 1, 2, 0)
    _ve(c, 82, 10, 14)
    _hasta(c, lambda: c.g.mem[P.SALA] == 65, 400, 20)
    P.pon(c.g, J, 23, 14)
    c.vueltas(4)
    c.g.tecla(" ")
    c.vueltas(3)
    c.g.tecla()
    c.vueltas(12)
    c.g.tecla("izquierda")
    c.vueltas(30)


def _caja(c, bien):
    """Marca las trece ruedas con la mano. Si bien es False, la duodecima se queda una por encima."""
    g = c.g
    _ve(c, 59, 4, 14)
    m = P.fichas(g, 28)[0]
    for k in range(13):
        for _ in range(60):
            if g.mem[P.RUEDA] == k:
                break
            g.tecla(" ", "izquierda" if (g.mem[m + 0x0C] - 5) // 2 > k else "derecha")
            c.vueltas()
        g.tecla(" ")
        c.vueltas(1)
        q = (g.mem[P.CAJA + k] + (0 if bien or k != 11 else 1)) % 10
        for _ in range(60):
            if g.mem[P.MARCADA + k] == q:
                break
            g.tecla(" ", "arriba" if (q - g.mem[P.MARCADA + k]) % 10 < 6 else "abajo")
            c.vueltas()
        g.tecla(" ")
        c.vueltas(1)
    c.vueltas(6)
    g.tecla(" ", "return")
    c.cuadros(6)
    g.tecla()


def caja(c):
    _caja(c, True)
    c.cuadros(50 * 4)


def caja_mal(c):
    _caja(c, False)
    c.cuadros(50 * 6)


def fin_detenido(c):
    _ve(c, 82, 10, 14)
    _hasta(c, lambda: c.g.mem[P.SALA] == 65, 400, 0)
    c.cuadros(50 * 8)


def trampa(c):
    _ve(c, 53, 6, 12)
    _solo(c, 15)
    _teclas(c, ((), 6), (("return", "abajo"), 2), ((), 6), (("derecha",), 74), ((), 6))


SITIO = "la sala y el sitio de Goody"
SOLO = SITIO + ", y se ha quitado a quien estorbaba"
VIENE = SOLO + "; al que viene se le ha llamado con su rutina, que sale al azar"
NADA = "nada"
ESCENAS = {
    "trampa": (P.partida, trampa, SOLO),
    "titulo": (P.titulo, titulo, NADA), "paseo": (P.partida, paseo, NADA), "escalera": (P.partida, escalera, SOLO), "ladrillo": (P.partida, ladrillo, SOLO),
    "tienda": (P.partida, tienda, SITIO + " y cuatro bolsas de dinero"), "bolsa": (P.partida, bolsa, SITIO), "montacargas": (P.partida, montacargas, SOLO),
    "rubia": (P.partida, rubia, SITIO), "ladron": (P.partida, ladron, VIENE + " y seis bolsas de dinero"), "policia": (P.partida, policia, VIENE), "gorila": (P.partida, gorila, VIENE),
    "helicoptero": (P.partida, helicoptero, VIENE), "rata": (P.partida, rata, VIENE), "camara": (P.partida, camara, SITIO), "pez": (P.partida, pez, SITIO),
    "agua": (P.partida, agua, SOLO), "estanque": (P.partida, estanque, SITIO), "mansion": (P.partida, mansion, SOLO), "tablon": (P.partida, tablon, SITIO), "banco": (P.partida, banco, SITIO),
    "obras": (P.partida, obras, SITIO), "tren": (P.partida, tren, SITIO), "alicates": (P.partida, alicates, SOLO + ", y las herramientas"), "se_equivoca": (P.partida, se_equivoca, SOLO + ", y las herramientas"),
    "calabozo": (P.partida, calabozo, SITIO + " y las herramientas"), "caja": (P.partida, caja, SITIO), "caja_mal": (P.partida, caja_mal, SITIO),
    "fin_detenido": (P.partida, fin_detenido, SITIO),
}
TOCADO = {k: v[2] for k, v in ESCENAS.items()}


def main(d, cuales):
    os.makedirs(d, exist_ok=True)
    for n in cuales or ESCENAS:
        monta, juega, _t = ESCENAS[n]
        c = Camara(monta())
        try:
            juega(c)
            print("%-14s %4d imagenes %6.1f s" % (n, len(c.im), c.k / 50), flush=True)
        except (AssertionError, RuntimeError, StopIteration) as e:
            print("MAL", n, repr(e))
        if c.im:
            c.guarda(os.path.join(d, n + ".gif"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
