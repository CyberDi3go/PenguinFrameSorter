/* SPDX-License-Identifier: GPL-3.0-or-later
 * PID 1 de la máquina virtual de pruebas. Nunca entra en el producto.
 * Solo arranca dentro del invitado preparado por pruebas/maquina_flatpak.py.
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
int main(void) {
    struct utsname kernel;
    if(getpid()!=1 || getuid()!=0 || uname(&kernel) ||
       (strcmp(kernel.release,"7.3.11-arch1-2") && strcmp(kernel.release,"6.12.122+deb13-amd64")) ||
        access("/ensayo/pfsorter-solo-vm",F_OK)) return 200;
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
    EXIGE(mount("/dev/vdb","/datos","ext4",MS_NODEV|MS_NOSUID|MS_STRICTATIME,NULL)==0);
    struct stat s;
    EXIGE(stat("/datos/home",&s)==0 && s.st_uid==1000 && s.st_gid!=0);
    EXIGE(chown("/home/prueba",s.st_uid,s.st_gid)==0);
    pid_t pid=fork();
    EXIGE(pid>=0);
    if(!pid) {
        struct rlimit z={0,0};
        if(setrlimit(RLIMIT_CORE,&z) || setgroups(0,NULL) || setgid(s.st_gid) || setuid(s.st_uid)
          || prctl(PR_SET_NO_NEW_PRIVS,1,0,0,0) || getuid()==0) _exit(202);
        umask(0077);
        if(chdir("/datos/home") || access("/datos/home/.pf-local",R_OK))_exit(203);
        char *env[]={"TERM=dumb","NO_COLOR=1","HOME=/datos/home","PATH=/usr/bin:/bin","LANG=C.UTF-8",
            "XDG_DATA_HOME=/datos/data","XDG_CONFIG_HOME=/datos/config",
            "XDG_CACHE_HOME=/datos/cache","XDG_RUNTIME_DIR=/datos/run",
            "GIO_USE_VFS=local","TZ=UTC","FLATPAK_USER_DIR=/datos/data/flatpak",
            "FLATPAK_SYSTEM_DIR=/datos/system",
            "DBUS_SYSTEM_BUS_ADDRESS=unix:path=/datos/run/system-test",NULL};
        char *args[]={"/bin/bash","/ensayo/invitado.sh",NULL};
        execve(args[0],args,env);
        perror("Inicio de la prueba de Flatpak");
        _exit(204);
    }
    int w;
    pid_t h;
    do {h=wait(&w);} while(h!=pid && h>0);
    EXIGE(h==pid && WIFEXITED(w) && WEXITSTATUS(w)==0);
    errno=0;
    fin(0);
}
