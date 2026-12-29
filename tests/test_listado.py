"""Lo que dicen los listados, comprobado sin ejecutar el juego. Sin numpy ni PIL."""
import glob
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "tools"))
import formatos as F  # noqa: E402
import monta  # noqa: E402

ORG = {"arranque": 0xC000, "viejo": 0xC000, "juego": 0x0100}


def lee(*p):
    with open(os.path.join(RAIZ, *p), encoding="utf-8") as f:
        return f.read()


def crudo(m):
    with open(os.path.join(RAIZ, "work", m + ".raw"), "rb") as f:
        return f.read()


class Disquete(unittest.TestCase):
    def test_el_disco_se_monta(self):
        """Con los trozos sale el disco original. make verify lo hace con lo reensamblado."""
        d = tempfile.mkdtemp(dir=os.path.join(RAIZ, "work"))
        try:
            for m in ORG:
                with open(os.path.join(d, m + ".bin"), "wb") as f:
                    f.write(crudo(m))
            self.assertEqual(hashlib.sha1(monta.disco(d)).hexdigest(), "2032c20d3d9031864ec3226ad0a633122f1a65b0")
        finally:
            shutil.rmtree(d)


class Listados(unittest.TestCase):
    def test_todo_explicado(self):
        for m, org in ORG.items():
            n = len(crudo(m))
            hecho = bytearray(n)
            for k, a, b in json.loads(lee("work", m + ".trace.json"))["blocks"]:
                if k == "c":
                    hecho[a - org:b - org] = b"\1" * (b - a)
            for ln in lee("src", m + ".notes").splitlines():
                if ln.startswith("D "):
                    a, b = (int(x, 0) for x in ln.split()[1:3])
                    hecho[max(0, a - org):b - org] = b"\1" * (min(b, org + n) - max(a, org))
            self.assertEqual(hecho.count(0), 0, m)

    def test_el_liston(self):
        """El de la serie: 40 % de instrucciones comentadas como minimo, y 0 rutinas flojas."""
        import subprocess
        for m in ORG:
            t = subprocess.run([sys.executable, os.path.join(RAIZ, "tools", "densidad.py"), os.path.join(RAIZ, "src", m + ".asm")], capture_output=True, text=True, check=True).stdout
            self.assertGreaterEqual(float(re.search(r"([0-9.]+) %\s*$", t)[1]), 40.0, m)
            self.assertRegex(t, r"---- 0 rutinas por debajo del 10 %")

    def test_los_comentarios_dicen_algo(self):
        """Ninguno se queda en "vuelve", "lo aparta" o "avanza en la tabla"."""
        import contexto
        for m in ORG:
            t = [ln.split(" ", 2)[2] for ln in lee("src", m + ".notes").splitlines() if ln.startswith("C ")]
            self.assertEqual([x for x in t if contexto.generico(x) or x == contexto.PONE], [], m)

    def test_ninguna_rutina_llamada_sin_nombre(self):
        for m in ORG:
            self.assertEqual(re.findall(r"call L_[0-9A-F]{4}", lee("src", m + ".asm")), [], m)

    def test_segunda_linea(self):
        for m in ORG:
            self.assertRegex(lee("src", m + ".asm").splitlines()[1], r"^; GOODY - MSX2 \(Opera Soft\) - ")

    def test_nada_de_mas(self):
        self.assertEqual({os.path.basename(x)[:-4] for x in glob.glob(os.path.join(RAIZ, "src", "*.asm"))}, set(ORG))

    def test_nada_de_otros_juegos(self):
        malos = ["guillermo" + " tell", "living" + "stone", "last" + " mission", "pooga" + "boo", "gonz" + "zalezz", "cor" + "sarios", "cosa " + "nostra", "cosmic" + " sheriff", "turbo" + " girl", "mega" + "nova", "phan" + "tis", "hun" + "dra", "nona" + "med", "con" + "sola"]
        for f in glob.glob(os.path.join(RAIZ, "src", "*")) + glob.glob(os.path.join(RAIZ, "tools", "*.*")) + [os.path.join(RAIZ, "Makefile")]:
            if os.path.isfile(f) and "contenido_web" not in f and not f.endswith("z80msx.dll"):
                with open(f, encoding="utf-8", errors="replace") as h:
                    t = h.read().lower()
                for x in malos:
                    self.assertNotRegex(t, r"\b%s\b" % re.escape(x), os.path.basename(f))


class Datos(unittest.TestCase):
    def test_salas(self):
        """85 fichas, 164 personajes en ellas (dos son el logotipo) y 70 decorados"""
        self.assertEqual(sum(len(F.sala(n)[1]) for n in range(85)), 164)
        self.assertEqual(sum(g[1] == 3 for n in range(85) for g in F.sala(n)[1]), 2)
        self.assertLess(max(F.sala(n)[0][4] for n in range(85)), 70)

    def test_lo_que_se_recoge(self):
        """13 cifras, 12 jarras, 9 bolsas y 8 herramientas; cada herramienta, su sala y su puerta."""
        self.assertEqual((len(F.CIFRAS), F.M[0x4492], F.M[0x44C3]), (13, 12, 9))
        self.assertEqual([c[0] for c in F.CIFRAS], [1, 13, 15, 46, 26, 27, 32, 37, 43, 55, 57, 58, 78])
        self.assertEqual([F.M[0x4441 + 2 * k] for k in range(8)], [p[0] for p in F.PUERTAS])
        self.assertEqual([t[0] for t in F.TIENDA], [66] * 8)

    def test_el_truco(self):
        """Las teclas de la lista 0xA4A8: G, O, D, Y."""
        nombre = {(3, 0x10): "G", (4, 0x10): "O", (3, 2): "D", (5, 0x40): "Y"}
        self.assertEqual(F.M[0xA4A8], 4)
        self.assertEqual({nombre[F.M[0xA4AA + 2 * k], F.M[0xA4A9 + 2 * k]] for k in range(4)}, set("GODY"))

    def test_doce_y_no_trece(self):
        """ld b,12 en comprueba_combinacion"""
        self.assertEqual(F.M[0x8A5B:0x8A5D], b"\x06\x0c")

    def test_efectos_sin_uso(self):
        t = lee("src", "juego.asm")
        for d in ("0ab37h", "0ab48h", "0ab54h", "0ab60h"):
            self.assertIsNone(re.search(r"\tld .*%s" % d, t), d)

    def test_la_memoria_que_sobra(self):
        """El final del disco es el juego otra vez, desde 0xA200, y el grabador; el resto, vacio."""
        d = F.DISCO
        self.assertEqual(d[345 * 512:353 * 512 - 256], F.M[0xA200:0xB100])
        self.assertEqual(set(d[353 * 512:]), {0xE5})


if __name__ == "__main__":
    unittest.main()
