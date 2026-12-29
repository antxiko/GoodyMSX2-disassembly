# The sound

The music only plays on the title. In the game, just effects. They are **the same as in 1987, note for note**: we compared the data and only the addresses change.

| | |
|---|---|
| **The music**, in three voices: half a minute of opening and a 47-second loop | <audio controls src="audio/musica.mp3"></audio> |
| Losing a life | <audio controls src="audio/muerte.mp3"></audio> |
| The alarm | <audio controls src="audio/alarma.mp3"></audio> |
| The running jump | <audio controls src="audio/salto_largo.mp3"></audio> |
| The standing jump | <audio controls src="audio/salto.mp3"></audio> |
| The ladder, and what the others throw | <audio controls src="audio/paso_escalera.mp3"></audio> |
| Picking something up | <audio controls src="audio/recoge.mp3"></audio> |
| Hitting someone | <audio controls src="audio/golpe.mp3"></audio> |
| The dustbin lid | <audio controls src="audio/tapa.mp3"></audio> |
| The helicopter | <audio controls src="audio/helicoptero_son.mp3"></audio> |
| Dropping the bomb | <audio controls src="audio/suelta_bomba.mp3"></audio> |
| The bomb along the ground | <audio controls src="audio/bomba_suelo.mp3"></audio> |
| The explosion | <audio controls src="audio/explosion_son.mp3"></audio> |

## The ones that never play

Behind the alarm there are **four more effects** (0xAB37). Nothing asks for them, neither the program nor any score.

| | |
|---|---|
| One that repeats, like the alarm | <audio controls src="audio/sin_uso_1.mp3"></audio> |
| Three short ones | <audio controls src="audio/sin_uso_2.mp3"></audio> <audio controls src="audio/sin_uso_3.mp3"></audio> <audio controls src="audio/sin_uso_4.mp3"></audio> |

The game's sound engine, `toca` (0x8FF4), was run 50 times a second, what it writes to the chip was noted down and then synthesised. The ones that never end by themselves are repeated here for a while and faded out.
