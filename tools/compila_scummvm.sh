#!/bin/bash
# Compila la ScummVM di scummvm-it/ senza permessi di amministratore.
#
# Gli header che al sistema mancano (SDL2, X11, zlib, freetype, png) si prendono dai pacchetti -dev di Debian,
# scaricati con «apt-get download» ed estratti in scummvm-dipendenze/ (niente si installa nel sistema); le
# librerie vere sono quelle gia' installate, a cui i collegamenti .so di quella cartella puntano.
#
#   tools/compila_scummvm.sh              scarica cio' che manca, configura se serve, compila
#   tools/compila_scummvm.sh --configura  rifa' anche ./configure
#
# Poi: python3 tools/ultima_dat.py   (rifa' scummvm-it/dati/ultima.dat con i nostri Lua)
# Alla fine scrive l'impronta della patch con cui e' compilato il binario (tools/stato_scummvm.sh scrivi).
# Dopo un aggiornamento del progetto conviene tools/aggiorna.sh, che rimette la patch e ricompila solo se serve.
set -e
# pwd -P: il percorso vero, sempre lo stesso, anche lanciando da un collegamento (config.mk lo ricorda)
QUI="$(cd "$(dirname "$0")/.." && pwd -P)"
DIP="$QUI/scummvm-dipendenze"
MULTI="$(dpkg-architecture -qDEB_HOST_MULTIARCH 2>/dev/null || gcc -dumpmachine 2>/dev/null || echo x86_64-linux-gnu)"
LIB="$DIP/usr/lib/$MULTI"
PACCHETTI="libsdl2-dev zlib1g-dev libfreetype-dev libpng-dev libbrotli-dev libbz2-dev libx11-dev x11proto-dev pkgconf-bin libpkgconf3"

errore() { echo "compila_scummvm.sh: $*" >&2; exit 1; }
case "$QUI" in
    *[[:space:]]*) errore "il progetto sta in una cartella con spazi nel nome ($QUI): configure e make non la reggono, spostalo" ;;
esac
for c in g++ make apt-get dpkg; do
    command -v "$c" >/dev/null || errore "manca $c (sudo apt install build-essential; serve Debian o una derivata)"
done
[ -x "$QUI/scummvm-it/configure" ] || errore "mancano i sorgenti in scummvm-it/: prima «git clone --branch v2.9.0 --depth 1 https://github.com/scummvm/scummvm.git scummvm-it» (README, passo 2)"
# senza la patch si compilerebbe la ScummVM di serie, che non riconosce la versione italiana
[ -f "$QUI/scummvm-it/engines/ultima/nuvie/misc/translation.cpp" ] || errore "in scummvm-it/ la patch non e' applicata: prima «git -C scummvm-it apply ../tools/scummvm-it.patch» (README, passo 2)"

# il segno .scaricati dice che scaricamento ed estrazione sono finiti, con quei pacchetti: se si interrompono a meta'
# (rete, disco pieno) al lancio dopo si scaricano i pacchetti che mancano e si rifa' l'estrazione
if [ "$(cat "$DIP/.scaricati" 2>/dev/null)" != "$PACCHETTI" ] || [ ! -x "$DIP/usr/bin/sdl2-config" ]; then
    mkdir -p "$DIP/deb"
    DA_SCARICARE=()
    for p in $PACCHETTI; do
        compgen -G "$DIP/deb/${p}_*.deb" >/dev/null || DA_SCARICARE+=("$p")
    done
    if [ ${#DA_SCARICARE[@]} -gt 0 ]; then
        (cd "$DIP/deb" && apt-get download "${DA_SCARICARE[@]}") || errore "apt-get download non riuscito (serve la rete)"
    fi
    for f in "$DIP"/deb/*.deb; do dpkg -x "$f" "$DIP"; done
    printf '%s' "$PACCHETTI" > "$DIP/.scaricati"
fi
# i collegamenti .so dei pacchetti -dev puntano alla libreria accanto: qui accanto non c'e', sta nel sistema
MANCANO=()
for l in "$LIB"/*.so; do
    [ -e "$l" ] || ln -sf "/usr/lib/$MULTI/$(basename "$(readlink "$l")")" "$l"
    [ -e "$l" ] || MANCANO+=("$(basename "$(readlink "$l")")")
done
if [ ${#MANCANO[@]} -gt 0 ]; then
    errore "mancano nel sistema le librerie ${MANCANO[*]} (o sono di un'altra versione rispetto ai pacchetti -dev" \
           "scaricati): installa i pacchetti senza -dev, per esempio «sudo apt install libsdl2-2.0-0 libfreetype6" \
           "libpng16-16 zlib1g libx11-6 libbz2-1.0 libbrotli1», poi rilancia; se non basta, cancella" \
           "scummvm-dipendenze/ e rilancia ancora"
fi
# pkg-config e sdl2-config che rispondono con i percorsi di scummvm-dipendenze/
mkdir -p "$DIP/bin"
cat > "$DIP/bin/pkg-config" <<EOF
#!/bin/sh
export LD_LIBRARY_PATH="$LIB\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}"
export PKG_CONFIG_LIBDIR="$LIB/pkgconfig:$DIP/usr/share/pkgconfig"
exec "$DIP/usr/bin/pkgconf" --define-variable=prefix="$DIP/usr" --define-variable=includedir="$DIP/usr/include" "\$@"
EOF
sed "s|^prefix=.*|prefix=\"$DIP/usr\"|" "$DIP/usr/bin/sdl2-config" > "$DIP/bin/sdl2-config"
chmod +x "$DIP/bin/pkg-config" "$DIP/bin/sdl2-config"
export PATH="$DIP/bin:$PATH"

cd "$QUI/scummvm-it"
if [ "${1:-}" = --configura ] || ! grep -qF -- "--with-sdl-prefix=$DIP " config.mk 2>/dev/null; then
    CXXFLAGS="-I$DIP/usr/include -I$DIP/usr/include/$MULTI" LDFLAGS="-L$LIB" ./configure \
        --disable-all-engines --enable-engine=ultima,ultima6 --enable-release --disable-debug \
        --with-sdl-prefix="$DIP" --with-zlib-prefix="$DIP/usr" --with-png-prefix="$DIP/usr"
fi
make -j"$(nproc)"
ls -l scummvm
# l'impronta: con quale patch e' compilato il binario (gioca.sh la confronta con tools/scummvm-it.patch e avvisa se
# la patch e' cambiata dopo; tools/aggiorna.sh la usa per sapere se ricompilare)
"$QUI/tools/stato_scummvm.sh" scrivi || echo "compila_scummvm.sh: impronta non scritta (gioca.sh avvisera')" >&2
