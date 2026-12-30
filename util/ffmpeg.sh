#!/bin/sh
# Compilación local, sin instalación ni red. Los fuentes se validan antes de extraerlos.
set -eu
cd "$(dirname "$0")/.."
f=ffmpeg-8.1.4.tar.xz
export LC_ALL=C SOURCE_DATE_EPOCH=1796060900
mkdir -p build
g="$(mktemp -d "$PWD/build/llavero.XXXXXX")"
echo '8155bdaf6640bfcec206d543a152832d1737a225eb64edf7d9e4f912f0f04bac  terceros/ffmpeg-8.1.4.tar.xz' | sha256sum -c -
gpg --no-options --homedir "$g" --batch --no-autostart --import terceros/ffmpeg-keys.asc
gpg --no-options --homedir "$g" --batch --no-auto-key-retrieve --status-fd=1 --verify "terceros/$f.asc" "terceros/$f" | grep -q '^\[GNUPG:\] VALIDSIG FCF986EA15E6E293A5644F10B4322F04D67658D8 '
tar -xf "terceros/$f" -C build
deb="$PWD/build/debian/extraido/usr"
mkdir -p build/pc
sed -e "s|^prefix=/usr|prefix=$deb|" -e 's/ -ldav1d$/ -l:libdav1d.so.7/' "$deb/lib/x86_64-linux-gnu/pkgconfig/dav1d.pc" >build/pc/dav1d.pc
export PKG_CONFIG_PATH="$PWD/build/pc"
cd build/ffmpeg-8.1.4
./configure --disable-autodetect --disable-network --disable-protocols --disable-programs \
 --disable-doc --disable-debug --disable-everything --disable-devices --disable-filters \
 --disable-avdevice --disable-avfilter --disable-swresample --disable-x86asm --enable-pic \
 --enable-zlib --enable-pthreads --enable-small --enable-swscale --disable-shared --enable-static \
 --enable-demuxer=mov,matroska,avi,mpegps,mpegts,mpegvideo,h264,hevc,gif,apng,webp,asf,flv,ogg,mjpeg \
 --enable-libdav1d --enable-decoder=libdav1d,h264,hevc,vp8,vp9,mpeg1video,mpeg2video,mpeg4,mjpeg,mjpegb,png,gif,apng,bmp,tiff,webp,prores,dvvideo,ffv1,msmpeg4v3,cinepak,theora,h263,h263i,rawvideo,wmv2,wmv3,vc1,flv,qtrle \
 --enable-parser=av1,h264,hevc,vp8,vp9,mpeg4video,mpegvideo,mjpeg,png,webp,h263,vc1,gif \
 --extra-cflags="-fstack-protector-strong -ffile-prefix-map=$PWD=."
grep -q '^#define CONFIG_NETWORK 0$' config.h
grep -q '^#define CONFIG_LIBDAV1D_DECODER 1$' config_components.h
grep -q '^#define CONFIG_CINEPAK_DECODER 1$' config_components.h
if grep -E '^#define CONFIG_.*_PROTOCOL 1$' config_components.h; then exit 1; fi
make -j"${JOBS:-4}"
