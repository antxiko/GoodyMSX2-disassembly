#!/usr/bin/env python3
"""EL CONTENIDO de la web de este juego: lo unico que es de este juego. Las cifras las comprueba tests/test_web.py."""

NOMBRE = 'Goody (MSX2)'
EDITOR = 'Opera Soft'
ANIO = 1988
REPOSITORIO = 'https://github.com/antxiko/GoodyMSX2-disassembly'
SHA1 = '2032c20d3d9031864ec3226ad0a633122f1a65b0'
TAM = 45824
CODIGO = 14562
DATOS = 31262
RUTINAS = 820
INSTRUCCIONES = 6868
COMENTARIOS = 6825


def densidad(idioma):
    """El porcentaje comentado, con la coma o el punto de cada idioma."""
    d = "%.1f" % (100.0 * COMENTARIOS / INSTRUCCIONES)
    return d.replace(".", ",") if idioma == "es" else d


PIE_LEGAL = {'es': '<em>Goody (MSX2)</em> es un juego de Opera Soft de 1988 para MSX. Todos los derechos sobre el juego siguen siendo de sus '
       'titulares. Este trabajo es de preservaci&oacute;n, estudio y documentaci&oacute;n, y la imagen del original no se '
       'distribuye.',
 'en': '<em>Goody (MSX2)</em> is a 1988 Opera Soft game for the MSX. All rights in the game remain with their holders. This is '
       'preservation, study and documentation work, and the image of the original is not distributed.'}

PORTADA = {'es': {'titulo': 'Goody (MSX2) - desensamblado comentado',
        'claim': 'El ladr&oacute;n de Opera, ahora con <b>256 colores</b>. Aqu&iacute; est&aacute; <b>el mapa entero</b>, con '
                 'las trece cifras de la caja y qu&eacute; abre cada puerta. Y sus secretos: <b>dos teclas que quitan las '
                 'paredes y la muerte</b>, y <b>el programa con el que Opera grababa los discos</b>, olvidado dentro del '
                 'disquete.',
        'ficha': ['Opera Soft - <b>1988</b>',
                  '<b>85</b> salas y <b>13</b> cifras',
                  '<b>disquete</b>',
                  '<b>MSX2</b>',
                  'Volcado <b>2032c20d...</b>'],
        'aviso': '<b>Aqu&iacute; no hay capturas de otro emulador.</b> Cada imagen sale de <b>los datos del disquete</b> o de '
                 '<b>ejecutarlo</b> en un emulador nuestro. A muchas escenas se llega escribiendo en la memoria la sala y el '
                 'sitio de Goody.'},
 'en': {'titulo': 'Goody (MSX2) - commented disassembly',
        'claim': "Opera's thief, now in <b>256 colours</b>. Here is <b>the whole map</b>, with the safe's thirteen digits and "
                 'what opens each door. And its secrets: <b>two keys that take away walls and death</b>, and <b>the program '
                 'Opera used to record the disks</b>, forgotten inside the disk itself.',
        'ficha': ['Opera Soft - <b>1988</b>',
                  '<b>85</b> rooms and <b>13</b> digits',
                  '<b>disk</b>',
                  '<b>MSX2</b>',
                  'Dump <b>2032c20d...</b>'],
        'aviso': "<b>There are no screenshots from another emulator here.</b> Every picture comes from <b>the disk's own "
                 'data</b> or from <b>running it</b> on an emulator of ours. Many scenes are reached by writing the room and '
                 "Goody's position into memory."}}

PAGINAS = [[('THE-GAME.html',
   'EL-JUEGO.html',
   'The game',
   'El juego',
   'the keys, the bricks and the ladder',
   'las teclas, los ladrillos y la escalera'),
  ('HOW-TO-WIN.html',
   'COMO-SE-GANA.html',
   'How to win',
   'C&oacute;mo se gana',
   'the shop, the doors, the safe and the ending',
   'la ferreter&iacute;a, las puertas, la caja y el final'),
  ('THE-MAPS.html',
   'LOS-MAPAS.html',
   'The maps',
   'Los mapas',
   'the whole city, with the thirteen digits',
   'la ciudad entera, con las trece cifras'),
  ('THE-DRAWINGS.html',
   'LOS-DIBUJOS.html',
   'The drawings',
   'Los dibujos',
   'Goody and those who are after him',
   'Goody y los que van detr&aacute;s'),
  ('THE-SOUND.html',
   'EL-SONIDO.html',
   'The sound',
   'El sonido',
   'the music, twelve effects and four that never play',
   'la m&uacute;sica, doce efectos y cuatro que no suenan nunca'),
  ('THE-TEXTS.html',
   'LOS-TEXTOS.html',
   'The texts',
   'Los textos',
   'everything it writes, translated',
   'todo lo que escribe, traducido'),
  ('THE-TWO-VERSIONS.html',
   'LAS-DOS-VERSIONES.html',
   'The two versions',
   'Las dos versiones',
   'what changes from the 1987 tape',
   'en qu&eacute; cambia de la cinta de 1987')],
 [('SECRETS-AND-BUGS.html',
   'SECRETOS-Y-FALLOS.html',
   'Secrets and bugs',
   'Secretos y fallos',
   "no walls, no deaths and Opera's disk recorder",
   'sin paredes ni muertes, y el grabador de discos de Opera')],
 [('UNDER-THE-HOOD.html',
   'POR-DENTRO.html',
   'Under the hood',
   'Por dentro',
   'the disk and how it draws',
   'el disquete y c&oacute;mo dibuja')]]

VIEJAS = {}

LOGOTIPO = 'pantalla_carga.png'
