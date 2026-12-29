# Secretos y fallos

## La trampa: ni muertes ni paredes

Jugando, aprieta **RETURN y abajo a la vez**.

![la trampa](../imagenes/trampa.gif)

*Goody anda por el agua y pasa a través de la puerta del banco.*

- **Nada lo mata.**
- **No hay paredes.** Las puertas del banco se cruzan sin herramientas.
- Tiene **800 en el bolsillo**, aunque el marcador no lo diga hasta que compra algo.

**RETURN e izquierda** lo quita. Está en `trampa_a_salvo` (0x772C), y no existe en la versión de MSX1. Lo más seguro es que fuera para probar el juego y se quedara.

## Vidas para siempre

En el título, aprieta **G, O, D e Y a la vez**. Son las letras de GOODY. Después empieza la partida: mueres, pero siguen quedando quince.

El juego cambia un solo byte de su propio programa: donde pone «quita una», en 0x71B8, pasa a no poner nada. Durante la partida, la tecla **K** lo deja como estaba.

## El disquete lleva dentro el programa que lo grabó

Al final hay 256 bytes que no se ejecutan nunca. Son **el programa con el que Opera grababa los discos**. Esperaba a que se pulsara el espacio, grababa uno entero desde la memoria y se quedaba esperando el siguiente.

Lo hemos puesto a funcionar con un disquete vacío: el que sale es **idéntico a este, byte a byte**. Incluido él mismo: grabó un trozo de memoria de más, y ese trozo era donde estaba.

## El arranque se borra a sí mismo

Ese trozo de más tiene consecuencias. Al cargar, el último trozo del juego cae **encima del programa que lo está cargando**. La copia cambia la instrucción que copia (0xC072), se corta ahí, y lo que queda del programa llega justo a saltar al juego. Funciona de chiripa.

## La decimotercera cifra no cuenta

Hay trece cifras y trece ruedas, pero `comprueba_combinacion` (0x8A54) mira doce. En la última se puede dejar cualquier número.

## Otros restos

- **ESC no hace nada.** El título la anuncia, pero la que vuelve al título es BS.
- **Un trozo del MSX-DOS** en el sector de arranque: es de `COMMAND.COM`, que estaba en la memoria.
- **La memoria recién encendida.** Entre 0xAB8B y 0xB000 se guardó memoria sin usar.
- **Tiras de otros dibujos**, entre los personajes, en la hoja del disquete. No forman nada reconocible.
- **Una sala que no se ve.** La 81 es un pozo con montacargas y un policía.
- **Cuatro efectos** que no suenan nunca, en [El sonido](EL-SONIDO.html).

## Las copias que hay

- La que se usa aquí es la buena. Otra lleva **el mismo juego** en un disquete usado: en los sectores libres quedan restos de lo que tenía antes.
- Hay una **estropeada**, con 35.000 bytes cambiados en once sitios.
- Hay una retocada para que arranque desde otros aparatos: cambia cinco llamadas al lector.
- Hay una **traducida al inglés** por aficionados, y una pasada a cartucho por otra persona.
