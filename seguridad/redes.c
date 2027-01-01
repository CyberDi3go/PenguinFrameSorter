/* SPDX-License-Identifier: GPL-3.0-or-later
 * Únicamente para redes comprobadas por SHA-256, sin extensiones: YuNet y
 * SFace por un lado y los codificadores visuales y de texto por otro.
 */
#include "onnxruntime_c_api.h"
#include "limites.h"
#include <malloc.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    OrtEnv *env;
    OrtSession *red;
    OrtMemoryInfo *mem;
    OrtAllocator *al;
    char *entra, *sale[16];
    size_t n;
} Red;
static const OrtApi *api;
static void descartar(void *a,OrtLoggingLevel b,const char *c,const char *d,const char *e,const char *f) {
    (void)a;(void)b;(void)c;(void)d;(void)e;(void)f;
}
static int fallo(OrtStatus *s) {
    if(!s) return 0;
    api->ReleaseStatus(s);
    return 1;
}
#define OK(x) if(fallo(api->x)) goto error

void soltar(Red *r) {
    if(!r) return;
    if(r->entra) fallo(api->AllocatorFree(r->al,r->entra));
    for(int i=0;i<16;++i) if(r->sale[i]) fallo(api->AllocatorFree(r->al,r->sale[i]));
    if(r->mem) api->ReleaseMemoryInfo(r->mem);
    if(r->red) api->ReleaseSession(r->red);
    if(r->env) api->ReleaseEnv(r->env);
    free(r);
}
static Red *abrir(const void *datos,size_t tam) {
    api=OrtGetApiBase()->GetApi(ORT_API_VERSION);
    if(!api) return NULL;
    Red *r=calloc(1,sizeof(Red));
    OrtSessionOptions *opts=NULL;
    if(!r) return NULL;
    OK(CreateEnvWithCustomLogger(descartar,NULL,ORT_LOGGING_LEVEL_FATAL,"local",&r->env));
    OK(DisableTelemetryEvents(r->env));
    OK(CreateSessionOptions(&opts));
    OK(SetIntraOpNumThreads(opts,1));
    OK(SetInterOpNumThreads(opts,1));
    OK(SetSessionGraphOptimizationLevel(opts,ORT_ENABLE_EXTENDED));
    /* Los pesos fuera de la reserva común. Así se devuelve la copia que sobra al
     * prepararlos, que ocupa tanto como ellos. Los resultados son los mismos. */
    OK(AddSessionConfigEntry(opts,"session.use_device_allocator_for_initializers","1"));
    OK(CreateSessionFromArray(r->env,datos,tam,opts,&r->red));
    OK(GetAllocatorWithDefaultOptions(&r->al));
    OK(SessionGetInputName(r->red,0,r->al,&r->entra));
    OK(SessionGetOutputCount(r->red,&r->n));
    if(r->n>16 || r->n<1) goto error;
    for(size_t i=0;i<r->n;i++) { OK(SessionGetOutputName(r->red,i,r->al,&r->sale[i])); }
    OK(CreateCpuMemoryInfo(OrtArenaAllocator,OrtMemTypeDefault,&r->mem));
    api->ReleaseSessionOptions(opts);
    malloc_trim(0);
    return r;
error:
    if(opts) api->ReleaseSessionOptions(opts);
    soltar(r);
    return NULL;
}
Red *cargar(const void *datos,size_t tam) {
    if(tam<32 || tam>16*1024*1024 || !pf_tramo(datos,tam,tam,1)) return NULL;
    return abrir(datos,tam);
}
/* Los pesos ocupan hasta 1,9 GiB. ONNX no admite más de 2 GiB en un archivo. */
Red *pf_cargar_codificador(const void *datos,size_t tam) {
    if(tam<1024 || tam>(size_t)1900*1024*1024 || !pf_tramo(datos,tam,tam,1)) return NULL;
    Red *r=abrir(datos,tam);
    if(r && r->n!=1) { soltar(r); r=NULL; }
    return r;
}
const char *nombre(Red *r, int i) { return r && i>=0 && i<(int)r->n ? r->sale[i]:NULL; }

int pf_inferir_v2(Red *r,void *x,size_t nx,int lado,void *y,size_t ny,void *ns,size_t nn) {
    if(!r || !api || !r->n || r->n>16 || (lado!=112 && lado!=640)) return -1;
    const size_t limite=200000;
    if(!pf_tramo(x,nx,(size_t)3*lado*lado*sizeof(float),_Alignof(float)) ||
       !pf_tramo(y,ny,limite*sizeof(float),_Alignof(float)) ||
       !pf_tramo(ns,nn,16*sizeof(int),_Alignof(int)) ||
       !pf_tres(x,nx,y,ny,ns,nn)) return -1;
    float *buf=y;
    int *cuentas=ns;
    const int64_t dims[]={1,3,lado,lado};
    OrtValue *in=NULL,*out[16]={NULL};
    OrtTensorTypeAndShapeInfo *shape=NULL;
    size_t pos=0;
    int res=-1;
    OK(CreateTensorWithDataAsOrtValue(r->mem,x,nx,dims,4,
                                      ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT,&in));
    OK(Run(r->red,NULL,(const char*const*)&r->entra,(const OrtValue*const*)&in,1,
           (const char*const*)r->sale,r->n,out));
    for(size_t i=0;i<r->n;i++) {
        size_t n;
        ONNXTensorElementDataType tipo;
        void *v=NULL;
        OK(GetTensorTypeAndShape(out[i],&shape));
        OK(GetTensorShapeElementCount(shape,&n));
        OK(GetTensorElementType(shape,&tipo));
        if(!n || n>limite-pos || tipo!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT) goto error;
        OK(GetTensorMutableData(out[i],&v));
        if(!v) goto error;
        memcpy(buf+pos,v,n*sizeof(float));
        pos+=n;
        cuentas[i]=(int)n;
        api->ReleaseTensorTypeAndShapeInfo(shape);
        shape=NULL;
    }
    res=(int)r->n;
error:
    if(shape) api->ReleaseTensorTypeAndShapeInfo(shape);
    if(in) api->ReleaseValue(in);
    for(size_t i=0;i<r->n;i++) if(out[i]) api->ReleaseValue(out[i]);
    return res;
}

/* Un codificador recibe una imagen [1,3,lado,lado] o una frase [1,fichas,ancho]
 * y devuelve un solo vector [1,salida]. Ninguna otra forma se ejecuta. */
int pf_codificar(Red *r,void *x,size_t nx,int a,int b,int c,void *y,size_t ny,int salida) {
    if(!r || !api || r->n!=1 || salida<256 || salida>2048) return -1;
    const int imagen=a==3 && b==c && b>=196 && b<=640;
    const int frase=a==0 && b>=1 && b<=77 && c>=256 && c<=2048;
    if(imagen==frase) return -1;
    const size_t total=(size_t)(imagen?3:1)*(size_t)b*(size_t)c*sizeof(float);
    if(!pf_tramo(x,nx,total,_Alignof(float)) ||
       !pf_tramo(y,ny,(size_t)salida*sizeof(float),_Alignof(float)) ||
       !pf_separados(x,nx,y,ny)) return -1;
    const int64_t di[]={1,3,b,c},df[]={1,b,c};
    OrtValue *in=NULL,*out=NULL;
    OrtTensorTypeAndShapeInfo *shape=NULL;
    ONNXTensorElementDataType tipo;
    size_t n=0;
    void *v=NULL;
    int res=-1;
    OK(CreateTensorWithDataAsOrtValue(r->mem,x,nx,imagen?di:df,imagen?4:3,
                                      ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT,&in));
    OK(Run(r->red,NULL,(const char*const*)&r->entra,(const OrtValue*const*)&in,1,
           (const char*const*)r->sale,1,&out));
    OK(GetTensorTypeAndShape(out,&shape));
    OK(GetTensorShapeElementCount(shape,&n));
    OK(GetTensorElementType(shape,&tipo));
    if(n!=(size_t)salida || tipo!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT) goto error;
    OK(GetTensorMutableData(out,&v));
    if(!v) goto error;
    memcpy(y,v,n*sizeof(float));
    res=0;
error:
    if(shape) api->ReleaseTensorTypeAndShapeInfo(shape);
    if(in) api->ReleaseValue(in);
    if(out) api->ReleaseValue(out);
    return res;
}
