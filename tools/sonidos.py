#!/usr/bin/env python3
"""La musica y los efectos: se ejecuta el motor de sonido del juego (0x8FF4) una vez por interrupcion, a 50 Hz, se apunta
lo que escribe en el PSG y se sintetiza. La musica es una vuelta entera: hasta que el estado de los tres canales se repite, o hasta que acaba.

Uso: sonidos.py carpeta
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partida as P  # noqa: E402

# fichero: su partitura; la musica son tres, y la pide 0x9681
SONIDOS = {"musica": 0x9681, "salto_largo": 0xA4CF, "golpe": 0xA4DF, "paso_escalera": 0xA525, "recoge": 0xA53E, "suelta_bomba": 0xA54A, "bomba_suelo": 0xA55D, "helicoptero_son": 0xA583,
           "tapa": 0xA594, "explosion_son": 0xA5D5, "salto": 0xA5E9, "muerte": 0xAB15, "alarma": 0xAB27, "sin_uso_1": 0xAB37, "sin_uso_2": 0xAB48, "sin_uso_3": 0xAB54, "sin_uso_4": 0xAB60}
CANALES, FIN, TOCA = 0xB169, 0xB1E9, P.R["toca"]


def graba(nombre, tope=50 * 400):
    """([escrituras de cada interrupcion], por cual vuelve a empezar o None)"""
    g = P.partida()
    g.llama(P.R["calla"])                                          # los tres canales, callados
    for _ in range(5):
        g.llama(TOCA)
    if nombre == "musica":
        g.llama(SONIDOS[nombre])
    else:
        g.llama(P.R["pon_canal"], a=0, hl=SONIDOS[nombre])
    g.z.iff = 0
    g.sonidos()
    out, vistos = [], {}
    for k in range(tope):
        e = bytes(g.mem[CANALES:FIN])
        if e in vistos:
            return out, vistos[e]
        vistos[e] = k
        g.llama(TOCA)
        out.append([(r, v) for _t, r, v in g.sonidos() if r < 14])
        if not any(g.mem[CANALES + 25 * c] & 0x80 for c in range(3)):
            return out, None
    raise RuntimeError("no acaba: " + nombre)


def main(d):
    import numpy as np
    from psg_sintesis import MUESTREO, a_mp3, desarrolla, sintetiza
    os.makedirs(d, exist_ok=True)
    for n in SONIDOS:
        cu, v = graba(n)
        todo, fundido = desarrolla(cu, v, hz=50, fundido=4.0)
        w = sintetiza(todo, hz=50, psg0={7: 0xB8})
        if len(w) < MUESTREO:
            w = np.concatenate([w, np.zeros(MUESTREO - len(w), np.int16)])
        a_mp3(w, os.path.join(d, n + ".mp3"), fundido, hz=50)
        print("%-16s %6.2f s, vuelve a %s, %d bytes" % (n, len(cu) / 50, v, os.path.getsize(os.path.join(d, n + ".mp3"))))


if __name__ == "__main__":
    main(sys.argv[1])
