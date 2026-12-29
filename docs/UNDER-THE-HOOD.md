# Under the hood

## The figures

| | |
|---|---|
| Dump | sha1 `2032c20d3d9031864ec3226ad0a633122f1a65b0` |
| Bytes in the listings | 45,824 |
| Code | 14,562 bytes |
| Data, all of it named | 31,262 bytes |
| Instructions | 6,868, commented 6,825: 99.4% |

With the listings reassembled, plus the pictures, out comes **the whole disk, byte for byte**.

The names of routines, variables and data are given by hand, and so are about 2,000 comments: those of the drawing routines and the loader, and the ones already written for the MSX1 version that also hold here. The rest, more than two thirds, are written by a program of ours from those names.

## The disk

It has no files. It goes by sectors:

| Sectors | |
|---|---|
| 0 | `arranque.asm`: loads everything and jumps to the game |
| 1 to 256 | the whole video memory, 128 KB: the loading screen, the tiles and the characters |
| 257 to 344 | `juego.asm`, from 0x0100 to 0xB0FF |
| 345 to 352 | the extra piece: another copy of the end of the game and `viejo.asm`, the one that recorded the disks |
| 353 to 719 | empty |

## The screen

Every picture is already in video memory, in the part that is not shown. The program does not draw dots: it asks the chip to **copy rectangles** from one place to another.

So that nothing flickers, each figure is put together aside, on a bench that is not shown either, with room for **57 by 55 dots**: first the background, then the tiles and then the characters. When it is ready, it is copied to the screen in one go. If two characters touch, they are put together at once; if both do not fit on the bench, each goes its own way (`junta_ficha`, 0xA18E).

## Everything else

Whatever moves is a 39-byte record, and there is room for 12: Goody, the brick he throws and ten for everyone else. There are **47 types of record**, each with its routine. Those who throw things share one and differ in a **script**: size, poses and what they throw.

Each room is a record of a few bytes: four exits, backdrop, who is there and which routines of its own it has.

| In `juego.asm` | |
|---|---|
| `vuelta` (0x6D9A) | the main loop |
| `mueve_a_goody` (0x6DC9) | Goody |
| `pierde_vida` (0x71B5) | losing a life, and the four-letter cheat |
| `cambia_de_sala` (0x742C) | going from room to room |
| `pon_escalera` (0x7520) | placing the ladder |
| `trampa_a_salvo` (0x772C) | the no-walls cheat |
| `echa_combinacion` (0x7756) | drawing the combination |
| `t_ladron` (0x7DBC) | Charly, the thief |
| `montacargas` (0x81D7) | the lift |
| `tienda` (0x88C8) | the hardware shop |
| `comprueba_combinacion` (0x8A54) | checking the combination |
| `usa_herramienta` (0x8B0C) | using a tool |
| `andador_tren` (0x8CCB) | the subway |
| `calabozo` (0x8DD6) | the cell |
| `monta_decorado` (0x8E1B) | building a backdrop |
| `fin_caja` (0x975D) | the good ending |
| `copia_figura` (0x9C63) | copying a figure |
| `monta_y_pinta` (0xA221) | putting it together on the bench and showing it |

| In `arranque.asm` | |
|---|---|
| `trae_el_programa` (0xC050) | bringing in the game, and wiping itself |

| In `viejo.asm` | |
|---|---|
| `otro_disco` (0xC01F) | recording a disk |


## Checked by running it

- The 85 rooms, drawn from the data, against the screen the game paints: **0 different dots**.
- The place of every character's picture, equal to the one the game works out.
- The two cheats, ESC and BS, the safe with the right combination, with one digit wrong and with the thirteenth changed, the cell, the subway, the energy and what each tool opens.
- The loader that wipes itself and the disk recorder.
- The routines we say nobody calls: none of them runs in the 29 scenes.

**Not checked:** we have not played it from start to finish, nor on a real MSX2, nor with a joystick. Our emulator does not imitate how long it takes to load. The differences from the MSX1 version were read in the programs.

## Rebuilding it

Put your disk in the root as `goodymsx2.dsk` and run `make`. With the three ROMs of an MSX2 in the `MSX2_ROMS` variable, `make imagenes`, `make gif`, `make sonidos` and `make test_juego` rebuild the rest.
