/* SPDX-License-Identifier: GPL-3.0-or-later
 * Únicamente para YuNet / SFace comprobados por SHA-256, sin extensiones.
 */
#include "onnxruntime_c_api.h"
#include "limites.h"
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
Red *cargar(const void *datos,size_t tam) {
    if(tam<32 || tam>16*1024*1024 || !pf_tramo(datos,tam,tam,1)) return NULL;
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
    OK(CreateSessionFromArray(r->env,datos,tam,opts,&r->red));
    OK(GetAllocatorWithDefaultOptions(&r->al));
    OK(SessionGetInputName(r->red,0,r->al,&r->entra));
    OK(SessionGetOutputCount(r->red,&r->n));
    if(r->n>16 || r->n<1) goto error;
    for(size_t i=0;i<r->n;i++) { OK(SessionGetOutputName(r->red,i,r->al,&r->sale[i])); }
    OK(CreateCpuMemoryInfo(OrtArenaAllocator,OrtMemTypeDefault,&r->mem));
    api->ReleaseSessionOptions(opts);
    return r;
error:
    if(opts) api->ReleaseSessionOptions(opts);
    soltar(r);
    return NULL;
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
