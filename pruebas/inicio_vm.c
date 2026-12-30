/* SPDX-License-Identifier: GPL-3.0-or-later
 * PID 1 de la máquina virtual de pruebas. Nunca entra en el producto.
 * Solo arranca dentro del invitado preparado por pruebas/maquina.py.
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/reboot.h>
#include <sys/mount.h>
#include <sys/wait.h>
#include <sys/stat.h>
#include <sys/utsname.h>
#include <sys/prctl.h>
#include <sys/resource.h>
#include <grp.h>
#include <unistd.h>
#include <fcntl.h>
#include <string.h>
#include <errno.h>
#ifdef VOLUMENES_QA
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <linux/btrfs.h>
#endif

static void fin(int causa) {
    printf("FIN_VM_PFSORTER=%d errno=%d\n",causa,errno);
    fflush(stdout);
    sync();
    reboot(RB_POWER_OFF);
    _exit(125);
}
#define EXIGE(ok) do { if(!(ok)) fin(__LINE__); } while(0)
static void memoria(const char *p,const char *op) {
    EXIGE(mount("tmpfs",p,"tmpfs",MS_NOSUID|MS_NODEV|MS_NOEXEC,op)==0);
}
#ifdef VOLUMENES_QA
/* Solo el PID 1 de la máquina sintética, antes de bajar a usuario normal.
 * Los tres módulos proceden del mismo paquete firmado que el kernel invitado. */
static void modulo_arch(const char *k) {
    int fd=open(k,O_RDONLY|O_CLOEXEC|O_NOFOLLOW);
    EXIGE(fd>=0);
    EXIGE(syscall(SYS_finit_module,fd,"",0)==0);
    EXIGE(close(fd)==0);
}
static void volumenes(uid_t usuario,gid_t grupo) {
    const unsigned long flags=MS_NODEV|MS_NOSUID|MS_NOEXEC|MS_STRICTATIME;
    EXIGE(usuario==1000 && grupo==1000);
    EXIGE(mount("/dev/vdc","/principal","btrfs",flags,NULL)==0);
    int fd=open("/principal",O_RDONLY|O_DIRECTORY|O_CLOEXEC);
    EXIGE(fd>=0);
    struct btrfs_ioctl_vol_args sub={0};
    strcpy(sub.name,"@fotos");
    EXIGE(ioctl(fd,BTRFS_IOC_SUBVOL_CREATE,&sub)==0);
    EXIGE(close(fd)==0);
    EXIGE(mount("/dev/vdc","/btrfs","btrfs",flags,"subvol=/@fotos")==0);
    EXIGE(chown("/btrfs",usuario,grupo)==0);
    printf("Btrfs y subvolumen de prueba montados en el invitado\n");
    modulo_arch("/ensayo/xfs.ko");
    EXIGE(mount("/dev/vdd","/xfs","xfs",flags,NULL)==0);
    EXIGE(chown("/xfs",usuario,grupo)==0);
    printf("XFS de prueba montado en el invitado\n");
    modulo_arch("/ensayo/nls_utf8.ko");
    modulo_arch("/ensayo/exfat.ko");
    EXIGE(mount("/dev/vde","/exfat","exfat",flags,"uid=1000,gid=1000,fmask=0177,dmask=0077,iocharset=utf8")==0);
    printf("exFAT de prueba montado en el invitado\n");
}
#endif
int main(void) {
    struct utsname kernel;
    if(getpid()!=1 || getuid()!=0 || uname(&kernel) ||
       strcmp(kernel.release,"7.3.11-arch1-2") || access("/ensayo/pfsorter-solo-vm",F_OK)) return 200;
    setbuf(stdout,NULL);
    printf("Kernel invitado %s %s\n",kernel.release,kernel.machine);
    EXIGE(mount("proc","/proc","proc",MS_NOSUID|MS_NODEV|MS_NOEXEC,NULL)==0);
    EXIGE(mount("sysfs","/sys","sysfs",MS_NOSUID|MS_NODEV|MS_NOEXEC|MS_RDONLY,NULL)==0);
    if(access("/dev/null",F_OK))
        EXIGE(mount("dev","/dev","devtmpfs",MS_NOSUID,NULL)==0);
    mkdir("/dev/shm",01777);
    memoria("/dev/shm","size=64m,mode=1777");
    memoria("/tmp","size=64m,mode=1777");
    EXIGE(mkdir("/tmp/.X11-unix",01777)==0);
    EXIGE(chmod("/tmp/.X11-unix",01777)==0);
    memoria("/var","size=32m,mode=0755");
    EXIGE(mkdir("/var/lib",0755)==0);
    EXIGE(mkdir("/var/lib/xkb",01777)==0);
    EXIGE(chmod("/var/lib/xkb",01777)==0);
    memoria("/run","size=24m,mode=0755");
    memoria("/home","size=24m,mode=0755");
    EXIGE(mkdir("/home/prueba",0700)==0);
    EXIGE(mount("/dev/vdb","/datos","ext4",MS_NODEV|MS_NOSUID|MS_NOEXEC|MS_STRICTATIME,NULL)==0);
    struct stat s;
    EXIGE(stat("/origen",&s)==0 && s.st_uid>=1000 && s.st_gid!=0);
    EXIGE(chown("/home/prueba",s.st_uid,s.st_gid)==0);
#ifdef VOLUMENES_QA
    volumenes(s.st_uid,s.st_gid);
#endif
    pid_t pid=fork();
    EXIGE(pid>=0);
    if(!pid) {
        struct rlimit z={0,0};
        if(setrlimit(RLIMIT_CORE,&z) || setgroups(0,NULL) || setgid(s.st_gid) || setuid(s.st_uid)
          || prctl(PR_SET_NO_NEW_PRIVS,1,0,0,0) || getuid()==0) _exit(202);
        umask(0077);
        if(chdir("/home/prueba")) _exit(203);
        char *env[]={"PATH=/usr/bin","LANG=C.UTF-8","LC_ALL=C.UTF-8","NO_COLOR=1","TZ=UTC","HOME=/home/prueba",
            "LD_LIBRARY_PATH=/ensayo/lib:/PenguinFrameSorter 1.0-dev/nucleo/lib:/usr/lib","DISPLAY=:560",
            "XAUTHORITY=/tmp/autoridad","OMP_NUM_THREADS=1","OPENBLAS_NUM_THREADS=1",
            "PYTHONHOME=/PenguinFrameSorter 1.0-dev/nucleo",NULL};
        char *args[]={"/ensayo/verificador",NULL};
        execve(args[0],args,env);
        perror("Interpretador del verificador");
        _exit(204);
    }
    int w;
    pid_t h;
    do {h=wait(&w);} while(h!=pid && h>0);
    EXIGE(h==pid && WIFEXITED(w) && WEXITSTATUS(w)==0);
    errno=0;
    fin(0);
}
