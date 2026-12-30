/* Generador de prueba sin argumentos ni ficheros de entrada. Solo emite una
 * animación de cuatro tarjetas de color sintéticas por su salida estándar. */
#include <jxl/encode.h>
#include <stdint.h>
#include <unistd.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    if(getuid()==0 || isatty(STDOUT_FILENO)) return 1;
    JxlEncoder *e=JxlEncoderCreate(NULL);
    if(!e) return 2;
    JxlBasicInfo info;
    JxlEncoderInitBasicInfo(&info);
    info.xsize=192;
    info.ysize=144;
    info.uses_original_profile=JXL_TRUE;
    info.have_animation=JXL_TRUE;
    info.animation.tps_numerator=1000;
    info.animation.tps_denominator=1;
    if(JxlEncoderSetBasicInfo(e,&info)!=JXL_ENC_SUCCESS) return 3;
    JxlColorEncoding c;
    JxlColorEncodingSetToSRGB(&c,JXL_FALSE);
    if(JxlEncoderSetColorEncoding(e,&c)!=JXL_ENC_SUCCESS) return 4;
    JxlEncoderFrameSettings *fs=JxlEncoderFrameSettingsCreate(e,NULL);
    if(!fs || JxlEncoderSetFrameLossless(fs,JXL_TRUE)!=JXL_ENC_SUCCESS) return 5;
    const JxlPixelFormat formato={3,JXL_TYPE_UINT8,JXL_NATIVE_ENDIAN,0};
    const uint8_t rgb[4][3]={{195,22,44},{38,187,86},{39,112,235},{208,151,35}};
    const int ms[4]={100,300,800,400};
    uint8_t imagen[192*144*3];
    for(int i=0;i<4;i++) {
        JxlFrameHeader h;
        JxlEncoderInitFrameHeader(&h);
        h.duration=ms[i];
        if(JxlEncoderSetFrameHeader(fs,&h)!=JXL_ENC_SUCCESS) return 6;
        for(size_t p=0;p<sizeof(imagen);p+=3) memcpy(imagen+p,rgb[i],3);
        if(JxlEncoderAddImageFrame(fs,&formato,imagen,sizeof(imagen))!=JXL_ENC_SUCCESS)
            return 7;
    }
    JxlEncoderCloseInput(e);
    uint8_t datos[65536],*p=datos;
    size_t n=sizeof(datos);
    if(JxlEncoderProcessOutput(e,&p,&n)!=JXL_ENC_SUCCESS) return 8;
    JxlEncoderDestroy(e);
    return fwrite(datos,1,sizeof(datos)-n,stdout)==sizeof(datos)-n?0:9;
}
