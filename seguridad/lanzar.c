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

int main(void) {
    if(inicial() || getuid()==0 || getuid()!=geteuid() || getgid()!=getegid()) return 100;
    umask(0077);
    if(close_range(3,~0U,0)) return 101;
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
    setenv("OMP_THREAD_LIMIT","1",1); setenv("OMP_NUM_THREADS","1",1);
    setenv("OPENBLAS_NUM_THREADS","1",1); setenv("OMP_DYNAMIC","FALSE",1);
    setenv("MESA_SHADER_CACHE_DISABLE","true",1);
    setenv("PFSORTER_BASE",path,1);
    char *args[]={"nucleo/bin/pfsorter-core",NULL};
    execv(args[0],args);
    return 106;
}
