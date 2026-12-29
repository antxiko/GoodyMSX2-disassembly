# Goody (Opera Soft, 1988, MSX2, disco) - desensamblado
#
# Un disco sin ficheros: el sector de arranque, la memoria de video entera, el juego y, detras, el programa con el que se grababa el disco.
# Cada listado va en las direcciones donde se ejecuta. tools/monta.py dice que hay en cada sector.
#
# El orden: sacar las piezas -> trazar, juntar las notas y generar los listados -> reensamblar, volver a montar el disco y comprobar que
# sale byte a byte -> lo que el reensamblado NO cubre.
# El disco no se distribuye: hace falta en la raiz, goodymsx2.dsk.

SHA = 1a25c117025087043a86c54d6dc4a06e28bd9676d44fd34c5329bea7b7c43a38
CARAS = goodymsx2.dsk
SRC  = src
W    = work
WORK = work
PY  ?= python3
PYIMG ?= /c/Users/Antxiko/AppData/Local/Programs/Python/Python313/python.exe
SALIDA ?= work/web
export W

MODS = arranque viejo juego
ORG_arranque = 0xC000
TAM_arranque = 0x200
TIT_arranque = GOODY - MSX2 (Opera Soft) - el sector de arranque
ORG_viejo = 0xC000
TAM_viejo = 0x100
TIT_viejo = GOODY - MSX2 (Opera Soft) - el grabador de discos
ORG_juego = 0x0100
TAM_juego = 0xB000
TIT_juego = GOODY - MSX2 (Opera Soft) - el juego

.PHONY: all piezas trace listado verify sanity densidad test test_juego imagenes gif sonidos

all: listado verify sanity

$(CARAS):
	@echo " Falta $@, y este repositorio NO la distribuye. Es Goody (Opera Soft, 1988) para MSX2, en disco de una cara: 368640 bytes."
	@echo "     sha256: $(SHA)"
	@false

piezas: $(W)/.piezas
$(W)/.piezas: $(CARAS) tools/monta.py
	@echo "$(SHA)  $(CARAS)" | shasum -a 256 -c -
	@mkdir -p $(W)
	@$(PY) tools/monta.py extrae
	@touch $@

$(W)/%.trace.json: $(W)/.piezas $(SRC)/%.entries $(SRC)/%.nocode tools/z80trace.py
	$(PY) tools/z80trace.py $(W)/$*.raw $(ORG_$*) $(SRC)/$*.entries $(W)/$* $(SRC)/$*.nocode

trace: $(MODS:%=$(W)/%.trace.json)

# Las notas de cada listado, de lo escrito a mano (src/*.mano y src/variables_juego.txt).
$(W)/.notas: $(wildcard $(SRC)/*.mano) $(SRC)/variables_juego.txt $(SRC)/valores_juego.json $(MODS:%=$(W)/%.trace.json) tools/anota.py tools/contexto.py tools/valores.py
	$(PY) tools/anota.py
	@touch $@

$(SRC)/%.notes: $(W)/.notas ;

$(SRC)/%.asm: $(W)/%.trace.json $(SRC)/%.notes tools/mkasm.py
	$(PY) tools/mkasm.py $(W)/$*.raw $(ORG_$*) $(W)/$*.trace.json $(SRC)/$*.notes tools/msx.sym $@ "$(TIT_$*)"

.PRECIOUS: $(W)/%.trace.json $(SRC)/%.notes

listado: $(MODS:%=$(SRC)/%.asm)

# La prueba que decide si el desensamblado es fiable: los listados dan sus bytes, y con ellos sale el disco.
verify: listado
	@mkdir -p $(W)/monta
	@for m in $(MODS); do sh tools/verify_build.sh $(SRC)/$$m.asm $(W)/$$m.raw - sin $(W)/monta || exit 1; done
	@echo "== el disco, montado con lo reensamblado =="
	@$(PY) tools/monta.py monta $(W)/monta

# Lo que el reensamblado NO puede cazar: que unos datos se esten leyendo como codigo, o que un byte no este explicado.
sanity: listado
	@$(foreach m,$(MODS),echo "================ $(m)"; \
	  $(PY) tools/check_trace.py $(W)/$(m).trace.json $(SRC)/$(m).nocode && \
	  JUEGO=$(m) $(PY) tools/check_datos_como_codigo.py $(W) $(SRC) && \
	  $(PY) tools/check_entradas.py $(SRC)/$(m).entries $(SRC)/$(m).notes $(SRC)/$(m).nocode && \
	  $(PY) tools/check_notas.py $(SRC)/$(m).notes $(SRC)/$(m).asm && \
	  $(PY) tools/valida_c.py $(SRC)/$(m).asm $(SRC)/$(m).notes && \
	  JUEGO=$(m) ORG=$(ORG_$(m)) TAM=$(TAM_$(m)) $(PY) tools/presupuesto.py $(W) $(SRC) || exit 1;)

densidad:
	@for m in $(MODS); do echo "== $$m"; $(PY) tools/densidad.py $(SRC)/$$m.asm; done

test:
	@$(PY) -m unittest tests.test_listado -v

# ---------------------------------------------------------------------------
# Lo que sale de leer y ejecutar el disco. Necesitan PIL, numpy y lameenc (PYIMG), gcc y, menos las imagenes, las tres ROM de un MSX2 (MSX2_ROMS).
# ---------------------------------------------------------------------------
test_juego:
	$(PYIMG) -m unittest tests.test_juego -v

imagenes:
	$(PYIMG) tools/imagenes.py $(SALIDA)/imagenes

gif:
	$(PYIMG) tools/escenas.py $(SALIDA)/gif

sonidos:
	$(PYIMG) tools/sonidos.py $(SALIDA)/audio


JEKYLL ?= C:/msys64/mingw64/bin/ruby C:/msys64/mingw64/bin/jekyll
web:
	python3 tools/jekyll.py docs
	python3 tools/make_web.py docs/imagenes docs/index.html en
	python3 tools/make_web.py docs/imagenes docs/es/index.html es
	rm -rf $(WORK)/_site
	$(JEKYLL) build -s docs -d $(WORK)/_site
	python3 tools/check_enlaces.py $(WORK)/_site

.PHONY: web
