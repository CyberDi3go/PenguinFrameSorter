/* SPDX-License-Identifier: GPL-3.0-or-later
 * Additional protection for the dedicated Flatpak build only. A Flatpak
 * cannot create the mount namespace used in the ordinary Linux build.
 * Linux Landlock ABI >= 5 is mandatory. Never pretend that filters loaded.
 */
#include "../../seguridad/filtro.h"
#include <linux/capability.h>
#include <linux/landlock.h>
#include <stdint.h>
#include <sys/statvfs.h>
#include <sys/stat.h>
#include <sys/syscall.h>

#define LEER (LANDLOCK_ACCESS_FS_READ_DIR|LANDLOCK_ACCESS_FS_READ_FILE)
#define CREAR (LEER|LANDLOCK_ACCESS_FS_WRITE_FILE|LANDLOCK_ACCESS_FS_MAKE_REG|LANDLOCK_ACCESS_FS_MAKE_DIR)
#define LIBRETA (CREAR|LANDLOCK_ACCESS_FS_REMOVE_FILE|LANDLOCK_ACCESS_FS_TRUNCATE)
#define DERECHOS ((LANDLOCK_ACCESS_FS_IOCTL_DEV<<1)-1)

/* No inherited capability to change metadata by name. Landlock itself
 * does not restrict every metadata syscall. Export uses descriptors only. */
static int metadata(void) {
    struct sock_filter reglas[]={
        BASE, BLOQUEA(chmod),BLOQUEA(fchmodat),BLOQUEA(fchmodat2),
        BLOQUEA(chown),BLOQUEA(fchownat),BLOQUEA(lchown),BLOQUEA(fchown),
        BLOQUEA(utime),BLOQUEA(utimes),BLOQUEA(futimesat),
        SI(__NR_utimensat,0,5), CARGA(ARG(1)), SI(0,0,2),
        CARGA(ARG(1)+4), SI(0,1,0), FALLO, SYS,
        BLOQUEA(setxattr),BLOQUEA(lsetxattr),BLOQUEA(removexattr),
        BLOQUEA(lremovexattr),BLOQUEA(fremovexattr),
        BLOQUEA(link),BLOQUEA(linkat),BLOQUEA(mount),BLOQUEA(umount2),
        BLOQUEA(chroot),BLOQUEA(unshare),BLOQUEA(pivot_root),
        RET(SECCOMP_RET_ALLOW)
    };
    return ACTIVAR(reglas);
}

static long version(void) {
    return syscall(SYS_landlock_create_ruleset,NULL,0,LANDLOCK_CREATE_RULESET_VERSION);
}

int pf_preparar(void) {
    struct __user_cap_header_struct h = { _LINUX_CAPABILITY_VERSION_3, 0 };
    struct __user_cap_data_struct d[2] = {{0}};
    if(getuid()==0 || getuid()!=geteuid() || getgid()!=getegid() ||
       syscall(SYS_capget,&h,d))return -1;
    for(unsigned i=0;i<2;++i)
        if(d[i].permitted || d[i].effective || d[i].inheritable)return -1;
    return inicial() || version()<5 || prctl(PR_GET_NO_NEW_PRIVS,0,0,0,0)!=1 ||
           prctl(PR_GET_SECCOMP,0,0,0,0)!=SECCOMP_MODE_FILTER || metadata();
}

/* 0: read-only file. 1: read-only tree. 2: catalog. 3: copy writer.
 * 4: directory listing only. Never grant file reads to the UI selector.
 * 5: root of the document portal, for the supervisor alone. This virtual
 * directory has no statvfs. The roles it starts use the other modes below it.
 * 6: move names inside one chosen folder. It cannot read or write a file, and
 * seccomp removes every call that deletes. Only this mode can reparent.
 * Directories must not stand in for single files. No device or socket
 * creation, or execution, even for the writer.
 */
int pf_restringir(int n,const int *fds,const int *modo) {
    long v=version();
    if(v<5 || n<0 || n>64) return -1;
    struct landlock_ruleset_attr a={
        .handled_access_fs=DERECHOS,
        .handled_access_net=LANDLOCK_ACCESS_NET_BIND_TCP|LANDLOCK_ACCESS_NET_CONNECT_TCP,
        .scoped= v>=6 ? LANDLOCK_SCOPE_ABSTRACT_UNIX_SOCKET : 0
    };
    int reglas=(int)syscall(SYS_landlock_create_ruleset,&a,sizeof(a),0);
    if(reglas<0) return -1;
    int r=-1;
    for(int j=0;j<n;j++){
        struct stat st;
        struct statvfs fs={0};
        if(fds[j]<0 || fstat(fds[j],&st) || (modo[j]!=5 && fstatvfs(fds[j],&fs))) goto salir;
        if((!modo[j] && !S_ISREG(st.st_mode)) || (modo[j] && !S_ISDIR(st.st_mode))) goto salir;
        uint64_t permisos;
        switch(modo[j]){
        case 0: permisos=LANDLOCK_ACCESS_FS_READ_FILE; break;
        case 1: permisos=LEER; break;
        case 2: permisos=LIBRETA; break;
        case 3: permisos=CREAR|LANDLOCK_ACCESS_FS_REMOVE_FILE; break;
        case 4: permisos=LANDLOCK_ACCESS_FS_READ_DIR; break;
        case 5: permisos=LIBRETA|LANDLOCK_ACCESS_FS_REFER; break;
        case 6: permisos=LANDLOCK_ACCESS_FS_READ_DIR|LANDLOCK_ACCESS_FS_MAKE_DIR|
            LANDLOCK_ACCESS_FS_MAKE_REG|LANDLOCK_ACCESS_FS_REMOVE_FILE|LANDLOCK_ACCESS_FS_REFER; break;
        default: goto salir;
        }
        if((modo[j]==2 || modo[j]==3 || modo[j]==5) &&
           (fs.f_flag&ST_RDONLY || st.st_uid!=getuid() || (st.st_mode&0022))) goto salir;
        if(modo[j]==6 && (fs.f_flag&ST_RDONLY || st.st_uid!=getuid())) goto salir;
        struct landlock_path_beneath_attr regla={.allowed_access=permisos,.parent_fd=fds[j]};
        if(syscall(SYS_landlock_add_rule,reglas,LANDLOCK_RULE_PATH_BENEATH,&regla,0)) goto salir;
    }
    r=(int)syscall(SYS_landlock_restrict_self,reglas,0);
salir:
    if(close(reglas))return -1;
    return r;
}
