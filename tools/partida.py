#!/usr/bin/env python3
"""Lo que hace falta para llevar la partida a una escena: variables, fichas y salas (los nombres, en src/variables_juego.txt)."""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from maquina import Maquina  # noqa: E402

INICIO, VUELTA, TITULO = 0x0100, 0x6D9A, 0x6CDB              # donde entra el arranque, la vuelta principal y el paseo del titulo
MAPA, VIDAS, DECORADO, SALA, ENERGIA, FUERZA, DINERO, LLEVA, AVISOS, SALVO = 0xAB8B, 0xAEC4, 0xAEC5, 0xAEC6, 0xAECE, 0xAED0, 0xAED3, 0xAEAB, 0xAED4, 0xAEAF
CAJA, MARCADA, RUEDA, TIENDA, OBSTACULOS, MONTACARGAS = 0xAEB0, 0xB11D, 0xB12B, 0xB203, 0xB244, 0xB132
JUGADOR, LARGO = 0xAF47, 0x27
COLUMNAS, FILAS = 40, 20
BASE = {}


def nombres():
    """{nombre: direccion} de las rutinas de src/juego.mano"""
    with open(os.path.join(os.path.dirname(AQUI), "src", "juego.mano"), encoding="utf-8") as f:
        return {p[2]: int(p[1], 16) for p in (x.rstrip("\n").split(" ", 3) for x in f) if p[0] == "L"}


R = nombres()


def _base(n, f):
    if n not in BASE:
        g = f()
        g.tecla()
        BASE[n] = g.guarda()
    g = BASE["g"]
    g.repon(BASE[n])
    g.tecla()
    return g


def titulo():
    """El juego recien arrancado, en el titulo. Solo hay una maquina a la vez."""
    def f():
        g = BASE["g"] = BASE.get("g") or Maquina(ciega=False)
        g.arranca()
        g.hasta(TITULO)
        return g
    return _base("titulo", f)


def partida():
    """El principio de la partida, en la sala 80."""
    def f():
        g = titulo()
        g.corre(100)
        g.tecla(" ")
        g.hasta(VUELTA)
        g.tecla()
        vueltas(g, 10)
        return g
    return _base("partida", f)


def vueltas(g, n=1):
    for _ in range(n):
        g.hasta(VUELTA)


def fichas(g, tipo=None):
    r = [JUGADOR + LARGO * k for k in range(12) if g.mem[JUGADOR + LARGO * k] & 0x80]
    return [f for f in r if tipo is None or g.mem[f + 0x0F] == tipo]


def pon(g, f, x=None, y=None, esconde=True):
    """Lleva la ficha a esa columna y esa fila. Antes la esconde, como hace el juego al morir (0x71D3): asi se borra de donde estaba."""
    if esconde:
        g.mem[f] |= 0x20
        g.llama(R["dibuja_fichas"])
        g.mem[f] = g.mem[f] & 0xDF | 0x40
    if x is not None:
        g.mem[f + 0x0B], g.mem[f + 0x0C] = 0, x
        g.mem[f + 3], g.mem[f + 4] = 0, x
    if y is not None:
        g.mem[f + 0x0D], g.mem[f + 0x0E] = 0, y
        g.mem[f + 5], g.mem[f + 6] = 0, y


def a_sala(g, n, x, y, mira=1):
    """Pone a Goody en X, Y y monta la sala n con las rutinas del juego (lo que hace pasa_sala desde 0x74D7)."""
    j = JUGADOR
    g.llama(R["quita_figuras"])
    g.mem[SALA] = n
    pon(g, j, x, y, False)
    g.mem[j] = 0xC0
    for d in (0x24, 0x11, 2, 0x14):
        g.mem[j + d] = 0
    g.mem[j + 0x13] = mira & 255
    g.llama(0x74D7)
    vueltas(g, 2)


def en_el_suelo(g, x, y, alto=3):
    """La fila mas cercana a Y en la que una figura de esa altura pisa suelo en X."""
    m = [g.mem[MAPA + COLUMNAS * f:MAPA + COLUMNAS * f + COLUMNAS] for f in range(FILAS)]

    def solido(f, c):
        return f < FILAS and 0 < m[f][min(c, COLUMNAS - 1)] < 0x4E
    r = [f for f in range(0, 18) if (solido(f + alto, x) or solido(f + alto, x + 1)) and not any(solido(f + k, x) or solido(f + k, x + 1) for k in range(alto))]
    return min(r, key=lambda f: abs(f - y)) if r else y


def graba_un_disco():
    """Ejecuta el grabador que quedo en el disco (src/viejo.asm), con el juego y la memoria de video cargados y un disco vacio. Devuelve el disco que sale."""
    g = BASE["g"] = BASE.get("g") or Maquina(ciega=False)
    BASE.clear()
    BASE["g"] = g
    g.arranca()
    d = g.imagen()
    g.hasta(INICIO)
    g.pon(0x0100, *d[257 * 512:257 * 512 + 0xAF00])         # el juego, sin lo que el arranque pisa al acabar
    g.pon(0xC300, *d[:512])                                  # el sector de arranque que hay que grabar
    g.pon(0xC000, *d[353 * 512 - 256:353 * 512])             # el grabador
    g.mete(b"\xE5" * len(d))
    g.tecla(" ")
    g.z.pc, g.z.f = 0xC01E, g.z.f | 1
    g.hasta(0xC02E)                                          # ha visto el espacio
    g.tecla()
    g.hasta(0xC01F)                                          # ha acabado y espera otro disco
    return d, g.imagen()
