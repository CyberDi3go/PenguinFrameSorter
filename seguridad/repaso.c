/* SPDX-License-Identifier: GPL-3.0-or-later
 * ES · Motor de la segunda IA en la tarjeta gráfica. Programa propio, sin Python
 * ni consola, con el mismo encierro que grafica.c. Recibe unas instrucciones fijas
 * y después fotos ya reducidas a píxeles, con una pregunta corta y las respuestas
 * que valen. Devuelve una de ellas y lo segura que está. El modelo grande puede escribir
 * antes una frase con lo que ve, que solo lee el proceso que pregunta. No conoce archivos,
 * nombres de personas, rutas, fotos completas ni el catálogo. De una búsqueda solo ve qué cosa se busca.
 * EN · Second AI engine for the graphics card. Same confinement as grafica.c. It
 * takes fixed instructions and then reduced pixels, with a short question and the
 * allowed answers, and returns one of them with its confidence. The large model may first
 * write a sentence with what it sees, read only by the asking process. It never sees files,
 * people's names, paths, full photos or the catalog. Of a search it only sees the thing searched.
 */
#include "tarjeta.h"

#ifndef PROCESADOR
#define PROCESADOR "/app/bin/nucleo/lib/motores"
#endif
/* Suficiente para las instrucciones, una foto y su respuesta. */
#define CONTEXTO 2048
#define LADO 1024
#define RESPUESTA 768
/* Los dos modelos. «memoria» es lo que ocupa en la tarjeta, en MiB. Con menos libre no
 * se abre. El grande va en partes y llama.cpp las encuentra desde la primera. */
struct pieza { const char *ruta,*suma; };
static const struct modelo { uint64_t memoria; struct pieza red[5],ojos; } MODELO[2]={
    {4600,{{MODELOS "/charla.gguf","66358cb18bb6b3b1b6675aa412c7a88ef01d228f481184d13668e5201c730a0a"}},
     {MODELOS "/charla-ojos.gguf","30ba2c7dd3127a4561b6cba9d13d0f711c91bdb38742e2f56d73c8cb596bd06d"}},
    {8800,{{MODELOS "/fuerte-00001-of-00004.gguf","8958d34ca6b2da9b8c9171c473d9a36fe0073cc024251f1a54e1acf11e3820f4"},
           {MODELOS "/fuerte-00002-of-00004.gguf","074f3fe3932a6f152b2f14a9a78b3b8fdb4bc89d47d5ad85dbec65975aab9b28"},
           {MODELOS "/fuerte-00003-of-00004.gguf","193a5f21ebe93efedae30a31bbba94a00908ed45daeec226ebc15d26ce47ccc6"},
           {MODELOS "/fuerte-00004-of-00004.gguf","8313125ae0884fbabcc478012658010a6e87fa72e4793c3c58f33a81f592d86b"}},
     {MODELOS "/fuerte-ojos.gguf","cb018338a7538a9814d994bfe54644c71eb7ed54e31eae2f721e45fd3c260da7"}}};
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
int charla_foto(void *q,const struct parte *p,size_t n);
int charla_turno(void *q,const struct parte *p,size_t n,const char *gramatica,int maximo,char *salida,size_t cabe,double *seguro);
int charla_reparto(void *q,const struct parte *p,size_t n,const char *const *nombres,int cuantos,int maximo,double *reparto,char *salida,size_t cabe);

typedef struct { char tarjeta[64]; uint64_t memoria; double segundos; } Hola;

static double ahora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return (double)t.tv_sec+(double)t.tv_nsec*1e-9; }

/* El archivo que se va a cargar es el esperado. La carpeta no admite cambios. */
static void comprobar(const struct pieza *p) {
    struct stat t;
    int fd=open(p->ruta,O_RDONLY|O_CLOEXEC|O_NOFOLLOW);
    EXIGE(fd>=0 && !fstat(fd,&t) && S_ISREG(t.st_mode) && t.st_size>1024 && t.st_size<(off_t)4<<30,72);
    void *d=mmap(NULL,(size_t)t.st_size,PROT_READ,MAP_PRIVATE,fd,0);
    EXIGE(d!=MAP_FAILED,72);
    madvise(d,(size_t)t.st_size,MADV_SEQUENTIAL);
    exige_suma(d,(size_t)t.st_size,p->suma);
    munmap(d,(size_t)t.st_size); close(fd);
}
/* Un texto con su longitud delante. Nunca más largo que lo que cabe. */
static char *texto(uint32_t *n,uint32_t *control,int vacio) {
    uint32_t c[2];
    EXIGE(!recibe(c,sizeof(c)) && (c[0]>0 || vacio) && c[0]<=16384 && c[1]<2,62);
    char *t=calloc(1,(size_t)c[0]+1);
    EXIGE(t && (!c[0] || (!recibe(t,c[0]) && !memchr(t,0,c[0]))),62);
    *n=c[0]; *control=c[1];
    return t;
}
/* Lo que envuelve cada turno. Cambia con el modelo y llega con las instrucciones. */
static struct parte antes,luego;
static struct parte trozo(int vacio) {
    uint32_t n,control; struct parte p={0};
    p.texto=texto(&n,&control,vacio); p.largo=n; p.control=control;
    return p;
}
static void olvida(struct parte *p) {
    explicit_bzero((void *)(uintptr_t)p->texto,p->largo);
    free((void *)(uintptr_t)p->texto);
}
static void base(void *ia,uint32_t n) {
    struct parte p[8]={{0}};
    EXIGE(n>=1 && n<=8,62);
    for(uint32_t i=0;i<n;i++) p[i]=trozo(0);
    EXIGE(charla_base(ia,p,n)>0,53);
    for(uint32_t i=0;i<n;i++) olvida(p+i);
}
/* Cuánto le toca a cada nombre de una lista, uno por línea. Con la primera línea vacía
 * describe antes la foto. Contesta con la descripción y, en la última línea, el número de
 * los nombres que cuentan y sus millonésimas. */
static int repartir(void *ia,const struct parte *p,size_t n,const char *lista,char *salida) {
    char *copia=strdup(lista),*resto=NULL; const char *nombres[64]; double parte[64]; int cuantos=0;
    EXIGE(copia,62);
    for(char *s=strtok_r(copia,"\n",&resto);s;s=strtok_r(NULL,"\n",&resto)) { EXIGE(cuantos<64,62); nombres[cuantos++]=s; }
    int k=charla_reparto(ia,p,n,nombres,cuantos,*lista=='\n'?60:0,parte,salida,RESPUESTA-256);
    free(copia);
    if(k<0) return -1;
    while(k>0 && salida[k-1]=='\n') k--;
    if(k) salida[k++]='\n';
    const int linea=k;
    for(int i=0;i<cuantos && k<RESPUESTA-16;i++)
        if(parte[i]>=.002) k+=snprintf(salida+k,(size_t)(RESPUESTA-k),"%s%d %d",k>linea?" ":"",i,(int)(parte[i]<1?parte[i]*1e6:1e6));
    return k>linea?k:-1;
}
/* Sin píxeles, otra pregunta sobre la misma foto, que ya está leída. */
static int mirar(void *ia,const uint8_t *rgb,uint32_t w,uint32_t h,const struct parte *duda,const char *forma,char *salida,double *seguro) {
    if(rgb) {
        const struct parte foto[2]={antes,{NULL,rgb,(uint64_t)w*h*3,w,h,0,0}};
        if(charla_foto(ia,foto,2)<=0) return -1;
    }
    struct parte p[2]; size_t n=0;
    if(duda && duda->largo) p[n++]=*duda;
    p[n++]=luego;
    if(strncmp(forma,"root ::=",8)) return repartir(ia,p,n,forma,salida);
    return charla_turno(ia,p,n,forma,100,salida,RESPUESTA,seguro);
}

int main(int argc,char **argv) {
    (void)argv;
    char icd[PATH_MAX]; struct ensayo lab={0};
    const int controlador=encerrar(argc,48,PROCESADOR,icd,&lab);

    /* En espera, sin haber abierto la tarjeta, hasta que el repaso la pida. */
    Cab c;
    if(recibe(&c,sizeof(c))) _exit(0);
    EXIGE(c.clave==CLAVE && !c.serie && c.a>=1 && c.a<=8 && c.b<4,35);
    const struct modelo *elegido=&MODELO[c.b>>1];
    alarm(PLAZO_INICIO);
    struct parte fijo[8]={{0}};
    for(uint32_t i=0;i<c.a;i++) fijo[i]=trozo(0);
    antes=trozo(0); luego=trozo(0);
    const struct parte forma=trozo(0);
    ambiente(icd,(int)(c.b&1),&lab);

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
    EXIGE(ggml_backend_dev_type(dev)==GGML_BACKEND_DEVICE_TYPE_GPU && libre>=elegido->memoria<<20,28);
    for(const struct pieza *p=elegido->red;p->ruta;p++) comprobar(p);
    comprobar(&elegido->ojos);
    void *ia=charla_abrir(PROCESADOR,elegido->red[0].ruta,elegido->ojos.ruta,2,CONTEXTO,VULKAN);
    EXIGE(ia,52);
    EXIGE(charla_base(ia,fijo,c.a)>0,53);
    uint8_t *u=malloc((size_t)LADO*LADO*3);
    EXIGE(u,54);
    /* Dibujos fijos de varias formas. Compilan los programas antes de cerrar los archivos. */
    static const uint32_t FORMAS[][2]={{1024,1024},{1024,768},{576,1024},{1024,1024}};
    char y[RESPUESTA]; double una=0;
    for(size_t k=0;k<sizeof(FORMAS)/sizeof(*FORMAS);k++) {
        const uint32_t w=FORMAS[k][0],h=FORMAS[k][1];
        for(uint32_t i=0;i<w*h*3;i++) u[i]=(uint8_t)(i*37+i/679);
        double t0=ahora();
        EXIGE(mirar(ia,u,w,h,NULL,forma.texto,y,NULL)>0,57);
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
    int leida=0;
    for(uint32_t serie=1;;serie++) {
        if(recibe(&c,sizeof(c))) _exit(0);
        /* Con ancho, una foto y su pregunta. Sin ancho, otras instrucciones. Sin ninguno
         * de los dos, otra pregunta sobre la foto anterior. */
        EXIGE(c.clave==CLAVE && c.serie==serie && c.a<=LADO && c.b<=LADO && (c.b || (!c.a && leida)),61);
        alarm(PLAZO);
        if(!c.a && c.b) {
            /* El modelo sigue cargado. */
            base(ia,c.b); leida=0;
            Cab z={CLAVE,serie,1,0};
            envia(&z,sizeof(z)); envia("",1);
            alarm(0);
            continue;
        }
        struct parte duda=trozo(1),valen=trozo(0);
        const size_t pix=(size_t)c.a*c.b*3;
        EXIGE(!pix || !recibe(u,pix),62);
#ifdef LABORATORIO
        if(lab.parar && ++turno>1) provocar(&lab);
#endif
        double seguro=0;
        int k=mirar(ia,pix?u:NULL,c.a,c.b,&duda,valen.texto,y,&seguro);
        EXIGE(k>0 && k<=RESPUESTA,57);
        leida=1;
        /* La respuesta y, en millonésimas, lo segura que está frente a las otras que valían. */
        Cab z={CLAVE,serie,(uint32_t)k,seguro>0 && seguro<=1?(uint32_t)(seguro*1e6):0};
        envia(&z,sizeof(z)); envia(y,(size_t)k);
        /* No conservar nada de una foto en la memoria del proceso. */
        explicit_bzero(u,pix); explicit_bzero(y,sizeof(y));
        olvida(&duda); olvida(&valen);
        alarm(0);
    }
}
