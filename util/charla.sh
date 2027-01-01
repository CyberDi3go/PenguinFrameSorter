#!/bin/sh
# Puente del asistente: llama.cpp de Debian sin sus programas, servidor ni red.
# Solo se compilan la biblioteca y la lectura de imágenes. ggml es el paquete oficial.
# Assistant bridge: Debian's llama.cpp without its programs, server or network.
set -eu
cd "$(dirname "$0")/.."
f='llama.cpp_1.1.0+dfsg.orig.tar.xz'
export LC_ALL=C SOURCE_DATE_EPOCH=1796060900
echo "87cb77fd756841d039532370ff466dba10261c6968fccc00f2a8f037ee42c90e  terceros/$f" | sha256sum -c -
rm -rf build/charla build/charla.so
mkdir -p build/charla/o
tar -xf "terceros/$f" -C build/charla --strip-components=1
deb="$PWD/build/debian/extraido/usr"
aqui="$PWD"
cd build/charla
sed 's/@[A-Z_]*@/1.1.0/' src/llama-version.h.in >o/llama-version.h
base="-std=c++17 -O2 -fPIC -DNDEBUG -fstack-protector-strong -D_FORTIFY_SOURCE=2 -fvisibility=hidden -ffunction-sections -fdata-sections -ffile-prefix-map=$aqui=."
inc="-Io -Iinclude -I$deb/include -I$deb/include/ggml -Isrc -Ivendor -Itools/mtmd -Icommon"
for p in src/*.cpp src/models/*.cpp tools/mtmd/mtmd.cpp tools/mtmd/mtmd-image.cpp tools/mtmd/mtmd-audio.cpp \
         tools/mtmd/mtmd-model.cpp tools/mtmd/mtmd-subcontext.cpp tools/mtmd/mtmd-graph.cpp tools/mtmd/mtmd-helper.cpp \
         tools/mtmd/models/*.cpp; do
    printf '%s\n' "$p"
done >o/lista
# shellcheck disable=SC2016
<o/lista xargs -P "${JOBS:-4}" -I{} sh -c 'g++ -w '"$base $inc"' -c "$1" -o "o/$(echo "$1" | tr / _).o"' - {}
g++ -Wall -Wextra -Werror -Wno-deprecated-declarations $base $inc -c "$aqui/seguridad/charla.cpp" -o o/charla.o
g++ -shared -o "$aqui/build/charla.so" $(find o -name '*.o' | sort) -L"$deb/lib/x86_64-linux-gnu" -l:libggml.so.1.1.1 -l:libggml-base.so.1.1.1 \
    -Wl,--gc-sections,-z,now,-z,relro,-z,noexecstack,-z,defs,--as-needed,-rpath,'$ORIGIN' \
    -Wl,--version-script="$aqui/seguridad/charla.map" -s
