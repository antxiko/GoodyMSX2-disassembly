# Goody (MSX2) - desensamblado comentado

*(Also [in English](README.md).)*

El desensamblado comentado de **Goody (MSX2)** (Opera Soft, 1988) para MSX, un disquete para MSX2 que arranca solo.

- **100 %** del binario explicado: 14.562 bytes de código y 31.262 de datos con nombre; ni un byte sin asignar.
- **99,4 %** de las instrucciones comentadas, 820 rutinas y etiquetas.
- El listado reensambla en el volcado **byte a byte** (`make verify`).
- Una trampa que nadie contaba, **ni muertes ni paredes**, y el programa con el que Opera grababa los discos: [SECRETOS Y FALLOS](docs/es/SECRETOS-Y-FALLOS.md).
- El mapa entero, con las trece cifras, el dinero, las jarras y las puertas: [LOS MAPAS](docs/es/LOS-MAPAS.md).
- En qué cambia de la cinta de 1987: [LAS DOS VERSIONES](docs/es/LAS-DOS-VERSIONES.md).
- Cada imagen y cada sonido sale de leer el disquete o de ejecutarlo en nuestro propio emulador.

La web: <https://antxiko.github.io/GoodyMSX2-disassembly/es/>
(en inglés: <https://antxiko.github.io/GoodyMSX2-disassembly/>).

## Rehacerlo

La imagen del original no se distribuye. Pon la tuya en la raíz como `goodymsx2.dsk` (sha1 `2032c20d...`) y ejecuta `make`. Los detalles están en [POR DENTRO](docs/es/POR-DENTRO.md).

## Legal

El juego es de sus titulares. La licencia de `LICENSE` cubre solo las herramientas, los comentarios, el análisis y la documentación. Lee [AVISO-LEGAL.md](AVISO-LEGAL.md).
