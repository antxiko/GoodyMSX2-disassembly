; ==========================================================================
; GOODY - MSX2 (Opera Soft) - el sector de arranque
; ==========================================================================
; Generado por tools/mkasm.py a partir del trazado de flujo real.
; Los comentarios provienen de tools/../src/*.notes y estan anclados a
; direccion, de modo que sobreviven a un retrazado.
; ==========================================================================

	org 0x0c000


; ----------------------------------------------------------------------
; DATOS cabecera: El salto, el nombre del fabricante, OPERA SA, y las medidas
;   del disco: 720 sectores, una cara
;   0xc000..0xc01e  (30 bytes)
DATA_cabecera:
	defb 0ebh,0feh,090h,04fh,050h,045h,052h,041h,020h,053h,041h,000h,002h,002h,001h,000h	; c000  ...OPERA SA.....
	defb 002h,070h,000h,0d0h,002h,0f8h,002h,000h,009h,000h,001h,000h,000h,000h	; c010  .p............

; ======================================================================
; CODIGO 0xc01e..0xc0f7  (217 bytes)
; ======================================================================


arranque:		; Pone SCREEN 8, trae la memoria de video y el programa, y salta a 0x0100
	ret nc			;c01e   ; la ROM del disco entra dos veces: la primera, sin acarreo, no hace nada
	ld sp,0d500h		;c01f   ; la pila, por encima del buffer
	ld a,008h		;c022   ; SCREEN 8: un byte por punto, 256 colores
	ld ix,000d1h		;c024   ; CHGMOD de la SUB-ROM
	call llama_a_la_subrom		;c028   ; cambia de pantalla
	call quita_los_sprites		;c02b   ; sin sprites
	ld ix,00041h		;c02e   ; DISSCR de la BIOS
	call llama_a_la_bios		;c032   ; apaga la pantalla mientras carga
	ld a,022h		;c035   ; el color del borde
	ld (0f3ebh),a		;c037   ; lo guarda en BDRCLR
	ld ix,00111h		;c03a   ; CHGCLR de la SUB-ROM
	call llama_a_la_subrom		;c03e   ; pone los colores
	call 0f368h		;c041   ; la ROM del disco, en la pagina 1
	xor a			;c044   ; desde el primer sector
	call trae_la_pantalla		;c045   ; la memoria de video
	xor a			;c048   ; el primer trozo
	ld de,00100h		;c049   ; el programa empieza en 0x0100
	ld (0c0f7h),de		;c04c   ; lo apunta
trae_el_programa:		; Doce trozos de 4 KB, de los sectores 257 en adelante a 0x0100
	push af			;c050   ; el trozo, dos veces: la primera para leer
	push af			;c051   ; la segunda, para saber si es el ultimo
	call 0f368h		;c052   ; la ROM del disco, en la pagina 1
	pop af			;c055   ; que trozo es
	inc a			;c056   ; el sector 0 es este
	ld e,a			;c057   ; byte bajo del sector
	xor a			;c058   ; sin acarreo: leer
	ld d,001h		;c059   ; 256 mas: detras de la memoria de video
	ld b,008h		;c05b   ; ocho sectores, 4 KB
	ld hl,0b000h		;c05d   ; al buffer
	ld c,0f8h		;c060   ; una cara, nueve sectores por pista
	call 04010h		;c062   ; DSKIO: lee ocho sectores
	call 0f36bh		;c065   ; la RAM, otra vez en la pagina 1
	ld hl,0b000h		;c068   ; del buffer
	ld de,(0c0f7h)		;c06b   ; a su sitio
	ld bc,01000h		;c06f   ; 4 KB
	ldir		;c072   ; en el ultimo trozo la copia llega hasta esta misma instruccion y la cambia: la copia se corta aqui y el programa sigue
	ld (0c0f7h),de		;c074   ; donde va el siguiente
	pop af			;c078   ; que trozo era
	cp 058h		;c079   ; el duodecimo es el ultimo
	jp z,00100h		;c07b   ; al juego
	add a,008h		;c07e   ; ocho sectores mas
	jr trae_el_programa		;c080   ; el trozo siguiente
trae_la_pantalla:		; Los sectores 1 a 256, a la memoria de video entera
	xor a			;c082   ; el primer trozo
trae_la_pantalla_1:
	push af			;c083   ; lo guarda
	inc a			;c084   ; el sector 0 es el de arranque
	ld e,a			;c085   ; byte bajo del sector
	xor a			;c086   ; leer
	ld d,a			;c087   ; sectores 1 a 256
	ld b,008h		;c088   ; ocho sectores
	ld hl,0b000h		;c08a   ; al buffer
	ld c,0f8h		;c08d   ; una cara, nueve sectores
	call 04010h		;c08f   ; DSKIO: lee ocho sectores
	pop af			;c092   ; que trozo es
	push af			;c093   ; lo guarda otra vez
	ld e,a			;c094   ; byte bajo
	ld d,000h		;c095   ; DE, el trozo
	sla e		;c097   ; por dos: de sectores a paginas de 256
	rl d		;c099   ; y su acarreo
	xor a			;c09b   ; A a cero
	di			;c09c   ; que nadie toque el VDP entre medias
	ld b,a			;c09d   ; 256 bytes por vuelta
	ld hl,0b000h		;c09e   ; el buffer
	push af			;c0a1   ; el byte bajo de la direccion
	push de			;c0a2   ; la direccion
	rl e		;c0a3   ; por cuatro
	rl d		;c0a5   ; por cuatro
	rl e		;c0a7   ; por cuatro
	rl d		;c0a9   ; por cuatro
	ld a,d			;c0ab   ; los bits 14 a 16
	and 007h		;c0ac   ; solo tres
	out (099h),a		;c0ae   ; al VDP
	ld a,08eh		;c0b0   ; registro 14
	out (099h),a		;c0b2   ; donde empieza la memoria de video
	pop de			;c0b4   ; la direccion
	pop af			;c0b5   ; el byte bajo
	out (099h),a		;c0b6   ; byte bajo de la direccion
	ld a,e			;c0b8   ; byte alto
	and 03fh		;c0b9   ; los bits 8 a 13
	or 040h		;c0bb   ; escribir
	out (099h),a		;c0bd   ; al VDP
	ld c,098h		;c0bf   ; el puerto de datos
	ld e,010h		;c0c1   ; 16 veces 256 bytes: 4 KB
trae_la_pantalla_2:
	otir		;c0c3   ; 256 bytes a la memoria de video
	dec e			;c0c5   ; una vuelta menos
	jr nz,trae_la_pantalla_2		;c0c6   ; hasta los 4 KB
	ei			;c0c8   ; ya se puede
	pop af			;c0c9   ; que trozo era
	add a,008h		;c0ca   ; ocho sectores mas
	cp 080h		;c0cc   ; la mitad: la primera pagina ya esta entera
	jr nz,trae_la_pantalla_3		;c0ce   ; no: sigue
	push af			;c0d0   ; lo guarda
	xor a			;c0d1   ; A a cero
	ld ix,00044h		;c0d2   ; ENASCR de la BIOS
	call llama_a_la_bios		;c0d6   ; enciende la pantalla: se ve el dibujo mientras carga lo demas
	pop af			;c0d9   ; que trozo era
trae_la_pantalla_3:
	or a			;c0da   ; ha dado la vuelta: 256 sectores?
	jr nz,trae_la_pantalla_1		;c0db   ; no: otro trozo
	ret			;c0dd   ; la memoria de video, llena
quita_los_sprites:		; 0xAA en el registro 8 del VDP
	di			;c0de   ; que nadie toque el VDP entre medias
	ld a,0aah		;c0df   ; sprites fuera y colores solidos
	out (099h),a		;c0e1   ; al VDP
	ld a,088h		;c0e3   ; registro 8
	out (099h),a		;c0e5   ; se lo dice
	ei			;c0e7   ; ya puede entrar la interrupcion
	ret			;c0e8   ; hecho
llama_a_la_subrom:		; Salta a la rutina IX de la SUB-ROM
	ld iy,(0faf7h)		;c0e9   ; la ranura de la SUB-ROM
	jp 0001ch		;c0ed   ; BIOS CALSLT - Executes inter-slot call | CALSLT
llama_a_la_bios:		; Salta a la rutina IX de la BIOS
	ld iy,(0fcc0h)		;c0f0   ; la ranura de la BIOS
	jp 0001ch		;c0f4   ; BIOS CALSLT - Executes inter-slot call | CALSLT

; ----------------------------------------------------------------------
; DATOS destino: Donde va el trozo siguiente del programa
;   0xc0f7..0xc0f9  (2 bytes)
DATA_destino:
	defb 000h,000h	; c0f7

; ----------------------------------------------------------------------
; DATOS restos_del_msxdos: Un trozo de COMMAND.COM, del MSX-DOS, que estaba en
;   la memoria al grabar
;   0xc0f9..0xc200  (263 bytes)
DATA_restos_del_msxdos:
	defb 000h,000h,000h,000h,000h,000h,000h,0d3h,0c9h,00eh,009h,0cdh,005h,000h,0c3h,072h	; c0f9  ...............r
	defb 0d0h,021h,052h,0d3h,011h,0e7h,0d3h,0afh,0cdh,06ah,0cdh,0e5h,011h,081h,000h,006h	; c109  .!R......j......
	defb 0ffh,07eh,012h,004h,023h,013h,0feh,00dh,020h,0f7h,078h,032h,080h,000h,0e1h,0cdh	; c119  .~..#... .x2....
	defb 01ah,0ceh,032h,0e4h,0d3h,011h,05ch,000h,03eh,001h,0cdh,06ah,0cdh,0cdh,01ah,0ceh	; c129  ..2...\.>..j....
	defb 032h,0e5h,0d3h,011h,06ch,000h,03eh,001h,0cdh,06ah,0cdh,0cdh,01ah,0ceh,032h,0e6h	; c139  2...l.>..j....2.
	defb 0d3h,0afh,032h,07ch,000h,021h,0e7h,0d3h,07eh,0b7h,020h,026h,023h,07eh,0feh,020h	; c149  ..2|.!..~. &#~. 
	defb 0c8h,021h,09ah,0d0h,00eh,00fh,006h,008h,011h,0e8h,0d3h,01ah,0beh,020h,009h,023h	; c159  .!........... .#
	defb 013h,010h,0f8h,05eh,023h,056h,0ebh,0e9h,023h,010h,0fdh,023h,023h,00dh,020h,0e6h	; c169  ...^#V..#..##. .
	defb 018h,016h,0feh,0ffh,011h,087h,0d1h,0cah,002h,0c4h,05fh,01dh,023h,07eh,0feh,020h	; c179  .........._.#~. 
	defb 020h,006h,00eh,00eh,0cdh,005h,000h,0c9h,03ah,0f0h,0d3h,0feh,020h,020h,02fh,011h	; c189   .......:...  /.
	defb 0f0h,0d3h,006h,003h,0cdh,00ch,0ceh,011h,00ch,0d4h,00eh,01ah,0cdh,005h,000h,00eh	; c199  ................
	defb 011h,011h,0e7h,0d3h,0cdh,005h,000h,0b7h,020h,014h,021h,041h,0d3h,0cdh,0cdh,0c4h	; c1a9  ........ .!A....
	defb 028h,032h,021h,03eh,0d3h,0cdh,0cdh,0c4h,028h,07ch,00eh,012h,018h,0e3h,011h,0a3h	; c1b9  (2!>....(|......
	defb 0d1h,0c3h,002h,0c4h,011h,015h,0d4h,006h,003h,0cdh,008h,0cah,0c0h,011h,00ch,0d4h	; c1c9  ................
	defb 00eh,00fh,0cdh,005h,000h,021h,000h,000h,022h,02dh,0d4h,022h,02fh,0d4h,023h,022h	; c1d9  .....!.."-."/.#"
	defb 01ah,0d4h,0afh,0c9h,021h,01bh,0d6h,006h,014h,0afh,077h,023h,010h,0fch,011h,054h	; c1e9  ....!.....w#...T
	defb 0d6h,021h,051h,0d3h,04eh,006h,000h	; c1f9
