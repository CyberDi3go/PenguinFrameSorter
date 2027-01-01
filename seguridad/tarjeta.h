/* SPDX-License-Identifier: GPL-3.0-or-later
 * ES · Lo común a los dos motores de la tarjeta gráfica: el canal, la elección
 * de la tarjeta y el encierro. Ninguno abre la tarjeta antes de encerrarse.
 * EN · What both graphics engines share: the stream, the choice of the card
 * and the confinement. Neither opens the card before it is confined.
 */
#pragma once
#include "grafica.h"
#include <ggml.h>
#include <ggml-backend.h>
#include <limits.h>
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
#define VULKAN PROPIA "/libggml-vulkan.so"
#define CLAVE 0x50464732u
/* Al fallar solo cuenta un número fijo. Nunca texto, rutas ni datos. */
#define EXIGE(x,c) do { if(!(x)) fin(c); } while(0)

typedef struct { uint32_t clave,serie,a,b; } Cab;
static int canal;
__attribute__((noreturn)) static void fin(int c) {
    Cab z={CLAVE,~0u,(uint32_t)c,0};
    if(canal) (void)!write(0,&z,sizeof(z));
    _exit(c);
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

/* Datos que solo usa el laboratorio. En la entrega no se leen. */
struct ensayo { char *ordenes; int parar,sin_nodo,menor; };

/* Elige la tarjeta y se encierra. Devuelve su controlador y deja en icd el de Mesa.
 * Extra es otra carpeta del programa que necesita leer, o nada. */
static int encerrar(int argc,uint64_t gb,const char *extra,char icd[PATH_MAX],struct ensayo *q) {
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
    struct stat t;
    EXIGE(!fstat(0,&t) && S_ISSOCK(t.st_mode),22);
    canal=1;
    char dir[PATH_MAX]="",nodo[64]="";
    int controlador=AMDGPU,menor=elegir(dir,sizeof(dir),&controlador);
    snprintf(icd,PATH_MAX,ICD,CONTROLADOR[controlador].mesa);
#ifdef LABORATORIO
    q->sin_nodo=getenv("PF_ICD")!=NULL;
    if(q->sin_nodo) snprintf(icd,PATH_MAX,"%s",getenv("PF_ICD"));
    for(int i=0;getenv("PF_CONTROLADOR") && i<=NOUVEAU;i++) if(!strcmp(getenv("PF_CONTROLADOR"),CONTROLADOR[i].nucleo)) controlador=i;
    q->ordenes=getenv("PF_ENSAYO")?strdup(getenv("PF_ENSAYO")):NULL;
    q->parar=getenv("PF_FALLO")?atoi(getenv("PF_FALLO")):0;
    EXIGE(menor || q->sin_nodo,26);
#else
    EXIGE(menor,26);
#endif
    q->menor=menor;
    if(menor) snprintf(nodo,sizeof(nodo),"/dev/dri/renderD%d",menor);

    /* Límites. Desde aquí solo ve su programa, el sistema, los modelos públicos y esa tarjeta. */
    long v=syscall(SYS_landlock_create_ruleset,NULL,0,LANDLOCK_CREATE_RULESET_VERSION);
    EXIGE(v>=5,30);
    struct rlimit ficheros={256,256},memoria={gb<<30,gb<<30};
    EXIGE(!setrlimit(RLIMIT_NOFILE,&ficheros) && !setrlimit(RLIMIT_AS,&memoria),30);
    struct landlock_ruleset_attr a={.handled_access_fs=G_TODOS,
        .handled_access_net=LANDLOCK_ACCESS_NET_BIND_TCP|LANDLOCK_ACCESS_NET_CONNECT_TCP,
        .scoped=v>=6?LANDLOCK_SCOPE_ABSTRACT_UNIX_SOCKET|LANDLOCK_SCOPE_SIGNAL:0};
    int rs=(int)syscall(SYS_landlock_create_ruleset,&a,sizeof(a),0);
    EXIGE(rs>=0 && !g_regla(rs,PROPIA,G_LEER) && !g_regla(rs,MODELOS,G_LEER) && !g_regla(rs,SISTEMA,G_LEER),31);
    if(extra) EXIGE(!g_regla(rs,extra,G_LEER),31);
    g_regla(rs,"/etc/ld.so.cache",LANDLOCK_ACCESS_FS_READ_FILE); /* Solo el índice de bibliotecas. Puede faltar. */
    if(menor) EXIGE(!g_regla(rs,"/dev/dri",LANDLOCK_ACCESS_FS_READ_DIR) && !g_regla(rs,nodo,G_NODO) && !g_regla(rs,dir,G_LEER),32);
    EXIGE(!syscall(SYS_landlock_restrict_self,rs,0) && !close(rs),33);
    EXIGE(!clearenv(),33);
    EXIGE(!g_arranque(controlador),34);
    return controlador;
}

/* Variables de la biblioteca y del controlador. Ninguna viene de fuera. */
static void ambiente(const char *icd,int matrices,struct ensayo *q) {
    (void)q;
    setenv("VK_DRIVER_FILES",icd,1); setenv("VK_LOADER_LAYERS_DISABLE","~all~",1);
    setenv("MESA_SHADER_CACHE_DISABLE","true",1); setenv("HOME","/inexistente",1);
    setenv("GGML_NO_BACKTRACE","1",1);
    if(!matrices) { setenv("GGML_VK_DISABLE_COOPMAT","1",1); setenv("GGML_VK_DISABLE_COOPMAT2","1",1); }
#ifdef LABORATORIO
    if(q->sin_nodo) setenv("GGML_VK_VISIBLE_DEVICES","0",1); /* ggml descarta él solo los dispositivos por programa */
    for(char *k=q->ordenes?strtok(q->ordenes,","):NULL;k;k=strtok(NULL,",")) putenv(k);
#endif
    ggml_log_set(callado,NULL);
}

static void exige_suma(const void *d,size_t n,const char *suma) {
    unsigned char s[32]; char h[65];
    SHA256_CTX q;
    EXIGE(SHA256_Init(&q) && SHA256_Update(&q,d,n) && SHA256_Final(s,&q),73);
    for(int i=0;i<32;i++) snprintf(h+2*i,3,"%02x",s[i]);
    EXIGE(!memcmp(h,suma,64),73);
}

#ifdef LABORATORIO
/* Fallos provocados. Comprueban desde dentro que el encierro aguanta. */
static void provocar(const struct ensayo *q) {
    if(q->parar==1) raise(SIGSEGV);
    if(q->parar==2) for(;;) nanosleep(&(struct timespec){1,0},NULL);
    if(q->parar==4 && (open("/etc/passwd",O_RDONLY)>=0 || errno!=EPERM)) _exit(99);
    if(q->parar==5) syscall(SYS_socket,1,1,0);
    if(q->parar==7) for(int i=1;i<1024;i++) {
        struct stat t; if(fstat(i,&t)) continue;
        if(S_ISDIR(t.st_mode) || S_ISSOCK(t.st_mode) || S_ISFIFO(t.st_mode) || (S_ISREG(t.st_mode) && t.st_nlink) ||
           (S_ISCHR(t.st_mode) && t.st_rdev!=makedev(1,3) && !(q->menor && t.st_rdev==makedev(226,(unsigned)q->menor)))) _exit(98);
    }
}
#endif
