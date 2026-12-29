# Secrets and bugs

## The cheat: no deaths and no walls

While playing, press **RETURN and down together**.

![the cheat](imagenes/trampa.gif)

*Goody walks on the water and goes straight through the bank's door.*

- **Nothing kills him.**
- **There are no walls.** The bank's doors can be crossed with no tools.
- He has **800 in his pocket**, although the panel does not say so until he buys something.

**RETURN and left** turns it off. It is in `trampa_a_salvo` (0x772C), and it does not exist in the MSX1 version. Most likely it was there to test the game and was left in.

## Lives for ever

On the title, hold **G, O, D and Y together**: the letters of GOODY. Then start the game: you die, but there are always fifteen left.

The game changes a single byte of its own program: where it says "take one away", at 0x71B8, it now says nothing. During the game, the **K** key puts it back.

## The disk carries the program that recorded it

At the end there are 256 bytes that are never run. They are **the program Opera used to record the disks**. It waited for the space bar, recorded a whole disk from memory and stood waiting for the next one.

We set it to work with an empty disk: what comes out is **identical to this one, byte for byte**. Itself included: it recorded a piece of memory too many, and that piece was where it lived.

## The loader wipes itself

That extra piece has consequences. While loading, the last piece of the game falls **on top of the very program that is loading it**. The copy changes the instruction doing the copying (0xC072), stops there, and what is left of the program just manages to jump to the game. It works by sheer luck.

## The thirteenth digit does not count

There are thirteen digits and thirteen wheels, but `comprueba_combinacion` (0x8A54) looks at twelve. The last one can be left at any number.

## Other leftovers

- **ESC does nothing.** The title mentions it, but the key that goes back to the title is BS.
- **A piece of MSX-DOS** in the boot sector: it is from `COMMAND.COM`, which was in memory.
- **Memory fresh from power-on.** Between 0xAB8B and 0xB000 unused memory was recorded.
- **Strips of other pictures**, among the characters, on the disk's sheet. They do not form anything recognisable.
- **A room nobody sees.** Room 81 is a shaft with a lift and a policeman.
- **Four effects** that never play, in [The sound](THE-SOUND.html).

## The copies around

- The one used here is the good one. Another has **the same game** on a used disk: the free sectors keep remains of what was there before.
- One is **damaged**, with 35,000 bytes changed in eleven places.
- One is altered so that it starts from other devices: it changes five calls to the drive.
- One is **translated into English** by fans, and another was moved to a cartridge by someone else.
