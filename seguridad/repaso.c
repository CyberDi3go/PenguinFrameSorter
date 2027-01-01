/* SPDX-License-Identifier: GPL-3.0-or-later
 * ES · Motor de la segunda IA en la tarjeta gráfica. Programa propio, sin Python
 * ni consola, con el mismo encierro que grafica.c. Recibe unas instrucciones fijas
 * y después fotos ya reducidas a píxeles. Devuelve el nombre de un tema por foto.
 * No conoce nombres, rutas, fotos completas, catálogo ni lo que escribe la persona.
 * EN · Second AI engine for the graphics card. Same confinement as grafica.c. It
 * takes fixed instructions and then reduced pixels, and returns one topic name per
 * photo. It never sees names, paths, full photos or what the person types.
 */
#include "tarjeta.h"

#define RED "charla.gguf"
#define OJOS "charla-ojos.gguf"
#ifndef PROCESADOR
#define PROCESADOR "/app/bin/nucleo/lib/motores"
#endif
/* Suficiente para las instrucciones, una foto y su respuesta. */
#define CONTEXTO 2048
#define LADO 1024
#define RESPUESTA 120
/* Lo que ocupa en la tarjeta. Con menos memoria libre trabaja el procesador. */
#define MEMORIA (4600ull<<20)
#ifdef LABORATORIO
#define PLAZO_INICIO 5400
#define PLAZO 1800
#else
#define PLAZO_INICIO 280
#define PLAZO 60
#endif

/* Puente a llama.cpp, el mismo archivo que usa el asistente. */
struct parte { const char *texto; const unsigned char *rgb; uint64_t largo; uint32_t w,h,control,reserva; };
void *charla_abrir(const char *motores,const char *red,const char *ojos,int hilos,int contexto,const char *tarjeta);
int charla_base(void *q,const struct parte *p,size_t n);
int charla_turno(void *q,const struct parte *p,size_t n,const char *gramatica,int maximo,char *salida,size_t cabe,double *seguro);

typedef struct { char tarjeta[64]; uint64_t memoria; double segundos; } Hola;

static double ahora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return (double)t.tv_sec+(double)t.tv_nsec*1e-9; }

/* El archivo que se va a cargar es el esperado. La carpeta no admite cambios. */
static void comprobar(const char *ruta,const char *suma) {
    struct stat t;
    int fd=open(ruta,O_RDONLY|O_CLOEXEC|O_NOFOLLOW);
    EXIGE(fd>=0 && !fstat(fd,&t) && S_ISREG(t.st_mode) && t.st_size>1024 && t.st_size<(off_t)4<<30,72);
    void *d=mmap(NULL,(size_t)t.st_size,PROT_READ,MAP_PRIVATE,fd,0);
    EXIGE(d!=MAP_FAILED,72);
    madvise(d,(size_t)t.st_size,MADV_SEQUENTIAL);
    exige_suma(d,(size_t)t.st_size,suma);
    munmap(d,(size_t)t.st_size); close(fd);
}
/* Un texto con su longitud delante. Nunca más largo que lo que cabe. */
static char *texto(uint32_t *n,uint32_t *control) {
    uint32_t c[2];
    EXIGE(!recibe(c,sizeof(c)) && c[0]>0 && c[0]<=16384 && c[1]<2,62);
    char *t=calloc(1,(size_t)c[0]+1);
    EXIGE(t && !recibe(t,c[0]) && !memchr(t,0,c[0]),62);
    *n=c[0]; *control=c[1];
    return t;
}
static int mirar(void *ia,const uint8_t *rgb,uint32_t w,uint32_t h,const char *forma,char *salida) {
    static const char antes[]="<|im_start|>user\n",luego[]="<|im_end|>\n<|im_start|>assistant\n";
    struct parte p[3]={{antes,NULL,sizeof(antes)-1,0,0,1,0},{NULL,rgb,(uint64_t)w*h*3,w,h,0,0},{luego,NULL,sizeof(luego)-1,0,0,1,0}};
    return charla_turno(ia,p,3,forma,40,salida,RESPUESTA,NULL);
}

int main(int argc,char **argv) {
    (void)argv;
    char icd[PATH_MAX]; struct ensayo lab={0};
    const int controlador=encerrar(argc,48,PROCESADOR,icd,&lab);

    /* En espera, sin haber abierto la tarjeta, hasta que el repaso la pida. */
    Cab c;
    if(recibe(&c,sizeof(c))) _exit(0);
    EXIGE(c.clave==CLAVE && !c.serie && c.a>=1 && c.a<=8 && c.b<2,35);
    alarm(PLAZO_INICIO);
    struct parte base[8]={{0}}; uint32_t n,control;
    for(uint32_t i=0;i<c.a;i++) { base[i].texto=texto(&n,&control); base[i].largo=n; base[i].control=control; }
    char *forma=texto(&n,&control);
    ambiente(icd,(int)c.b,&lab);

    /* Primero la tarjeta. Si no tiene sitio, no merece la pena leer el modelo. */
    EXIGE(ggml_backend_load(VULKAN),50);
    ggml_backend_dev_t dev=ggml_backend_dev_count()==1?ggml_backend_dev_get(0):NULL;
    EXIGE(dev,51);
    size_t libre=0,total=0;
    ggml_backend_dev_memory(dev,&libre,&total);
    /* Una integrada comparte la memoria y va más despacio que el procesador. */
#ifdef LABORATORIO
    if(!lab.sin_nodo)
#endif
    EXIGE(ggml_backend_dev_type(dev)==GGML_BACKEND_DEVICE_TYPE_GPU && libre>=MEMORIA,28);
    comprobar(MODELOS "/" RED,"66358cb18bb6b3b1b6675aa412c7a88ef01d228f481184d13668e5201c730a0a");
    comprobar(MODELOS "/" OJOS,"30ba2c7dd3127a4561b6cba9d13d0f711c91bdb38742e2f56d73c8cb596bd06d");
    void *ia=charla_abrir(PROCESADOR,MODELOS "/" RED,MODELOS "/" OJOS,2,CONTEXTO,VULKAN);
    EXIGE(ia,52);
    EXIGE(charla_base(ia,base,c.a)>0,53);
    uint8_t *u=malloc((size_t)LADO*LADO*3);
    EXIGE(u,54);
    /* Dibujos fijos de varias formas. Compilan los programas antes de cerrar los archivos. */
    static const uint32_t FORMAS[][2]={{512,512},{512,384},{288,512},{512,512}};
    char y[RESPUESTA]; double una=0;
    for(size_t k=0;k<sizeof(FORMAS)/sizeof(*FORMAS);k++) {
        const uint32_t w=FORMAS[k][0],h=FORMAS[k][1];
        for(uint32_t i=0;i<w*h*3;i++) u[i]=(uint8_t)(i*37+i/679);
        double t0=ahora();
        EXIGE(mirar(ia,u,w,h,forma,y)>0,57);
        una=ahora()-t0;
    }
    /* El modelo ya está en memoria. Ningún archivo queda abierto. */
    for(int i=3;i<256;i++) {
        struct stat t;
        if(!fstat(i,&t) && ((S_ISREG(t.st_mode) && t.st_nlink) || S_ISDIR(t.st_mode))) close(i);
    }
    EXIGE(!g_servicio(controlador),58);
    alarm(0);
    Cab r={CLAVE,0,LADO,RESPUESTA}; Hola h={"",total,una};
    snprintf(h.tarjeta,sizeof(h.tarjeta),"%s",ggml_backend_dev_description(dev));
    envia(&r,sizeof(r)); envia(&h,sizeof(h));
#ifdef LABORATORIO
    int turno=0;
#endif
    for(uint32_t serie=1;;serie++) {
        if(recibe(&c,sizeof(c))) _exit(0);
        EXIGE(c.clave==CLAVE && c.serie==serie && c.a>=1 && c.a<=LADO && c.b>=1 && c.b<=LADO,61);
        alarm(PLAZO);
        const size_t pix=(size_t)c.a*c.b*3;
        EXIGE(!recibe(u,pix),62);
#ifdef LABORATORIO
        if(lab.parar && ++turno>1) provocar(&lab);
#endif
        int k=mirar(ia,u,c.a,c.b,forma,y);
        EXIGE(k>0 && k<=RESPUESTA,57);
        Cab z={CLAVE,serie,(uint32_t)k,0};
        envia(&z,sizeof(z)); envia(y,(size_t)k);
        /* No conservar nada de una foto en la memoria del proceso. */
        explicit_bzero(u,pix); explicit_bzero(y,sizeof(y));
        alarm(0);
    }
}
