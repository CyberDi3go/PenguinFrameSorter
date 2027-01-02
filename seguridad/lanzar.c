/* SPDX-License-Identifier: GPL-3.0-or-later
 * Arranque estático. Ninguna biblioteca del paquete se carga antes del cotejo.
 */
#include "filtro.h"
#include <dirent.h>
#include <limits.h>
#include <sys/stat.h>
#include <sys/statfs.h>
#include <sys/types.h>
#include <sys/sysmacros.h>
#include <linux/magic.h>
#include <linux/openat2.h>
#include <string.h>
#include <stdlib.h>
#include <openssl/sha.h>
#include <ctype.h>
#ifdef DISTRIBUCION_FLATPAK
#include <sys/statvfs.h>
#include <signal.h>
#endif
#ifndef FIRMA
#error El empaquetador debe fijar el resumen del inventario
#endif

static int abrir(int raiz, const char *path, int flags) {
    struct open_how h = {.flags=flags|O_CLOEXEC|O_NOFOLLOW|((flags&O_PATH)?0:O_NONBLOCK),
        .resolve=RESOLVE_BENEATH|RESOLVE_NO_XDEV|RESOLVE_NO_SYMLINKS|RESOLVE_NO_MAGICLINKS};
    return syscall(SYS_openat2,raiz,path,&h,sizeof(h));
}

static int confiable(const struct stat *a) {
    return (a->st_uid==getuid() || a->st_uid==0) && !(a->st_mode&0022);
}

/* El contenido se abre solo tras comprobar el tipo con O_PATH. No atravesar
 * un submontaje ni para consultar los atributos de una entrada inesperada. */
static int enlaces_validos(const struct stat *a) {
#ifdef DISTRIBUCION_FLATPAK
    /* OSTree shares content through hardlinks in its immutable deployment.
       This binary also requires the read-only /app/bin path at launch. */
    return a->st_nlink>=1;
#else
    return a->st_nlink==1;
#endif
}

static int regular(int base, const char *path) {
    struct stat a,b;
    int ficha=abrir(base,path,O_PATH);
    if(ficha<0) return -1;
    if(fstat(ficha,&a) || !S_ISREG(a.st_mode) || !confiable(&a) || !enlaces_validos(&a)) {
        close(ficha);
        return -1;
    }
    int f=abrir(base,path,O_RDONLY|O_NOCTTY);
    close(ficha);
    if(f<0) return -1;
    if(fstat(f,&b) || !S_ISREG(b.st_mode) || a.st_dev!=b.st_dev || a.st_ino!=b.st_ino) {
        close(f);
        return -1;
    }
    return f;
}

static int sumar(int fd, const char *esperado) {
    SHA256_CTX ctx;
    unsigned char buf[65536],digest[32];
    char s[65];
    struct stat a,b;
    ssize_t n;
    if(fd<0 || fstat(fd,&a) || !S_ISREG(a.st_mode) || !confiable(&a) ||
       !enlaces_validos(&a) || !SHA256_Init(&ctx)) return 0;
    while((n=read(fd,buf,sizeof(buf)))>0)
        if(!SHA256_Update(&ctx,buf,(size_t)n)) return 0;
    if(n || !SHA256_Final(digest,&ctx) || fstat(fd,&b) ||
       a.st_size!=b.st_size || a.st_ctim.tv_sec!=b.st_ctim.tv_sec ||
       a.st_ctim.tv_nsec!=b.st_ctim.tv_nsec) return 0;
    for(int i=0;i<32;++i) snprintf(s+2*i,3,"%02x",(unsigned)digest[i]);
    return memcmp(s,esperado,64)==0;
}

static int contar(int fd,int nivel) {
    int n=0;
    struct stat d;
    DIR *dir=fdopendir(fd);
    if(!dir || nivel>32 || fstat(fd,&d) || !confiable(&d)) return -1;
    struct dirent *e;
    errno=0;
    while((e=readdir(dir))) {
        if(!strcmp(e->d_name,".") || !strcmp(e->d_name,"..")) continue;
        int ficha=abrir(fd,e->d_name,O_PATH);
        if(ficha<0) return -1;
        int estado=fstat(ficha,&d);
        close(ficha);
        if(estado) return -1;
        if(S_ISDIR(d.st_mode)) {
            int m=contar(abrir(fd,e->d_name,O_RDONLY|O_DIRECTORY),nivel+1);
            if(m<0 || m>50000) return -1;
            n+=m;
        } else if(S_ISREG(d.st_mode)) n++;
        else return -1;
        if(n>50000) return -1;
        errno=0;
    }
    int err=errno;
    closedir(dir);
    return err ? -1:n;
}

static int comprobar(void) {
    int padre=open(".",O_RDONLY|O_DIRECTORY|O_CLOEXEC);
    int fd=regular(padre,"componentes.sha256");
    if(!sumar(fd,FIRMA) || lseek(fd,0,SEEK_SET)!=0) return 0;
    int base=abrir(padre,"nucleo",O_DIRECTORY|O_RDONLY);
    if(base<0) return 0;
    char linea[PATH_MAX+80];
    FILE *f=fdopen(fd,"r");
    int n=0;
    if(!f) return 0;
    while(fgets(linea,sizeof(linea),f)) {
        size_t len=strlen(linea);
        if(len<=67 || linea[64]!=' ' || linea[65]!=' ' || linea[len-1]!='\n') return 0;
        linea[len-1]=0;
        int a=regular(base,linea+66);
        if(!sumar(a,linea)) return 0;
        close(a);
        n++;
    }
    if(ferror(f)) return 0;
    fclose(f);
    close(padre);
    return n>30 && n==contar(base,0);
}

static char *entorno(const char *k) {
    const char *p=getenv(k);
    if(!p || strlen(p)>PATH_MAX-2 || strchr(p,'\n')) return strdup("");
    return strdup(p);
}

#ifdef DISTRIBUCION_FLATPAK
/* Motores de la tarjeta gráfica. Solo si la persona ha dado ese permiso a la
 * aplicación. Nacen aquí porque todos los demás procesos pierden enseguida, y
 * para siempre, las órdenes de dispositivo. No hacen nada hasta que el paquete
 * entero coincide con su inventario. Sin permiso no se crea ninguno. */
/* Cuatro para clasificar y doce para la segunda IA. Cada uno sirve una vez y,
 * mientras espera, no hace nada. control.py usa los mismos números. */
#define MOTORES 16
#define CLASIFICAN 4
#define PRIMERO 200
static int permiso_grafica(void) {
    char b[65536];
    size_t n=0;
    ssize_t k;
    int fd=open("/.flatpak-info",O_RDONLY|O_CLOEXEC|O_NOFOLLOW);
    if(fd<0) return 0;
    while(n<sizeof(b)-1 && (k=read(fd,b+n,sizeof(b)-1-n))>0) n+=(size_t)k;
    close(fd);
    b[n]=0;
    /* recinto.py vuelve a leer este archivo y rechaza cualquier otro valor. */
    char *c=strstr(b,"\n[Context]\n"),*d=c?strstr(c,"\ndevices=dri;\n"):NULL,*otra=c?strstr(c+1,"\n["):NULL;
    return d && (!otra || d<otra);
}
/* Deja en canal los descriptores que heredará la aplicación, uno por motor. */
static int motores(int *aviso,int canal[MOTORES]) {
    int puerta[2],n=0;
    const pid_t yo=getpid();
    for(int i=0;i<3;i++) if(fcntl(i,F_GETFD)<0) return 0;
    if(!permiso_grafica() || pipe2(puerta,O_CLOEXEC)) return 0;
    for(;n<MOTORES;n++) {
        int s[2];
        if(socketpair(AF_UNIX,SOCK_STREAM|SOCK_CLOEXEC,0,s)) break;
        pid_t p=fork();
        if(!p) {
            char c=0;
            close(puerta[1]);
            if(prctl(PR_SET_PDEATHSIG,SIGKILL,0,0,0) || getppid()!=yo || prctl(PR_SET_NO_NEW_PRIVS,1,0,0,0) ||
               sin_volcados() || read(puerta[0],&c,1)!=1 || c!=1 || dup2(s[1],0)) _exit(1);
            close_range(1,~0U,0);
            char *args[]={"grafica",NULL},*vacio[]={NULL};
            execve(n<CLASIFICAN?"/app/bin/nucleo/grafica/motor":"/app/bin/nucleo/grafica/repaso",args,vacio);
            _exit(1);
        }
        close(s[1]);
        canal[n]=p<0?-1:dup3(s[0],PRIMERO+n,O_CLOEXEC);
        if(canal[n]<0) { close(s[0]); break; }
        close(s[0]);
    }
    close(puerta[0]);
    *aviso=puerta[1];
    return n;
}
#endif

int main(void) {
    if(getuid()==0 || getuid()!=geteuid() || getgid()!=getegid() || close_range(3,~0U,0)) return 100;
#ifdef DISTRIBUCION_FLATPAK
    int aviso=-1,canal[MOTORES];
    const int graficos=motores(&aviso,canal);
#endif
    if(inicial()) return 100;
    umask(0077);
#ifdef LABORATORIO
    if(dup2(2,3)!=3) return 101;
#endif
    /* Incluso el diagnóstico de arranque es un código fijo. */
    int dev=open("/dev/null",O_RDWR|O_NOFOLLOW|O_CLOEXEC|O_NOCTTY);
    struct stat dt;
    if(dev<0 || fstat(dev,&dt) || !S_ISCHR(dt.st_mode) ||
         major(dt.st_rdev)!=1 || minor(dt.st_rdev)!=3) return 101;
    for(int i=0;i<3;i++)
        if(dup2(dev,i)<0 || fcntl(i,F_SETFD,0)) return 101;
    if(dev>2) close(dev);
    char path[PATH_MAX+1],lib[PATH_MAX+64],fonts[PATH_MAX+64];
    ssize_t n=readlink("/proc/self/exe",path,PATH_MAX);
    if(n<2 || n>=PATH_MAX || path[0]!='/') return 102;
    path[n]=0;
    char *slash=strrchr(path,'/');
    if(!slash || slash==path) return 102;
    *slash=0;
    if(strpbrk(path,":;\n\r$") || chdir(path)!=0) return 102;
#ifdef DISTRIBUCION_FLATPAK
    struct statvfs vista;
    if(strcmp(path,"/app/bin") || statvfs(".",&vista) || !(vista.f_flag&ST_RDONLY) ||
       access("/.flatpak-info",R_OK)) return 102;
#endif
    struct stat raiz,ejec;
    if(stat(".",&raiz) || !confiable(&raiz) || stat("/proc/self/exe",&ejec) ||
       !confiable(&ejec) || !S_ISREG(ejec.st_mode) || !enlaces_validos(&ejec)) return 102;
    struct statfs fs;
    if(statfs(".",&fs)) return 102;
    switch((unsigned long)fs.f_type) {
    case EXT4_SUPER_MAGIC: case XFS_SUPER_MAGIC: case BTRFS_SUPER_MAGIC:
    case F2FS_SUPER_MAGIC: case TMPFS_MAGIC:
#ifdef LABORATORIO
    case OVERLAYFS_SUPER_MAGIC: /* Raíz desechable del constructor, jamás en la entrega. */
#endif
        break;
    default: return 103;
    }
    char *display=entorno("DISPLAY"),*auth=entorno("XAUTHORITY"),*home=entorno("HOME");
#ifdef LABORATORIO
    char *qa=entorno("PFSORTER_QA");
#endif
    if(clearenv()) return 104;
    if(!comprobar()) return 105;
    if(display[0]==':' && isdigit((unsigned char)display[1]) &&
        strspn(display+1,"0123456789.")==strlen(display+1) && strlen(display)<14)
        setenv("DISPLAY",display,1);
    if(auth[0]=='/') setenv("XAUTHORITY",auth,1);
    if(home[0]=='/') setenv("PFSORTER_USUARIO",home,1);
#ifdef LABORATORIO
    setenv("PFSORTER_QA",qa,1);
#endif
    snprintf(lib,sizeof(lib),"%s/nucleo/lib:/lib",path);
    snprintf(fonts,sizeof(fonts),"%s/nucleo/etc/fonts/fonts.conf",path);
    setenv("LD_LIBRARY_PATH",lib,1);
    setenv("LD_BIND_NOW","1",1);
    setenv("FONTCONFIG_FILE",fonts,1);
    setenv("LANG","C.UTF-8",1); setenv("TZ","UTC",1);
    setenv("HOME","/inexistente",1); setenv("TMPDIR","/inexistente",1);
    setenv("XDG_CONFIG_HOME","/inexistente",1); setenv("XDG_CACHE_HOME","/inexistente",1);
    setenv("XDG_DATA_HOME","/inexistente",1); setenv("XDG_DATA_DIRS","/inexistente",1);
    setenv("XDG_RUNTIME_DIR","/inexistente",1);
    setenv("DBUS_SESSION_BUS_ADDRESS","disabled:",1); setenv("DBUS_SYSTEM_BUS_ADDRESS","disabled:",1);
    setenv("QT_ACCESSIBILITY","0",1); setenv("QT_IM_MODULE","compose",1);
    setenv("QT_XCB_NO_MITSHM","1",1); setenv("QT_XCB_GL_INTEGRATION","none",1);
    setenv("QT_NO_GLIB","1",1); setenv("QT_STYLE_OVERRIDE","Fusion",1);
    setenv("QT_LOGGING_RULES","*.debug=false;*.info=false;*.warning=false",1);
    /* Un hilo por defecto. Solo el asistente pide más, hasta los 16 de conversar.py. */
    setenv("OMP_THREAD_LIMIT","16",1); setenv("OMP_NUM_THREADS","1",1);
    setenv("OPENBLAS_NUM_THREADS","1",1); setenv("OMP_DYNAMIC","FALSE",1);
    setenv("MESA_SHADER_CACHE_DISABLE","true",1);
    setenv("PFSORTER_BASE",path,1);
#ifdef DISTRIBUCION_FLATPAK
    if(graficos>0) {
        /* El paquete ya está comprobado. Cada motor se encierra por su cuenta. */
        char ya[MOTORES];
        char cifra[12];
        memset(ya,1,sizeof(ya));
        snprintf(cifra,sizeof(cifra),"%d",graficos);
        if(write(aviso,ya,(size_t)graficos)!=graficos) return 106;
        for(int i=0;i<graficos;i++) if(fcntl(PRIMERO+i,F_SETFD,0)) return 106;
        setenv("PFSORTER_GRAFICA",cifra,1);
    }
    if(aviso>=0) close(aviso);
#endif
    char *args[]={"nucleo/bin/pfsorter-core",NULL};
    execv(args[0],args);
    return 106;
}
