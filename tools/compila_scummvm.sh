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
set -e
QUI="$(cd "$(dirname "$0")/.." && pwd)"
DIP="$QUI/scummvm-dipendenze"
LIB="$DIP/usr/lib/x86_64-linux-gnu"
PACCHETTI="libsdl2-dev zlib1g-dev libfreetype-dev libpng-dev libbrotli-dev libbz2-dev libx11-dev x11proto-dev pkgconf-bin libpkgconf3"

if [ ! -x "$DIP/usr/bin/sdl2-config" ]; then
    mkdir -p "$DIP/deb"
    (cd "$DIP/deb" && apt-get download $PACCHETTI)
    for f in "$DIP"/deb/*.deb; do dpkg -x "$f" "$DIP"; done
fi
# i collegamenti .so dei pacchetti -dev puntano alla libreria accanto: qui accanto non c'e', sta nel sistema
for l in "$LIB"/*.so; do
    [ -e "$l" ] || ln -sf "/usr/lib/x86_64-linux-gnu/$(basename "$(readlink "$l")")" "$l"
done
# pkg-config e sdl2-config che rispondono con i percorsi di scummvm-dipendenze/
mkdir -p "$DIP/bin"
cat > "$DIP/bin/pkg-config" <<EOF
#!/bin/sh
export LD_LIBRARY_PATH="$LIB\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}"
export PKG_CONFIG_LIBDIR="$LIB/pkgconfig:$DIP/usr/share/pkgconfig"
exec "$DIP/usr/bin/pkgconf" --define-variable=prefix="$DIP/usr" --define-variable=includedir="$DIP/usr/include" "\$@"
EOF
sed "s|^prefix=.*|prefix=$DIP/usr|" "$DIP/usr/bin/sdl2-config" > "$DIP/bin/sdl2-config"
chmod +x "$DIP/bin/pkg-config" "$DIP/bin/sdl2-config"
export PATH="$DIP/bin:$PATH"

cd "$QUI/scummvm-it"
if [ "$1" = --configura ] || ! grep -q "$DIP" config.mk 2>/dev/null; then
    CXXFLAGS="-I$DIP/usr/include -I$DIP/usr/include/x86_64-linux-gnu" LDFLAGS="-L$LIB" ./configure \
        --disable-all-engines --enable-engine=ultima,ultima6 --enable-release --disable-debug \
        --with-sdl-prefix="$DIP" --with-zlib-prefix="$DIP/usr" --with-png-prefix="$DIP/usr"
fi
make -j"$(nproc)"
ls -l scummvm
