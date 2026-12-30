SHELL := /bin/bash
CC := gcc
F := build/ffmpeg-8.1.4
CFLAGS := -std=gnu17 -O3 -Wall -Wextra -Werror -fPIC -fstack-protector-strong -D_FORTIFY_SOURCE=3 -ffile-prefix-map=$(CURDIR)=.
LD := -Wl,-z,relro,-z,now,-z,noexecstack
SO := $(CFLAGS) $(LD) -shared -Wl,-z,defs
LIB := build/barrera.so build/video.so build/redes.so build/calculo.so build/jxl.so
all: $(LIB)
build:
	mkdir -p build
build/barrera.so: seguridad/barrera.c seguridad/filtro.h | build
	$(CC) $(SO) $< -o $@
$(F)/libavformat/libavformat.a: util/ffmpeg.sh terceros/ffmpeg-8.1.4.tar.xz
	./util/ffmpeg.sh
build/video.so: seguridad/video.c $(F)/libavformat/libavformat.a | build
	$(CC) $(SO) -I$(F) $< -o $@ -Wl,--exclude-libs,ALL -Wl,--start-group $(F)/{libavformat/libavformat,libavcodec/libavcodec,libswscale/libswscale,libavutil/libavutil}.a -Wl,--end-group -lm -lz -l:libdav1d.so.7 -pthread
build/redes.so: seguridad/redes.c seguridad/onnxruntime_c_api.h seguridad/limites.h | build
	$(CC) $(SO) $< -o $@ -l:libonnxruntime.so.1.21 -lm
build/calculo.so: seguridad/calculo.c seguridad/limites.h | build
	$(CC) $(SO) $< -o $@ -lm
build/jxl.so: seguridad/jxl.c build/debian/extraido/usr/include/jxl/decode.h | build
	$(CC) $(SO) -Ibuild/debian/extraido/usr/include $< -o $@ -l:libjxl.so.0.11
VULKAN := build/debian/extraido/usr/include/vulkan/vulkan.h
all: build/vulkan.so build/matriz.spv
all: build/libtesseract.so.5 build/libzbar.so.0
build/libtesseract.so.5: util/ocr.py build/debian/fuentes/tesseract/tesseract_5.5.0.orig.tar.gz
	/usr/bin/python3 -B util/ocr.py ocr
build/libzbar.so.0: util/ocr.py seguridad/zbar.map build/debian/fuentes/zbar/zbar_0.23.93.orig.tar.gz
	/usr/bin/python3 -B util/ocr.py codigos
build/vulkan.so: seguridad/vulkan.c seguridad/limites.h $(VULKAN) | build
	$(CC) $(SO) -Ibuild/debian/extraido/usr/include $< -o $@ -l:libvulkan.so.1
build/vulkan-qa.so: seguridad/vulkan.c seguridad/limites.h $(VULKAN) | build
	$(CC) $(SO) -DLABORATORIO -Ibuild/debian/extraido/usr/include $< -o $@ -l:libvulkan.so.1
build/matriz.spv: seguridad/matriz.comp util/sombreador.py
	/usr/bin/python3 -B util/sombreador.py
