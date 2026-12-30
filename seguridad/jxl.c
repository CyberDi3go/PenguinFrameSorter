/* SPDX-License-Identifier: GPL-3.0-or-later
 * Entrada en memoria, salida RGB de un instante. Sin ficheros auxiliares.
 * El recuento incluye solo cuadros de presentación de libjxl. */
#include <jxl/decode.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

struct JxlDatos {
    uint32_t w,h,animacion,profundidad;
    size_t talla,perfil;
    unsigned char *rgb,*icc;
    uint32_t cuadros,indice;
    double duracion,instante;
    double finales[18];
};

void devolver_jxl(struct JxlDatos *r) {
    free(r->rgb);
    free(r->icc);
    memset(r,0,sizeof(*r));
}

/* Sin búfer de píxeles. Limitar también el número de cabeceras a visitar. */
static int cronologia(JxlDecoder *d,const unsigned char *b,size_t tam,
                      double t,struct JxlDatos *r) {
    double unidad=0;
    int basica=0,color=0;
    if(JxlDecoderSubscribeEvents(d,JXL_DEC_BASIC_INFO|JXL_DEC_COLOR_ENCODING|JXL_DEC_FRAME)
       || JxlDecoderSetInput(d,b,tam)) return -1;
    JxlDecoderCloseInput(d);
    for(int paso=0;paso<4110;paso++) {
        JxlDecoderStatus e=JxlDecoderProcessInput(d);
        if(e==JXL_DEC_BASIC_INFO) {
            JxlBasicInfo i;
            if(basica || JxlDecoderGetBasicInfo(d,&i)!=JXL_DEC_SUCCESS) return -1;
            if(!i.xsize || !i.ysize || i.xsize>64000 || i.ysize>64000 ||
                (uint64_t)i.xsize*i.ysize>120000000) return -1;
            basica=1;
            r->w=i.xsize; r->h=i.ysize;
            r->animacion=i.have_animation;
            r->profundidad=i.bits_per_sample;
            if(i.have_animation) {
                if(!i.animation.tps_numerator || !i.animation.tps_denominator) return -1;
                unidad=(double)i.animation.tps_denominator/i.animation.tps_numerator;
            }
        } else if(e==JXL_DEC_COLOR_ENCODING && basica && !color) {
            color=1;
            size_t n=0;
            if(!JxlDecoderGetICCProfileSize(d,JXL_COLOR_PROFILE_TARGET_DATA,&n) && n && n<4194304) {
                r->icc=malloc(n);
                if(!r->icc) return -1;
                if(!JxlDecoderGetColorAsICCProfile(d,JXL_COLOR_PROFILE_TARGET_DATA,r->icc,n))
                    r->perfil=n;
            }
            if(!r->animacion) {
                r->cuadros=1;
                return 0;
            }
        } else if(e==JXL_DEC_FRAME && basica && color && r->animacion) {
            JxlFrameHeader f;
            if(r->cuadros>=4096 || JxlDecoderGetFrameHeader(d,&f)!=JXL_DEC_SUCCESS) return -1;
            if(t>=r->duracion) {
                r->indice=r->cuadros;
                r->instante=r->duracion;
            }
            r->cuadros++;
            r->duracion+=unidad*f.duration;
            if(!isfinite(r->duracion) || r->duracion>8640000.) return -1;
            if(r->cuadros<=18) r->finales[r->cuadros-1]=r->duracion;
            if(f.is_last) return r->duracion>0 ? 0:-1;
        } else return -1;
    }
    return -1;
}

int abrir_jxl(const unsigned char *b,size_t tam,int solo,double t,struct JxlDatos *r) {
    int ok=-1;
    const JxlPixelFormat formato={3,JXL_TYPE_UINT8,JXL_NATIVE_ENDIAN,0};
    memset(r,0,sizeof(*r));
    if(!isfinite(t) || t<0 || t>8640000.) return -1;
    JxlDecoder *d=JxlDecoderCreate(NULL);
    if(!d) return -1;
    if(cronologia(d,b,tam,t,r)) goto fin;
    if(solo) { ok=0; goto fin; }
    JxlDecoderReset(d);
    if(JxlDecoderSubscribeEvents(d,JXL_DEC_FULL_IMAGE) || JxlDecoderSetInput(d,b,tam)) goto fin;
    JxlDecoderCloseInput(d);
    if(r->indice) JxlDecoderSkipFrames(d,r->indice);
    for(int paso=0;paso<6;paso++) {
        JxlDecoderStatus e=JxlDecoderProcessInput(d);
        if(e==JXL_DEC_NEED_IMAGE_OUT_BUFFER) {
            if(r->rgb || !r->w || !r->h || JxlDecoderImageOutBufferSize(d,&formato,&r->talla) ||
                r->talla!=(size_t)3*r->w*r->h) goto fin;
            r->rgb=malloc(r->talla);
            if(!r->rgb || JxlDecoderSetImageOutBuffer(d,&formato,r->rgb,r->talla)) goto fin;
        } else if(e==JXL_DEC_FULL_IMAGE && r->rgb) {
            ok=0; goto fin;
        } else goto fin;
    }
fin:
    JxlDecoderDestroy(d);
    if(ok) devolver_jxl(r);
    return ok;
}
