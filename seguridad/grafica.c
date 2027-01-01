/* SPDX-License-Identifier: GPL-3.0-or-later
 * ES · Motor de la tarjeta gráfica. Programa propio, sin Python ni consola.
 * Recibe por un solo canal píxeles ya reducidos, siempre del mismo tamaño, y
 * devuelve un vector por imagen. No conoce nombres, rutas, fotos completas,
 * catálogo ni copias. Nace antes que los demás procesos y solo existe si la
 * persona ha dado a la aplicación el permiso de la tarjeta.
 * EN · Graphics engine. Own program, no Python, no shell. One anonymous
 * stream carries fixed-size reduced pixels in and one vector per image out.
 */
#include "grafica.h"
#include <ggml.h>
#include <ggml-alloc.h>
#include <ggml-backend.h>
#include <limits.h>
#include <math.h>
#include <openssl/sha.h>
#include <poll.h>
#include <signal.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <time.h>

#ifndef PROPIA
#define PROPIA "/app/bin/nucleo/grafica"
#define MODELOS "/app/bin/modelos"
#define SISTEMA "/usr"
#define ICD "/usr/lib/x86_64-linux-gnu/GL/vulkan/icd.d/%s_icd.x86_64.json"
#endif
#define CLAVE 0x50464732u
#define LOTE 8
/* Segundos para preparar el modelo y para un lote. Pasado el plazo, termina solo. */
#ifdef LABORATORIO
#define PLAZO_INICIO 5400
#define PLAZO 1800
#else
#define PLAZO_INICIO 240
#define PLAZO 30
#endif
/* Al fallar solo cuenta un número fijo. Nunca texto, rutas ni datos. */
#define EXIGE(x,c) do { if(!(x)) fin(c); } while(0)

typedef struct { uint32_t clave,serie,a,b; } Cab;
static int canal;
__attribute__((noreturn)) static void fin(int c) {
    Cab z={CLAVE,~0u,(uint32_t)c,0};
    if(canal) (void)!write(0,&z,sizeof(z));
    _exit(c);
}
typedef struct { char tarjeta[64]; uint64_t memoria; double segundos; uint64_t dedicada; } Hola;

/* La red de imagen. El resumen es el mismo que comprueba vision.py. */
typedef struct {
    const char *nombre,*suma;
    int lado,parche,ancho,cabezas,pcabezas,capas,salida,mezcla,lote;
    float eps;
} Forma;
static const Forma FORMAS[]={
    {"preciso.onnx","0b8e040c9e6e30880075e68225ed333de922a3b2c4153d6f0a1608f9d7e005f3",384,14,1152,16,16,27,1152,4304,3,1e-6f},
};
static const Forma *F;
static ggml_backend_t motor;
static struct ggml_context *cw;

static double ahora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+t.tv_nsec*1e-9; }

/* ---- Lectura del modelo. El archivo ya coincide con su resumen. Aun así,
 * ninguna longitud se usa sin comprobar que cabe en lo que queda. ---- */
typedef struct { const uint8_t *p,*fin; } Trozo;
typedef struct { const uint8_t *datos; size_t bytes; int64_t dim[5]; int dims,tipo; } Peso;
#define MAX_PESOS 400
static Peso P[MAX_PESOS];

static uint64_t entero(Trozo *t) {
    uint64_t v=0;
    for(int i=0;i<64;i+=7) { EXIGE(t->p<t->fin,70); uint8_t c=*t->p++; v|=(uint64_t)(c&127)<<i; if(c<128) return v; }
    fin(70);
}
/* Devuelve el número de campo. Deja en r el contenido si tiene longitud o en v el valor. */
static int campo(Trozo *t,Trozo *r,uint64_t *v) {
    if(t->p>=t->fin) return 0;
    uint64_t k=entero(t); r->p=r->fin=NULL; *v=0;
    EXIGE(k>>3>0 && k>>3<64,70);
    switch(k&7) {
    case 0: *v=entero(t); break;
    case 1: EXIGE(t->fin-t->p>=8,70); t->p+=8; break;
    case 2: { uint64_t n=entero(t); EXIGE(n<=(uint64_t)(t->fin-t->p),70); r->p=t->p; r->fin=t->p+n; t->p+=n; break; }
    case 5: EXIGE(t->fin-t->p>=4,70); t->p+=4; break;
    default: fin(70);
    }
    return (int)(k>>3);
}
static void pesos(const uint8_t *d,size_t n) {
    Trozo m={d,d+n},g,i,x; uint64_t v; int c;
    while((c=campo(&m,&g,&v))) if(c==7 && g.p) while((c=campo(&g,&i,&v))) if(c==5 && i.p) {
        Peso w={0}; int num=-1;
        while((c=campo(&i,&x,&v))) {
            if(c==1) {
                if(x.p) while(x.p<x.fin) { EXIGE(w.dims<5,71); w.dim[w.dims++]=(int64_t)entero(&x); }
                else { EXIGE(w.dims<5,71); w.dim[w.dims++]=(int64_t)v; }
            } else if(c==2) w.tipo=(int)v;
            else if(c==9 && x.p) { w.datos=x.p; w.bytes=(size_t)(x.fin-x.p); }
            else if(c==8 && x.p) {
                EXIGE(x.fin-x.p>=2 && x.fin-x.p<=4 && *x.p=='p',71);
                for(num=0,x.p++;x.p<x.fin;x.p++) { EXIGE(*x.p>='0' && *x.p<='9',71); num=num*10+*x.p-'0'; }
            }
        }
        EXIGE(num>=0 && num<MAX_PESOS && !P[num].datos && w.datos,71);
        P[num]=w;
    }
}
static const uint8_t *abrir_modelo(size_t *n) {
    char ruta[PATH_MAX];
    snprintf(ruta,sizeof(ruta),"%s/%s",MODELOS,F->nombre);
    struct stat t;
    int fd=open(ruta,O_RDONLY|O_CLOEXEC|O_NOFOLLOW);
    EXIGE(fd>=0 && !fstat(fd,&t) && S_ISREG(t.st_mode) && t.st_size>1024 && t.st_size<(off_t)1900<<20,72);
    *n=(size_t)t.st_size;
    /* Una copia propia. Lo que se comprueba es exactamente lo que se usa. */
    uint8_t *d=mmap(NULL,*n,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    EXIGE(d!=MAP_FAILED,72);
    for(size_t k=0;k<*n;) { ssize_t r=read(fd,d+k,*n-k<1<<24?*n-k:1<<24); EXIGE(r>0,72); k+=(size_t)r; }
    close(fd);
    unsigned char s[32]; char h[65];
    SHA256_CTX q;
    EXIGE(SHA256_Init(&q) && SHA256_Update(&q,d,*n) && SHA256_Final(s,&q),73);
    for(int i=0;i<32;i++) snprintf(h+2*i,3,"%02x",s[i]);
    EXIGE(!memcmp(h,F->suma,64),73);
    return d;
}

static struct { struct ggml_tensor *t; void *d; } carga[MAX_PESOS];
static int ncarga;
static struct ggml_tensor *poner(struct ggml_tensor *t,void *d) {
    EXIGE(ncarga<MAX_PESOS && d,74); carga[ncarga].t=t; carga[ncarga++].d=d; return t;
}
static float valor(const Peso *w,size_t i) {
    if(w->tipo==1) { float f; memcpy(&f,w->datos+4*i,4); return f; }
    ggml_fp16_t h; memcpy(&h,w->datos+2*i,2); return ggml_fp16_to_fp32(h);
}
static size_t comprobar(int i,int64_t elementos) {
    EXIGE(i>=0 && i<MAX_PESOS && P[i].datos && (P[i].tipo==1 || P[i].tipo==10),75);
    size_t n=1; for(int k=0;k<P[i].dims;k++) { EXIGE(P[i].dim[k]>0 && P[i].dim[k]<=1<<20,75); n*=(size_t)P[i].dim[k]; EXIGE(n<=1u<<28,75); }
    EXIGE(n==(size_t)elementos && P[i].bytes==n*(P[i].tipo==1?4:2),75);
    return n;
}
/* Sesgos, normas y posiciones, en 32 bits y repetidos por imagen si hace falta. */
static struct ggml_tensor *suelto(int i,int64_t a,int64_t b,int64_t c,int veces) {
    size_t n=comprobar(i,a*b*c); float *f=malloc(n*4*(size_t)veces); EXIGE(f,74);
    for(int v=0;v<veces;v++) for(size_t k=0;k<n;k++) f[(size_t)v*n+k]=valor(P+i,k);
    return poner(ggml_new_tensor_4d(cw,GGML_TYPE_F32,a,b,c,veces),f);
}
/* ONNX guarda entrada por salida. ggml lee cada salida seguida. */
static struct ggml_tensor *matriz(int i,int64_t entra,int64_t sale) {
    comprobar(i,entra*sale); EXIGE(P[i].tipo==10 && P[i].dim[0]==entra,75);
    const size_t e=(size_t)entra,s=(size_t)sale,B=64; const uint8_t *o=P[i].datos;
    uint16_t *d=malloc(e*s*2); EXIGE(d,74);
    for(size_t x=0;x<e;x+=B) for(size_t y=0;y<s;y+=B)
        for(size_t u=x;u<e && u<x+B;u++) for(size_t v=y;v<s && v<y+B;v++) memcpy(d+v*e+u,o+2*(u*s+v),2);
    return poner(ggml_new_tensor_2d(cw,GGML_TYPE_F16,entra,sale),d);
}
static struct ggml_tensor *parches(int i,int64_t entra,int64_t sale) {
    comprobar(i,entra*sale); EXIGE(P[i].tipo==10 && P[i].dim[0]==sale,75);
    void *d=malloc((size_t)(entra*sale)*2); EXIGE(d,74); memcpy(d,P[i].datos,(size_t)(entra*sale)*2);
    return poner(ggml_new_tensor_2d(cw,GGML_TYPE_F16,entra,sale),d);
}

/* ---- Redes ---- */
typedef struct { struct ggml_tensor *w,*b; } Par;
typedef struct { Par n1,qkv,pro,n2,f1,f2; } Capa;
static struct {
    struct ggml_tensor *conv,*bconv,*pos,*consulta;
    Par ultima,kv,pro,norma,f1,f2;
    Capa c[32];
    float escala;
} R;
static int exacto=1;
static int TOK,NP;

static Par par(int w,int b,int64_t entra,int64_t sale) { Par p={matriz(w,entra,sale),suelto(b,sale,1,1,1)}; return p; }
static Par npar(int w) { Par p={suelto(w,F->ancho,1,1,1),suelto(w+1,F->ancho,1,1,1)}; return p; }
static void redactar(void) {
    const int d=F->ancho,e=3*F->parche*F->parche;
    NP=F->lado/F->parche; NP*=NP; TOK=NP;
    int i,f;
    R.conv=parches(0,e,d);
    R.bconv=suelto(1,d,1,1,1); R.pos=suelto(3,d,TOK,1,1);
    comprobar(10,1); R.escala=valor(P+10,0);
    for(int k=0;k<F->capas;k++) {
        /* Solo la primera capa intercala sus constantes de forma. */
        i=k?20+12*(k-1):4;
        f=k?i+4:12;
        R.c[k]=(Capa){npar(i),par(i+2,i+3,d,3*d),par(f,f+1,d,d),npar(f+2),par(f+4,f+5,d,F->mezcla),par(f+6,f+7,F->mezcla,d)};
    }
    f=332;
    R.ultima=npar(f); R.kv=par(f+2,f+3,d,2*d);
    R.consulta=suelto(338,d/F->pcabezas,1,F->pcabezas,LOTE);
    f=339;
    R.pro=par(f,f+1,d,d); R.norma=npar(f+2); R.f1=par(f+4,f+5,d,F->mezcla); R.f2=par(f+6,f+7,F->mezcla,d);
}
typedef struct ggml_tensor *T;
static T prod(struct ggml_context *c,T a,T b) {
    T r=ggml_mul_mat(c,a,b);
    /* Acumular en 16 bits pierde exactitud en la atención y en la salida. */
    if(exacto) EXIGE(ggml_prec_set_acc(r,GGML_PREC_F32),64);
    return r;
}
static T recta(struct ggml_context *c,T x,Par p) { return ggml_add(c,prod(c,p.w,x),p.b); }
static T norma(struct ggml_context *c,T x,Par p) { return ggml_add(c,ggml_mul(c,ggml_norm(c,x,F->eps),p.w),p.b); }
static T mezcla(struct ggml_context *c,T x,Par a,Par b) { return recta(c,ggml_gelu(c,recta(c,x,a)),b); }
/* Trozo j de n en la última dimensión, como [fichas, cabezas, lote]. */
static T trozo(struct ggml_context *c,T q,int j,int cabezas,int orden) {
    const int64_t s=F->ancho/cabezas;
    T v=ggml_view_4d(c,q,s,cabezas,q->ne[1],q->ne[2],s*4,q->nb[1],q->nb[2],(size_t)j*(size_t)F->ancho*4);
    return orden ? ggml_cont(c,ggml_permute(c,v,1,2,0,3)) : ggml_cont(c,ggml_permute(c,v,0,2,1,3));
}
static T atender(struct ggml_context *c,T q,T k,T v,float escala,int fichas,int lote) {
    T a=ggml_soft_max_ext(c,prod(c,k,q),NULL,escala,0);
    return ggml_cont_3d(c,ggml_permute(c,prod(c,v,a),0,2,1,3),F->ancho,fichas,lote);
}
static T red(struct ggml_context *c,T in,int lote) {
    T x=ggml_add(c,prod(c,R.conv,in),R.bconv);
    x=ggml_add(c,x,R.pos);
    for(int i=0;i<F->capas;i++) {
        Capa *l=R.c+i;
        T q=recta(c,norma(c,x,l->n1),l->qkv);
        T a=trozo(c,q,0,F->cabezas,0),b=trozo(c,q,1,F->cabezas,0),v=trozo(c,q,2,F->cabezas,1);
        x=ggml_add(c,x,recta(c,atender(c,a,b,v,R.escala,TOK,lote),l->pro));
        x=ggml_add(c,x,mezcla(c,norma(c,x,l->n2),l->f1,l->f2));
    }
    x=recta(c,norma(c,x,R.ultima),R.kv);
    T k=trozo(c,x,0,F->pcabezas,0),v=trozo(c,x,1,F->pcabezas,1);
    T q=ggml_cont(c,ggml_view_4d(c,R.consulta,R.consulta->ne[0],1,F->pcabezas,lote,R.consulta->nb[1],R.consulta->nb[2],R.consulta->nb[3],0));
    x=recta(c,atender(c,q,k,v,R.escala,1,lote),R.pro);
    x=ggml_add(c,x,mezcla(c,norma(c,x,R.norma),R.f1,R.f2));
    return x;
}

/* ---- Canal ---- */
static int recibe(void *p,size_t n) {
    char *c=p; while(n) { ssize_t k=recv(0,c,n,0); if(k<0 && errno==EINTR) continue; if(k<=0) return -1; c+=k; n-=(size_t)k; } return 0;
}
static void envia(const void *p,size_t n) {
    const char *c=p; while(n) { ssize_t k=write(0,c,n); EXIGE(k>0,60); c+=k; n-=(size_t)k; }
}
static void callado(enum ggml_log_level l,const char *t,void *u) {
    (void)l;(void)u;(void)t;
#ifdef LABORATORIO
    (void)!write(2,t,strlen(t));
#endif
}

/* Los controladores libres de Mesa que trae la plataforma de Flatpak. */
static const struct { const char *nucleo,*mesa; } CONTROLADOR[]={
    [AMDGPU]={"amdgpu","radeon"},[I915]={"i915","intel"},[XE]={"xe","intel"},[NOUVEAU]={"nouveau","nouveau"},
};
static ssize_t dato(int m,const char *nombre,char *b,size_t n) {
    char p[PATH_MAX]; snprintf(p,sizeof(p),"/sys/dev/char/226:%d/device/%s",m,nombre);
    int fd=open(p,O_RDONLY|O_CLOEXEC);
    if(fd<0) return -1;
    ssize_t k=read(fd,b,n-1); close(fd);
    b[k>0?k:0]=0;
    return k;
}
/* Prefiere la AMD con más memoria. Después Intel dedicada, NVIDIA con el
 * controlador libre e Intel integrada. Solo lee lo que el núcleo publica. */
static int elegir(char *dir,size_t n,int *controlador) {
    int mejor=0; unsigned long long mas=0;
    for(int m=128;m<192;m++) {
        char p[PATH_MAX],real[PATH_MAX],b[513]="\n",v[32]; struct stat t; int c=-1;
        snprintf(p,sizeof(p),"/dev/dri/renderD%d",m);
        if(lstat(p,&t) || !S_ISCHR(t.st_mode) || t.st_rdev!=makedev(226,(unsigned)m) || dato(m,"uevent",b+1,sizeof(b)-1)<=0) continue;
        for(int i=0;i<=NOUVEAU;i++) { char q[32]; snprintf(q,sizeof(q),"\nDRIVER=%s\n",CONTROLADOR[i].nucleo); if(strstr(b,q)) c=i; }
        unsigned long long vale=0;
        if(c==AMDGPU) {
            if(dato(m,"mem_info_vram_total",v,sizeof(v))<=0) continue;
            vale=strtoull(v,NULL,10);
            if(vale<(2ull<<30)-(64<<20)) continue;
        /* La integrada de Intel ocupa siempre el mismo lugar del bus. */
        } else if(c==I915 || c==XE) vale=strstr(b,"\nPCI_SLOT_NAME=0000:00:02.0\n")?1:3;
        else if(c==NOUVEAU) vale=2;
        snprintf(p,sizeof(p),"/sys/dev/char/226:%d/device",m);
        if(vale<=mas || !realpath(p,real) || strncmp(real,"/sys/devices/",13) || strlen(real)>=n) continue;
        mas=vale; mejor=m; *controlador=c; strcpy(dir,real);
    }
    return mejor;
}

/* Salida y errores, siempre a la nada. */
static int salidas[3];

int main(int argc,char **argv) {
    (void)argv;
    EXIGE(argc==1 && getuid() && getuid()==geteuid() && getgid()==getegid(),20);
    EXIGE(!sin_volcados() && !prctl(PR_SET_PDEATHSIG,SIGKILL,0,0,0) && getppid()!=1 && !close_range(3,~0U,0),21);
    int nulo=open("/dev/null",O_RDWR|O_CLOEXEC);
    EXIGE(nulo>=0,21);
    for(int i=1;i<3;i++) {
#ifdef LABORATORIO
        if(i==2 && getenv("PF_HABLA")) continue;
#endif
        salidas[i]=dup2(nulo,i);
        if(salidas[i]!=i) fin(21);
    }
    close(nulo);
    struct stat t; EXIGE(!fstat(0,&t) && S_ISSOCK(t.st_mode),22);
    canal=1;
    char dir[PATH_MAX]="",nodo[64]="";
    int controlador=AMDGPU,menor=elegir(dir,sizeof(dir),&controlador);
    char icd[PATH_MAX]; snprintf(icd,sizeof(icd),ICD,CONTROLADOR[controlador].mesa);
#ifdef LABORATORIO
    int sin_nodo=getenv("PF_ICD")!=NULL;
    if(sin_nodo) snprintf(icd,sizeof(icd),"%s",getenv("PF_ICD"));
    for(int i=0;getenv("PF_CONTROLADOR") && i<=NOUVEAU;i++) if(!strcmp(getenv("PF_CONTROLADOR"),CONTROLADOR[i].nucleo)) controlador=i;
    char *ensayo=getenv("PF_ENSAYO")?strdup(getenv("PF_ENSAYO")):NULL;
    int parar=getenv("PF_FALLO")?atoi(getenv("PF_FALLO")):0,turno=0;
    EXIGE(menor || sin_nodo,26);
#else
    EXIGE(menor,26);
#endif
    if(menor) snprintf(nodo,sizeof(nodo),"/dev/dri/renderD%d",menor);

    /* Límites. Desde aquí solo ve su programa, el sistema, los modelos públicos y esa tarjeta. */
    long v=syscall(SYS_landlock_create_ruleset,NULL,0,LANDLOCK_CREATE_RULESET_VERSION);
    EXIGE(v>=5,30);
    struct rlimit ficheros={256,256},memoria={24ull<<30,24ull<<30};
    EXIGE(!setrlimit(RLIMIT_NOFILE,&ficheros) && !setrlimit(RLIMIT_AS,&memoria),30);
    struct landlock_ruleset_attr a={.handled_access_fs=G_TODOS,
        .handled_access_net=LANDLOCK_ACCESS_NET_BIND_TCP|LANDLOCK_ACCESS_NET_CONNECT_TCP,
        .scoped=v>=6?LANDLOCK_SCOPE_ABSTRACT_UNIX_SOCKET|LANDLOCK_SCOPE_SIGNAL:0};
    int rs=(int)syscall(SYS_landlock_create_ruleset,&a,sizeof(a),0);
    EXIGE(rs>=0 && !g_regla(rs,PROPIA,G_LEER) && !g_regla(rs,MODELOS,G_LEER) && !g_regla(rs,SISTEMA,G_LEER),31);
    g_regla(rs,"/etc/ld.so.cache",LANDLOCK_ACCESS_FS_READ_FILE); /* Solo el índice de bibliotecas. Puede faltar. */
    if(menor) EXIGE(!g_regla(rs,"/dev/dri",LANDLOCK_ACCESS_FS_READ_DIR) && !g_regla(rs,nodo,G_NODO) && !g_regla(rs,dir,G_LEER),32);
    EXIGE(!syscall(SYS_landlock_restrict_self,rs,0) && !close(rs),33);
    EXIGE(!clearenv(),33);
    EXIGE(!g_arranque(controlador),34);

    /* En espera, sin haber abierto la tarjeta, hasta que el análisis la pida. */
    Cab c;
    if(recibe(&c,sizeof(c))) _exit(0);
    EXIGE(c.clave==CLAVE && !c.serie && c.a<2 && c.b<4,35);
    F=FORMAS+c.a;
    alarm(PLAZO_INICIO);
    exacto=!(c.b&2);
    setenv("VK_DRIVER_FILES",icd,1); setenv("VK_LOADER_LAYERS_DISABLE","~all~",1);
    setenv("MESA_SHADER_CACHE_DISABLE","true",1); setenv("HOME","/inexistente",1);
    setenv("GGML_NO_BACKTRACE","1",1);
    if(!(c.b&1)) { setenv("GGML_VK_DISABLE_COOPMAT","1",1); setenv("GGML_VK_DISABLE_COOPMAT2","1",1); }
#ifdef LABORATORIO
    if(sin_nodo) setenv("GGML_VK_VISIBLE_DEVICES","0",1); /* ggml descarta él solo los dispositivos por programa */
    for(char *k=ensayo?strtok(ensayo,","):NULL;k;k=strtok(NULL,",")) putenv(k);
#endif
    ggml_log_set(callado,NULL);
#ifdef LABORATORIO
    if(ensayo && getenv("PF_CPU")) EXIGE(ggml_backend_load(getenv("PF_CPU")),50); else
#endif
    EXIGE(ggml_backend_load(PROPIA "/libggml-vulkan.so"),50);
    ggml_backend_dev_t dev=ggml_backend_dev_count()==1?ggml_backend_dev_get(0):NULL;
    EXIGE(dev && (motor=ggml_backend_dev_init(dev,NULL)),51);
    struct ggml_init_params ip={ggml_tensor_overhead()*(MAX_PESOS+4),NULL,true};
    EXIGE((cw=ggml_init(ip)),52);
    size_t bytes; const uint8_t *d=abrir_modelo(&bytes);
    pesos(d,bytes); redactar();
    const int lote=F->lote,e=3*F->parche*F->parche;
    T entra[2]={ggml_new_tensor_3d(cw,GGML_TYPE_F32,e,NP,1),ggml_new_tensor_3d(cw,GGML_TYPE_F32,e,NP,lote)};
    ggml_backend_buffer_t bw=ggml_backend_alloc_ctx_tensors(cw,motor); EXIGE(bw,53);
    for(int i=0;i<ncarga;i++) { ggml_backend_tensor_set(carga[i].t,carga[i].d,0,ggml_nbytes(carga[i].t)); free(carga[i].d); }
    munmap((void*)(uintptr_t)d,bytes);
    /* Dos tamaños ya preparados, una imagen o un lote completo. */
    struct ggml_cgraph *g[2]; T sale[2]; uint64_t mem=ggml_backend_buffer_get_size(bw);
    for(int i=0;i<2;i++) {
        struct ggml_init_params gp={ggml_tensor_overhead()*4096+ggml_graph_overhead_custom(4096,false),NULL,true};
        struct ggml_context *cg=ggml_init(gp); EXIGE(cg,54);
        sale[i]=red(cg,entra[i],i?lote:1); g[i]=ggml_new_graph_custom(cg,4096,false); ggml_build_forward_expand(g[i],sale[i]);
        for(int k=0;k<ggml_graph_n_nodes(g[i]);k++) EXIGE(ggml_backend_supports_op(motor,ggml_graph_node(g[i],k)),55);
        ggml_gallocr_t al=ggml_gallocr_new(ggml_backend_get_default_buffer_type(motor));
        EXIGE(ggml_gallocr_alloc_graph(al,g[i]),56); mem+=ggml_gallocr_get_buffer_size(al,0);
        EXIGE(ggml_nelements(sale[i])==(int64_t)F->salida*(i?lote:1),56);
    }
    const size_t pix=(size_t)F->lado*(size_t)F->lado*3,nx=(size_t)e*(size_t)NP;
    uint8_t *u=malloc(pix*(size_t)lote); float *x=malloc(nx*4*(size_t)lote),*y=malloc((size_t)F->salida*4*(size_t)lote);
    EXIGE(u && x && y,54);
    /* Un dibujo fijo compila los programas y reserva la memoria antes de cerrar los archivos. */
    for(size_t i=0;i<nx*(size_t)lote;i++) x[i]=(float)((i*37+i/679)%256)/127.5f-1;
    double una=0;
    for(int k=0;k<4;k++) {
        double t0=ahora();
        ggml_backend_tensor_set(entra[k&1],x,0,ggml_nbytes(entra[k&1]));
        EXIGE(ggml_backend_graph_compute(motor,g[k&1])==GGML_STATUS_SUCCESS,57);
        ggml_backend_tensor_get(sale[k&1],y,0,ggml_nbytes(sale[k&1]));
        una=(ahora()-t0)/lote;
    }
    EXIGE(!g_servicio(controlador),58);
    alarm(0);
    Cab r={CLAVE,0,(uint32_t)lote,(uint32_t)F->salida}; Hola h={"",mem,una,controlador==AMDGPU || ggml_backend_dev_type(dev)==GGML_BACKEND_DEVICE_TYPE_GPU};
    snprintf(h.tarjeta,sizeof(h.tarjeta),"%s",ggml_backend_dev_description(dev));
    envia(&r,sizeof(r)); envia(&h,sizeof(h));
    for(uint32_t serie=1;;serie++) {
        if(recibe(&c,sizeof(c))) _exit(0);
        EXIGE(c.clave==CLAVE && c.serie==serie && c.a>=1 && c.a<=(uint32_t)lote && !c.b,61);
        alarm(PLAZO);
        EXIGE(!recibe(u,pix*c.a),62);
#ifdef LABORATORIO
        if(parar && ++turno>1) {
            if(parar==1) raise(SIGSEGV);
            if(parar==2) for(;;) nanosleep(&(struct timespec){1,0},NULL);
            if(parar==4 && (open("/etc/passwd",O_RDONLY)>=0 || errno!=EPERM)) _exit(99);
            if(parar==5) syscall(SYS_socket,1,1,0);
            if(parar==7) for(int i=1;i<1024;i++) {
                struct stat q; if(fstat(i,&q)) continue;
                if(S_ISDIR(q.st_mode) || S_ISSOCK(q.st_mode) || S_ISFIFO(q.st_mode) || (S_ISREG(q.st_mode) && q.st_nlink) ||
                   (S_ISCHR(q.st_mode) && q.st_rdev!=makedev(1,3) && !(menor && q.st_rdev==makedev(226,(unsigned)menor)))) _exit(98);
            }
        }
#endif
        const int i=c.a>1,n=i?lote:1,p=F->parche,l=F->lado;
        /* Filas de píxeles RGB a parches por canal. Cualquier byte es válido. */
        for(int b=0;b<n;b++) {
            const uint8_t *o=u+pix*((uint32_t)b<c.a?(size_t)b:0); float *q=x+nx*(size_t)b;
            for(int fy=0;fy+p<=l;fy+=p) for(int fx=0;fx+p<=l;fx+=p) for(int k=0;k<3;k++)
                for(int yy=0;yy<p;yy++) for(int xx=0;xx<p;xx++) *q++=(float)o[3*((fy+yy)*l+fx+xx)+k]/127.5f-1;
        }
        ggml_backend_tensor_set(entra[i],x,0,ggml_nbytes(entra[i]));
        EXIGE(ggml_backend_graph_compute(motor,g[i])==GGML_STATUS_SUCCESS,57);
        ggml_backend_tensor_get(sale[i],y,0,ggml_nbytes(sale[i]));
#ifdef LABORATORIO
        if(parar==3 && turno>1) { float s=y[0]; memmove(y,y+1,(size_t)F->salida*4*c.a-4); y[0]=s; }
#endif
        Cab z={CLAVE,serie,c.a,0};
        envia(&z,sizeof(z)); envia(y,(size_t)F->salida*4*c.a);
        /* No conservar nada de una imagen en la memoria del proceso. */
        explicit_bzero(u,pix*(size_t)lote); explicit_bzero(x,nx*4*(size_t)lote); explicit_bzero(y,(size_t)F->salida*4*(size_t)lote);
        alarm(0);
    }
}
