/* SPDX-License-Identifier: GPL-3.0-or-later */
#include "filtro.h"
#include <linux/capability.h>
#include <linux/securebits.h>
#include <linux/openat2.h>
#include <sys/stat.h>
#include <sys/statvfs.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <signal.h>
#include <sys/sysmacros.h>
#include <nss.h>

/* libc can try the nscd UNIX socket even without nsswitch.conf. Restrict
 * lookups before Qt and even before a possible namespace failure. These
 * settings affect this process and its descendants only. Inside the GUI
 * root there are no account databases, DNS configuration or nscd socket. */
int solo_ficheros_nss(void) {
    const char *const tablas[]={"passwd","group","hosts","services","netgroup"};
    for(size_t i=0;i<sizeof(tablas)/sizeof(tablas[0]);i++)
        if(__nss_configure_lookup(tablas[i],"files")!=0) return 1;
    return 0;
}

static int escribir(const char *nombre, const char *cadena) {
    int fd = open(nombre,O_WRONLY|O_CLOEXEC);
    if(fd<0) return -1;
    ssize_t n=write(fd,cadena,strlen(cadena));
    int c=close(fd);
    return (n != (ssize_t)strlen(cadena) || c) ? -1 : 0;
}

int espacio(void) {
    char u[96],g[96];
    uid_t uid=getuid();
    gid_t gid=getgid();
    if(uid==0 || uid!=geteuid() || gid!=getegid()) return 1;
    if(inicial()) return 2;
    snprintf(u,sizeof(u),"%u %u 1\n",uid,uid);
    snprintf(g,sizeof(g),"%u %u 1\n",gid,gid);
    /* Antes de recibir cualquier ruta. El núcleo exige ser dueño de los tres
       mapas de /proc. CORE queda a cero. Sellar otra vez incluso en error. */
    if(prctl(PR_SET_DUMPABLE,1,0,0,0)) return 3;
    if(unshare(CLONE_NEWUSER|CLONE_NEWNS|CLONE_NEWNET|CLONE_NEWIPC)) {
        sin_volcados(); return 3;
    }
    if(escribir("/proc/self/setgroups","deny\n") ||
       escribir("/proc/self/uid_map",u) || escribir("/proc/self/gid_map",g)) { sin_volcados(); return 4; }
    if(sin_volcados()) return 6;
    if(getuid()!=uid || getgid()!=gid || mount(NULL,"/",NULL,MS_REC|MS_PRIVATE,NULL)) return 5;
    return sin_volcados()?6:0;
}

int vigilar(int padre) {
    return prctl(PR_SET_PDEATHSIG,SIGKILL,0,0,0) || getppid()!=padre || sin_volcados();
}

/* La carpeta incluida debe ser un directorio real en el mismo montaje que
   el núcleo cotejado. Ni siquiera se cruza un submontaje para comprobarla. */
int modelos_incluidos(void) {
    struct open_how h = {.flags=O_PATH|O_CLOEXEC|O_DIRECTORY|O_NOFOLLOW,
      .resolve=RESOLVE_BENEATH|RESOLVE_NO_XDEV|RESOLVE_NO_SYMLINKS|RESOLVE_NO_MAGICLINKS};
    return syscall(SYS_openat2,AT_FDCWD,"modelos",&h,sizeof(h));
}

/* El montaje no es recursivo. No importa submontajes del árbol original. */
int enlazar_ro(int fd, const char *p, int especial) {
    char src[80];
    struct stat a,b;
    struct statvfs v;
    if(fstat(fd,&a)) return 1;
    snprintf(src,sizeof(src),"/proc/self/fd/%d",fd);
    if(mount(src,p,NULL,MS_BIND,NULL)) return 2;
    if(statvfs(p,&v)) return 3;
    unsigned long flags = MS_REMOUNT|MS_BIND|MS_RDONLY|MS_NOSUID;
    if(especial!=2) flags|=MS_NOEXEC;
    if(especial!=1) flags|=MS_NODEV;
    flags |= (v.f_flag & (MS_NOATIME|MS_RELATIME|MS_NODIRATIME|MS_NOSUID|MS_NODEV|MS_NOEXEC));
    if(mount(NULL,p,NULL,flags,NULL)) return 4;
    if(statvfs(p,&v) || !(v.f_flag&ST_RDONLY) || stat(p,&b) ||
       a.st_dev!=b.st_dev || a.st_ino!=b.st_ino) return 5;
    return 0;
}

int solo_lectura(void) {
#define RIESGO (O_WRONLY|O_RDWR|O_CREAT|O_TRUNC|O_APPEND|(__O_TMPFILE & ~O_DIRECTORY))
#define APERTURA(n,i) SI(__NR_##n,0,3), CARGA(ARG(i)), \
    BPF_JUMP(BPF_JMP|BPF_JSET|BPF_K,RIESGO,0,1), FALLO, SYS
    struct sock_filter ro[] = {
        BASE, APERTURA(open,1), APERTURA(openat,2), BLOQUEA(openat2), BLOQUEA(creat),
        BLOQUEA(unlink), BLOQUEA(unlinkat), BLOQUEA(rmdir), BLOQUEA(mkdir), BLOQUEA(mkdirat),
        BLOQUEA(truncate), BLOQUEA(ftruncate), BLOQUEA(fallocate),
        BLOQUEA(rename), BLOQUEA(renameat), BLOQUEA(renameat2), BLOQUEA(link),
        BLOQUEA(linkat), BLOQUEA(symlink), BLOQUEA(symlinkat),
        BLOQUEA(chmod), BLOQUEA(fchmod), BLOQUEA(fchmodat), BLOQUEA(fchmodat2),
        BLOQUEA(chown), BLOQUEA(fchown), BLOQUEA(lchown), BLOQUEA(fchownat),
        BLOQUEA(utime), BLOQUEA(utimensat), BLOQUEA(utimes), BLOQUEA(futimesat),
        BLOQUEA(setxattr), BLOQUEA(lsetxattr), BLOQUEA(fsetxattr),
        BLOQUEA(removexattr), BLOQUEA(lremovexattr), BLOQUEA(fremovexattr),
#ifdef __NR_setxattrat
        BLOQUEA(setxattrat), BLOQUEA(removexattrat),
#endif
        BLOQUEA(mknod), BLOQUEA(mknodat), BLOQUEA(acct), BLOQUEA(quotactl),
        RET(SECCOMP_RET_ALLOW)
    };
    return ACTIVAR(ro);
}

/* Los canales internos se construyen antes de sellar o con socketpair anónimo.
 * Nunca se abre una dirección con nombre después de iniciar el X11 local. */
int sin_conexiones(void) {
    struct sock_filter s[] = {
        BASE,BLOQUEA(socket),BLOQUEA(connect),BLOQUEA(bind),BLOQUEA(listen),
        BLOQUEA(accept),BLOQUEA(accept4), BLOQUEA(execve),BLOQUEA(execveat),
        BLOQUEA(inotify_init),BLOQUEA(inotify_init1),BLOQUEA(inotify_add_watch),
        BLOQUEA(kcmp),BLOQUEA(process_madvise),BLOQUEA(pidfd_send_signal),
        BLOQUEA(kill),BLOQUEA(tkill),BLOQUEA(rt_sigqueueinfo),
        BLOQUEA(fsopen),BLOQUEA(fsconfig),BLOQUEA(fsmount),BLOQUEA(open_tree),
        BLOQUEA(move_mount),BLOQUEA(mount_setattr),BLOQUEA(umount2),BLOQUEA(pivot_root),
        BLOQUEA(mknod),BLOQUEA(mknodat),BLOQUEA(symlink),BLOQUEA(symlinkat),
        /* Prohibir nuevos espacios de nombres en clone, incluida la vía clone3. */
        SI(__NR_clone3,0,1),RET(SECCOMP_RET_ERRNO|ENOSYS),
        SI(__NR_clone,0,3),CARGA(ARG(0)),
        BPF_JUMP(BPF_JMP|BPF_JSET|BPF_K,
          CLONE_NEWUSER|CLONE_NEWNET|CLONE_NEWIPC|CLONE_NEWNS|CLONE_NEWCGROUP|
          CLONE_NEWPID|CLONE_NEWUTS|CLONE_PTRACE,0,1),FALLO,SYS,
        RET(SECCOMP_RET_ALLOW)
    };
    return ACTIVAR(s);
}

int cerrar_privilegios(void) {
    struct __user_cap_header_struct h = { _LINUX_CAPABILITY_VERSION_3, 0 };
    struct __user_cap_data_struct d[2] = {{0}};
    if(syscall(SYS_capset,&h,d) || syscall(SYS_capget,&h,d)) return 1;
    if(d[0].effective || d[1].effective || d[0].permitted || d[1].permitted) return 2;
    struct sock_filter s[] = {
        BASE, BLOQUEA(chroot), BLOQUEA(mount), BLOQUEA(unshare), BLOQUEA(capset),
        BLOQUEA(setuid),BLOQUEA(setgid),BLOQUEA(setresuid),BLOQUEA(setresgid),
        BLOQUEA(setgroups),BLOQUEA(setreuid),BLOQUEA(setregid),
        SI(__NR_prctl,0,3),CARGA(ARG(0)),SI(PR_SET_DUMPABLE,0,1),FALLO,SYS,
        RET(SECCOMP_RET_ALLOW)
    };
    if(sin_volcados() || ACTIVAR(s)) return 3;
    return 0;
}

/* Para los procesos que escriben su propia salida y también reciben originales
 * abiertos en lectura. Ni un descriptor de lectura permite entonces cambiar
 * permisos, dueño, fechas o atributos, aunque el volumen admita escritura. */
int sin_atributos(void) {
    struct sock_filter s[] = {
        BASE,BLOQUEA(chmod),BLOQUEA(fchmod),BLOQUEA(fchmodat),BLOQUEA(fchmodat2),
        BLOQUEA(chown),BLOQUEA(fchown),BLOQUEA(lchown),BLOQUEA(fchownat),
        BLOQUEA(utime),BLOQUEA(utimensat),BLOQUEA(utimes),BLOQUEA(futimesat),
        BLOQUEA(setxattr),BLOQUEA(lsetxattr),BLOQUEA(fsetxattr),
        BLOQUEA(removexattr),BLOQUEA(lremovexattr),BLOQUEA(fremovexattr),
#ifdef __NR_setxattrat
        BLOQUEA(setxattrat),BLOQUEA(removexattrat),
#endif
        RET(SECCOMP_RET_ALLOW)
    };
    return ACTIVAR(s);
}

int sellado(void) {
    struct rlimit v;
    return prctl(PR_GET_NO_NEW_PRIVS,0,0,0,0)==1 && prctl(PR_GET_SECCOMP,0,0,0,0)==2 &&
           prctl(PR_GET_DUMPABLE,0,0,0,0)==0 && !getrlimit(RLIMIT_CORE,&v) && !v.rlim_max;
}

int64_t montaje(int fd) {
    struct statx s;
    if(statx(fd,"",AT_EMPTY_PATH|AT_NO_AUTOMOUNT,STATX_MNT_ID,&s) ||
       !(s.stx_mask & STATX_MNT_ID)) return -1;
    return (int64_t)s.stx_mnt_id;
}

int64_t nacimiento(int fd) {
    struct statx s;
    if(statx(fd,"",AT_EMPTY_PATH|AT_NO_AUTOMOUNT,STATX_BTIME,&s) ||
       !(s.stx_mask & STATX_BTIME)) return -1;
    if(s.stx_btime.tv_sec<0 || s.stx_btime.tv_sec>9223372035L) return -1;
    return (int64_t)s.stx_btime.tv_sec*1000000000LL+s.stx_btime.tv_nsec;
}

int no_reemplazar(int dir, const char *antes, const char *despues) {
    return syscall(SYS_renameat2, dir,antes,dir,despues,RENAME_NOREPLACE);
}

int mover_sin_reemplazar(int de, const char *antes, int a, const char *despues) {
    return syscall(SYS_renameat2, de,antes,a,despues,RENAME_NOREPLACE);
}

/* El proceso que ordena la carpeta elegida solo crea carpetas y cambia de
 * sitio un nombre. No puede borrar, escribir, recortar ni sustituir nada. */
int solo_mover(void) {
    struct sock_filter s[] = {
        BASE, APERTURA(open,1), APERTURA(openat,2), BLOQUEA(openat2), BLOQUEA(creat),
        BLOQUEA(unlink), BLOQUEA(unlinkat), BLOQUEA(rmdir), BLOQUEA(mkdir),
        BLOQUEA(truncate), BLOQUEA(ftruncate), BLOQUEA(fallocate),
        BLOQUEA(rename), BLOQUEA(renameat), BLOQUEA(link), BLOQUEA(linkat),
        SI(__NR_renameat2,0,3),CARGA(ARG(4)),SI(RENAME_NOREPLACE,1,0),FALLO,SYS,
        RET(SECCOMP_RET_ALLOW)
    };
    return ACTIVAR(s) || sin_atributos();
}

/* Un exportador solo puede abrir para escribir si crea con exclusión.
   No tiene syscalls para eliminar ni para sustituir un nombre existente. */
int crear_exclusivo(void) {
#define NUEVO(n,i) SI(__NR_##n,0,6),CARGA(ARG(i)), \
    BPF_JUMP(BPF_JMP|BPF_JSET|BPF_K,O_TRUNC,3,0), \
    BPF_JUMP(BPF_JMP|BPF_JSET|BPF_K,O_WRONLY|O_RDWR|O_CREAT,0,3), \
    BPF_STMT(BPF_ALU|BPF_AND|BPF_K,O_CREAT|O_EXCL), SI(O_CREAT|O_EXCL,1,0), FALLO, SYS
    struct sock_filter s[] = {
        BASE,NUEVO(open,1),NUEVO(openat,2),BLOQUEA(creat),BLOQUEA(openat2),
        BLOQUEA(unlink),BLOQUEA(unlinkat),BLOQUEA(rmdir),
        BLOQUEA(truncate),BLOQUEA(ftruncate),BLOQUEA(fallocate),
        BLOQUEA(rename),BLOQUEA(renameat),BLOQUEA(link),BLOQUEA(linkat),
        SI(__NR_renameat2,0,3),CARGA(ARG(4)),SI(RENAME_NOREPLACE,1,0),FALLO,SYS,
        BLOQUEA(chmod),BLOQUEA(fchmodat),BLOQUEA(fchmodat2),
        BLOQUEA(chown),BLOQUEA(fchown),BLOQUEA(lchown),BLOQUEA(fchownat),
        BLOQUEA(utime),BLOQUEA(utimes),BLOQUEA(futimesat),
        /* utimensat(fd,NULL,...) es la única forma requerida para aplicar
           los tiempos al provisional abierto por el propio escritor. */
        SI(__NR_utimensat,0,5), CARGA(ARG(1)), SI(0,0,2),
        CARGA(ARG(1)+4), SI(0,1,0), FALLO, SYS,
        BLOQUEA(setxattr),BLOQUEA(lsetxattr),BLOQUEA(removexattr),
        BLOQUEA(lremovexattr),BLOQUEA(fremovexattr),
        RET(SECCOMP_RET_ALLOW)
    };
    return ACTIVAR(s);
}
