; ==========================================================================
; GOODY - MSX2 (Opera Soft) - el grabador de discos
; ==========================================================================
; Generado por tools/mkasm.py a partir del trazado de flujo real.
; Los comentarios provienen de tools/../src/*.notes y estan anclados a
; direccion, de modo que sobreviven a un retrazado.
; ==========================================================================

	org 0x0c000


; ----------------------------------------------------------------------
; DATOS cabecera_vieja: La misma cabecera del disco
;   0xc000..0xc01e  (30 bytes)
DATA_cabecera_vieja:
	defb 0ebh,0feh,090h,04fh,050h,045h,052h,041h,020h,053h,041h,000h,002h,002h,001h,000h	; c000  ...OPERA SA.....
	defb 002h,070h,000h,0d0h,002h,0f8h,002h,000h,009h,000h,001h,000h,000h,000h	; c010  .p............

; ======================================================================
; CODIGO 0xc01e..0xc0dd  (191 bytes)
; ======================================================================


grabador:		; El programa con el que Opera grababa los discos: espera el espacio y graba uno entero
	ret nc			;c01e   ; sin acarreo no hace nada, como todo sector de arranque
otro_disco:		; Espera el espacio, y graba el sector de arranque, el programa y la memoria de video
	ld iy,(0fcc0h)		;c01f   ; la ranura de la BIOS
	ld ix,000d8h		;c023   ; GTTRIG: el disparo
	xor a			;c027   ; el 0: la barra de espacio
	call 0001ch		;c028   ; BIOS CALSLT - Executes inter-slot call | se lo pregunta
	or a			;c02b   ; la han pulsado?
	jr z,otro_disco		;c02c   ; no: espera
	ld sp,0d500h		;c02e   ; la pila
	call 0f368h		;c031   ; la ROM del disco, en la pagina 1
	xor a			;c034   ; la unidad A
	ld hl,0c300h		;c035   ; el sector de arranque nuevo, preparado en 0xC300
	ld de,00000h		;c038   ; sector 0
	ld c,0f8h		;c03b   ; una cara, nueve sectores
	ld b,001h		;c03d   ; un sector
	scf			;c03f   ; acarreo: escribir
	call 04010h		;c040   ; DSKIO: graba el arranque
	call graba_la_pantalla		;c043   ; la memoria de video
	call 0f36bh		;c046   ; la RAM, en la pagina 1
	xor a			;c049   ; el primer trozo
	ld de,00100h		;c04a   ; desde 0x0100
	ld (0c0ddh),de		;c04d   ; lo apunta
graba_el_programa:		; Doce trozos de 4 KB, desde 0x0100
	push af			;c051   ; que trozo es
	call graba_un_trozo		;c052   ; lo graba
	pop af			;c055   ; que trozo era
	cp 058h		;c056   ; el duodecimo es el ultimo
	jr z,otro_disco		;c058   ; hecho: a por otro disco
	add a,008h		;c05a   ; ocho sectores mas
	jr graba_el_programa		;c05c   ; el trozo siguiente
graba_un_trozo:		; Lo pasa al buffer y lo escribe en ocho sectores
	push af			;c05e   ; que trozo es
	ld hl,(0c0ddh)		;c05f   ; de donde sale
	ld de,0b000h		;c062   ; al buffer
	ld bc,01000h		;c065   ; 4 KB
	ldir		;c068   ; 4 KB al buffer
	ld (0c0ddh),hl		;c06a   ; de donde saldra el siguiente
	call 0f368h		;c06d   ; la ROM del disco, en la pagina 1
	pop af			;c070   ; que trozo es
	inc a			;c071   ; el sector 0 es el de arranque
	ld e,a			;c072   ; byte bajo del sector
	xor a			;c073   ; la unidad A
	scf			;c074   ; acarreo: escribir
	ld d,001h		;c075   ; detras de la memoria de video
	ld b,008h		;c077   ; ocho sectores
	ld hl,0b000h		;c079   ; del buffer
	ld c,0f8h		;c07c   ; una cara, nueve sectores
	call 04010h		;c07e   ; DSKIO: graba ocho sectores
	jr c,otro_disco		;c081   ; si falla, a empezar
	call 0f36bh		;c083   ; la RAM, en la pagina 1
	ret			;c086   ; hecho
graba_la_pantalla:		; La memoria de video entera, en los sectores 1 a 256
	xor a			;c087   ; el primer trozo
graba_la_pantalla_1:
	push af			;c088   ; que trozo es
	call lee_la_pantalla		;c089   ; lee 4 KB de la memoria de video
	pop af			;c08c   ; que trozo es
	push af			;c08d   ; lo guarda otra vez
	inc a			;c08e   ; el sector 0 es el de arranque
	ld e,a			;c08f   ; byte bajo del sector
	xor a			;c090   ; la unidad A
	scf			;c091   ; acarreo: escribir
	ld d,000h		;c092   ; sectores 1 a 256
	ld b,008h		;c094   ; ocho sectores
	ld hl,0b000h		;c096   ; del buffer
	ld c,0f8h		;c099   ; una cara, nueve sectores
	call 04010h		;c09b   ; DSKIO: graba ocho sectores
	jp c,otro_disco		;c09e   ; si falla, a empezar
	pop af			;c0a1   ; que trozo era
	add a,008h		;c0a2   ; ocho sectores mas
	or a			;c0a4   ; ha dado la vuelta?
	jr nz,graba_la_pantalla_1		;c0a5   ; no: otro trozo
	ret			;c0a7   ; la memoria de video, grabada
lee_la_pantalla:		; 4 KB de la memoria de video al buffer
	ld e,a			;c0a8   ; el trozo
	ld d,000h		;c0a9   ; DE, el trozo
	sla e		;c0ab   ; por dos: de sectores a paginas de 256
	rl d		;c0ad   ; y su acarreo
	xor a			;c0af   ; A a cero
	di			;c0b0   ; que nadie toque el VDP
	ld b,000h		;c0b1   ; 256 bytes por vuelta
	ld hl,0b000h		;c0b3   ; el buffer
	push af			;c0b6   ; el byte bajo de la direccion
	push de			;c0b7   ; la direccion
	rl e		;c0b8   ; por cuatro
	rl d		;c0ba   ; por cuatro
	rl e		;c0bc   ; por cuatro
	rl d		;c0be   ; por cuatro
	ld a,d			;c0c0   ; los bits 14 a 16
	and 007h		;c0c1   ; solo tres
	out (099h),a		;c0c3   ; al VDP
	ld a,08eh		;c0c5   ; registro 14
	out (099h),a		;c0c7   ; donde empieza la memoria de video
	pop de			;c0c9   ; la direccion
	pop af			;c0ca   ; el byte bajo
	out (099h),a		;c0cb   ; byte bajo de la direccion
	ld a,e			;c0cd   ; byte alto
	and 03fh		;c0ce   ; los bits 8 a 13: para leer
	out (099h),a		;c0d0   ; al VDP
	ld c,098h		;c0d2   ; el puerto de datos
	ld e,010h		;c0d4   ; 16 veces 256 bytes: 4 KB
lee_la_pantalla_1:
	inir		;c0d6   ; 256 bytes de la memoria de video
	dec e			;c0d8   ; una vuelta menos
	jr nz,lee_la_pantalla_1		;c0d9   ; hasta los 4 KB
	ei			;c0db   ; ya se puede
	ret			;c0dc   ; hecho

; ----------------------------------------------------------------------
; DATOS origen: De donde sale el trozo siguiente: 0xB100, el ultimo
;   0xc0dd..0xc0df  (2 bytes)
DATA_origen:
	defb 000h,0b1h	; c0dd

; ----------------------------------------------------------------------
; DATOS ceros_viejos: Ceros
;   0xc0df..0xc100  (33 bytes)
DATA_ceros_viejos:
	defb 000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h	; c0df  ................
	defb 000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h,000h	; c0ef  ................
	defb 000h	; c0ff
