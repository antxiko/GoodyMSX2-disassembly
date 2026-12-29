# Por dentro

## Las cifras

| | |
|---|---|
| Volcado | sha1 `2032c20d3d9031864ec3226ad0a633122f1a65b0` |
| Bytes en los listados | 45.824 |
| Código | 14.562 bytes |
| Datos, todos con nombre | 31.262 bytes |
| Instrucciones | 6.868, comentadas 6.825: el 99,4 % |

Reensamblados los listados, y con los dibujos, sale **el disquete entero, byte a byte**.

A mano van los nombres de las rutinas, de las variables y de los datos, y unos 2.000 comentarios: los de las rutinas de dibujo y el arranque, y los que ya se habían escrito para la versión de MSX1 y aquí valen. El resto, más de dos tercios, los escribe un programa nuestro a partir de los nombres.

## El disquete

No tiene ficheros. Va por sectores:

| Sectores | |
|---|---|
| 0 | `arranque.asm`: lo carga todo y salta al juego |
| 1 a 256 | la memoria de vídeo entera, 128 KB: la pantalla de carga, las losetas y los personajes |
| 257 a 344 | `juego.asm`, de 0x0100 a 0xB0FF |
| 345 a 352 | lo de más: otra copia del final del juego y `viejo.asm`, el que grababa los discos |
| 353 a 719 | vacíos |

## La pantalla

Todos los dibujos están ya en la memoria de vídeo, en la parte que no se ve. El programa no pinta puntos: le pide al chip que **copie rectángulos** de un sitio a otro.

Para que nada parpadee, cada figura se monta aparte, en una mesa que tampoco se ve, donde caben **57 por 55 puntos**: primero el fondo, luego las losetas y luego los personajes. Cuando está, se copia a la pantalla de una vez. Si dos personajes se tocan, se montan juntos; si no caben los dos en la mesa, cada uno va por su lado (`junta_ficha`, 0xA18E).

## Lo demás

Lo que se mueve son fichas de 39 bytes, y caben 12: Goody, el ladrillo que tira y diez para los demás. Hay **47 tipos de ficha**, cada uno con su rutina. Los que tiran cosas comparten una y se distinguen por un **guion**: tamaño, posturas y qué lanzan.

Cada sala es una ficha de pocos bytes: cuatro salidas, decorado, quién hay y qué rutinas propias tiene.

| En `juego.asm` | |
|---|---|
| `vuelta` (0x6D9A) | la vuelta principal |
| `mueve_a_goody` (0x6DC9) | Goody |
| `pierde_vida` (0x71B5) | perder una vida, y el truco |
| `cambia_de_sala` (0x742C) | pasar de sala |
| `pon_escalera` (0x7520) | poner la escalera |
| `trampa_a_salvo` (0x772C) | la trampa |
| `echa_combinacion` (0x7756) | sortear la combinación |
| `t_ladron` (0x7DBC) | Charly, el que roba |
| `montacargas` (0x81D7) | el montacargas |
| `tienda` (0x88C8) | la ferretería |
| `comprueba_combinacion` (0x8A54) | comprobar la combinación |
| `usa_herramienta` (0x8B0C) | usar una herramienta |
| `andador_tren` (0x8CCB) | el metro |
| `calabozo` (0x8DD6) | el calabozo |
| `monta_decorado` (0x8E1B) | montar un decorado |
| `fin_caja` (0x975D) | el final bueno |
| `copia_figura` (0x9C63) | copiar una figura |
| `monta_y_pinta` (0xA221) | montar en la mesa y pasar a la pantalla |

| En `arranque.asm` | |
|---|---|
| `trae_el_programa` (0xC050) | traer el juego, y pisarse |

| En `viejo.asm` | |
|---|---|
| `otro_disco` (0xC01F) | grabar un disco |


## Comprobado, ejecutándolo

- Las 85 salas, dibujadas con los datos, contra la pantalla que pinta el juego: **0 puntos distintos**.
- El sitio de cada dibujo de los personajes, igual al que calcula el juego.
- La trampa, el truco, ESC y BS, la caja con la combinación buena, con una mal y con la decimotercera cambiada, el calabozo, el metro, la energía y qué abre cada herramienta.
- El arranque que se pisa y el grabador de discos.
- Las rutinas que decimos que nadie llama: ninguna se ejecuta en las 29 escenas.

**Sin comprobar:** no lo hemos jugado de principio a fin ni en un MSX2 de verdad, y tampoco con joystick. Lo que tarda en cargar no lo imita nuestro emulador. Las diferencias con la versión de MSX1 se han leído en los programas.

## Rehacerlo

Pon tu disquete en la raíz como `goodymsx2.dsk` y ejecuta `make`. Con las tres ROM de un MSX2 en la variable `MSX2_ROMS`, `make imagenes`, `make gif`, `make sonidos` y `make test_juego` rehacen lo demás.
