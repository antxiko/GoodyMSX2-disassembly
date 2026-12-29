"""El juego, ejecutado en nuestro emulador (tools/maquina.py). Hacen falta el disco, las tres ROM de un MSX2 (MSX2_ROMS), gcc, numpy y PIL."""
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "tools"))
import numpy as np  # noqa: E402
import escenas as E  # noqa: E402
import formatos as F  # noqa: E402
import partida as P  # noqa: E402
import sonidos  # noqa: E402

J, R, VUELTA = P.JUGADOR, P.R, P.VUELTA


def salta(g, d, a=None):
    """Sigue la partida como si se hubiera llamado a d desde la vuelta principal."""
    g.hasta(VUELTA)
    g.z.sp -= 2
    g.ponw(g.z.sp, VUELTA)
    if a is not None:
        g.z.a = a
    g.z.pc = d


class Dibujos(unittest.TestCase):
    def test_los_decorados(self):
        """Los de las 85 salas, montados por el juego y por formatos.py: 0 losetas distintas."""
        g = P.partida()
        for n in range(85):
            d = F.sala(n)[0][4]
            g.mem[P.DECORADO] = d
            g.llama(R["monta_decorado"])
            self.assertEqual(g.mem[P.MAPA:P.MAPA + 800], bytes(v for f in F.decorado(d) for v in f), n)

    def test_las_salas_en_la_pantalla(self):
        """Las 85, recien pintadas por el juego, contra las imagenes de la web sin gente: 0 puntos distintos."""
        from imagenes import sala
        for n in range(85):
            g = P.partida()
            g.llama(R["quita_figuras"])
            g.mem[P.DECORADO] = F.sala(n)[0][4]
            g.llama(R["monta_decorado"])
            g.llama(R["pinta_cambios"])
            g.llama(R["espera_al_vdp"])
            g.pon(0xD700, 0x18, 0xFE)                         # un bucle vacio: que el juego no siga mientras se mira
            g.z.pc = 0xD700
            v = np.asarray(g.foto())[6:166, 8:248]
            self.assertEqual(int((np.asarray(sala(n, gente=False)) != v).any(axis=2).sum()), 0, n)

    def test_las_figuras(self):
        """El rectangulo de cada dibujo, sacado por el juego y por formatos.py."""
        g = P.partida()
        f = J + 11 * P.LARGO
        for n, r in F.FIG.items():
            for k, d in enumerate(r):
                g.mem[f + 0x0F], g.mem[f + 0x10] = n, k
                g.llama(R["busca_dibujo"], ix=f)
                x, y, an, al = F.rect(d)
                self.assertEqual([g.mem[f + q] for q in range(0x1C, 0x20)], [x, y & 255, an, al], (n, k))


class Reglas(unittest.TestCase):
    def test_empieza(self):
        g = P.partida()
        self.assertEqual([g.mem[a] for a in (P.SALA, P.VIDAS, P.ENERGIA, P.DINERO)], [80, 15, 22, 0])

    def test_el_truco(self):
        """G, O, D e Y a la vez en el titulo: se muere y siguen 15 vidas. La K, en la partida, lo quita."""
        g = P.titulo()
        g.corre(50)
        g.tecla("g", "o", "d", "y")
        g.corre(100)
        g.tecla()
        self.assertEqual(g.mem[0x71B8], 0)
        g.tecla(" ")
        g.hasta(VUELTA)
        g.tecla()
        salta(g, R["pierde_vida"])
        g.hasta(VUELTA)
        self.assertEqual(g.mem[P.VIDAS], 15)
        g.tecla("k")
        P.vueltas(g, 3)
        g.tecla()
        self.assertEqual(g.mem[0x71B8], 0x3D)
        salta(g, R["pierde_vida"])
        g.hasta(VUELTA)
        self.assertEqual(g.mem[P.VIDAS], 14)

    def test_la_trampa(self):
        """RETURN y abajo: 800 pesetas, anda por el agua y cruza la puerta cerrada de la sala 52. RETURN e izquierda: vuelve a morir."""
        for con in (True, False):
            g = P.partida()
            if con:
                g.tecla("return", "abajo")
                P.vueltas(g, 2)
                g.tecla()
                P.vueltas(g, 2)
                self.assertEqual((g.mem[P.SALVO] & 8, g.mem[P.DINERO]), (8, 8))
            P.a_sala(g, 53, 10, 12)
            P.pon(g, J, 10, P.en_el_suelo(g, 10, 12))
            g.tecla("derecha")
            P.vueltas(g, 60)
            self.assertEqual((g.mem[J + 0x0C] > 26, g.mem[P.VIDAS] == 15), (con, con))
            g.tecla()
            P.a_sala(g, 52, 30, 7)
            P.pon(g, J, 30, P.en_el_suelo(g, 30, 7))
            g.tecla("derecha")
            P.vueltas(g, 25)
            self.assertEqual(g.mem[P.SALA], 53 if con else 52)
            if con:
                g.tecla()
                P.vueltas(g, 2)
                g.tecla("return", "izquierda")
                P.vueltas(g, 2)
                self.assertEqual(g.mem[P.SALVO] & 8, 0)

    def test_esc_y_bs(self):
        """El titulo dice ESC, pero la que vuelve al titulo es BS."""
        g = P.partida()
        g.tecla("esc")
        self.assertRaises(RuntimeError, g.hasta, P.TITULO, tope=60)
        g.tecla("bs")
        g.hasta(P.TITULO, tope=60)

    def test_la_combinacion_cambia(self):
        """Sale de una cuenta que no para en el titulo; las trece son cifras."""
        v = set()
        for n in (20, 75, 130):
            g = P.titulo()
            g.corre(n)
            g.llama(R["siembra_combinacion"])
            c = g.mem[P.CAJA:P.CAJA + 13]
            self.assertLess(max(c), 10)
            v.add(c)
        self.assertGreater(len(v), 1)

    def test_la_decimotercera_no_cuenta(self):
        """Hay trece cifras repartidas y trece ruedas, pero la caja solo mira doce."""
        self.assertEqual(len(F.CIFRAS), 13)
        g = P.partida()
        for mal in range(14):
            for k in range(13):
                g.mem[P.MARCADA + k] = (g.mem[P.CAJA + k] & 15) + (k == mal)
            g.llama(R["comprueba_combinacion"])
            self.assertEqual(g.z.f & 1, int(mal < 12), mal)

    def test_cada_cifra_da_una_vida(self):
        g = P.partida()
        P.a_sala(g, 27, 33, 9)
        P.pon(g, J, 33, P.en_el_suelo(g, 33, 9))
        c = E.Camara(g)
        g.tecla("derecha")
        E._hasta(c, lambda: g.mem[P.VIDAS] == 16, 60, 0)

    def test_la_caja_se_abre(self):
        c = E.Camara(P.partida())
        E._caja(c, True)
        c.g.hasta(R["espera_y_titulo"])                       # detras del texto de la quiebra
        self.assertEqual(c.g.mem[P.SALA], 59)

    def test_una_cifra_mal_es_la_carcel(self):
        c = E.Camara(P.partida())
        E._caja(c, False)
        E._hasta(c, lambda: c.g.mem[P.SALA] == 82, 60, 0)

    def test_las_herramientas(self):
        """Cada una abre lo suyo, y con las demas suena la alarma."""
        for n in range(8):
            for h in range(8):
                g = P.partida()
                g.mem[P.LLEVA + 3] = h
                g.mem[P.SALA] = F.M[0x4441 + 2 * n]
                g.llama(R["vale_aqui"], a=h)
                self.assertEqual(g.z.f & 1, int(n != h), (n, h))

    def test_salir_del_calabozo(self):
        c = E.Camara(P.partida())
        E.calabozo(c)
        self.assertLess(c.g.mem[J + 0x0C], 23)
        self.assertEqual(c.g.mem[P.OBSTACULOS + 25], 0)

    def test_energia(self):
        """Un punto cada ocho segundos de 50 interrupciones."""
        g = P.partida()
        g.mem[P.ENERGIA], g.mem[0xAECD] = 22, 8
        for n in range(1, 17):
            g.mem[0xAEC3] |= 0x40
            g.llama(R["gasta_energia"])
            self.assertEqual(g.mem[P.ENERGIA], 22 - n // 8)

    def test_el_tren(self):
        c = E.Camara(P.partida())
        E.tren(c)
        self.assertEqual(c.g.mem[P.SALA], 64)


class Sonido(unittest.TestCase):
    def test_la_musica_vuelve(self):
        cu, v = sonidos.graba("musica")
        self.assertEqual((len(cu), v), (3928, 1576))


class Disco(unittest.TestCase):
    def test_el_arranque_se_pisa(self):
        """La ultima copia cambia su propia instruccion, en 0xC072, y se corta: de 4096 bytes copia 0xF73."""
        g = P.titulo()
        g.arranca()
        g.hasta(P.INICIO)
        self.assertEqual(g.mem[0xC072:0xC074], b"\xAF\xB0")
        self.assertEqual(g.z.b << 8 | g.z.c, 0x1000 - 0xF73)
        P.BASE.pop("titulo"), P.BASE.pop("partida", None)

    def test_el_grabador(self):
        """El programa que quedo al final del disco, ejecutado, escribe un disco identico a este."""
        original, sale = P.graba_un_disco()
        self.assertEqual(original, sale)


class Restos(unittest.TestCase):
    def test_lo_que_no_se_ejecuta(self):
        """En todas las escenas, ni una instruccion de las rutinas que decimos que nadie llama; y las tres de lo que se tira, si."""
        sueltas = {a: n for n, a in R.items() if n.startswith("suelto_")}
        fin = sorted(R.values()) + [0xAB8B]
        for k, (monta, juega, _t) in E.ESCENAS.items():
            g = monta()
            g.apunta.value = 1
            juega(E.Camara(g))
        g.apunta.value = 0
        for a, n in sueltas.items():
            b = next(x for x in fin if x > a)
            self.assertEqual([hex(x) for x in range(a, b) if g.hecho[x] and not (n == "suelto_77C1" and x >= 0x77E2)], [], n)
        for n in ("p_vuela", "p_cae", "p_espera"):
            self.assertTrue(g.hecho[R[n]], n)


if __name__ == "__main__":
    unittest.main()
