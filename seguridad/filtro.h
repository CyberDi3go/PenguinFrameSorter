/* SPDX-License-Identifier: GPL-3.0-or-later
 * El primer filtro precede a Python. Los siguientes son acumulativos e
 * irreversibles. Solo se admite el ABI nativo x86-64.
 */
#pragma once
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <linux/audit.h>
#include <linux/filter.h>
#include <linux/seccomp.h>
#include <stddef.h>
#include <stdio.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/syscall.h>
#include <sys/resource.h>
#include <unistd.h>
#include <sched.h>
#include <sys/mount.h>
#include <sys/ioctl.h>

#define ARG(n) (offsetof(struct seccomp_data, args[n]))
#define CARGA(p) BPF_STMT(BPF_LD|BPF_W|BPF_ABS,(p))
#define SYS CARGA(offsetof(struct seccomp_data,nr))
#define SI(n,a,b) BPF_JUMP(BPF_JMP|BPF_JEQ|BPF_K,(n),(a),(b))
#define RET(c) BPF_STMT(BPF_RET|BPF_K,c)
#define FALLO RET(SECCOMP_RET_ERRNO|EPERM)
#define BLOQUEA(name) SI(__NR_##name,0,1), FALLO
#define BASE CARGA(offsetof(struct seccomp_data,arch)), \
    SI(AUDIT_ARCH_X86_64,1,0), RET(SECCOMP_RET_KILL_PROCESS), SYS, \
    BPF_JUMP(BPF_JMP|BPF_JGE|BPF_K,0x40000000,0,1), RET(SECCOMP_RET_KILL_PROCESS)
#define SOLO_LOCAL(s) SI(__NR_##s,0,3), CARGA(ARG(0)), SI(AF_UNIX,1,0), FALLO, SYS
#define ACTIVAR(f) instalar((f), sizeof(f)/sizeof(*f))

static int instalar(struct sock_filter *f, unsigned short n) {
    struct sock_fprog prog = {n,f};
    return syscall(SYS_seccomp, SECCOMP_SET_MODE_FILTER, SECCOMP_FILTER_FLAG_TSYNC, &prog) == 0 ? 0 : -1;
}

static int sin_volcados(void) {
    struct rlimit z = {0,0};
    return setrlimit(RLIMIT_CORE,&z) || (prctl(PR_GET_DUMPABLE,0,0,0,0)!=0 && prctl(PR_SET_DUMPABLE,0,0,0,0)) ||
        prctl(PR_SET_NO_NEW_PRIVS,1,0,0,0);
}

static int inicial(void) {
    struct sock_filter f[] = {
        BASE,
        /* Las cabeceras auditadas cubren hasta mseal. En un kernel más
         * reciente, toda llamada posterior se comporta como no implementada,
         * incluidas las nuevas variantes de modificación de atributos. */
        BPF_JUMP(BPF_JMP|BPF_JGE|BPF_K,463,0,1),RET(SECCOMP_RET_ERRNO|ENOSYS),
        SOLO_LOCAL(socket), SOLO_LOCAL(socketpair),
        /* Una pareja de datagramas admitiría sendto a un tercero. El IPC
         * solo requiere flujos anónimos ya conectados entre dos extremos. */
        SI(__NR_socketpair,0,4), CARGA(ARG(1)),
        BPF_STMT(BPF_ALU|BPF_AND|BPF_K,15), SI(SOCK_STREAM,1,0), FALLO, SYS,
        BLOQUEA(listen), BLOQUEA(accept), BLOQUEA(accept4), BLOQUEA(bind),
        BLOQUEA(io_uring_setup), BLOQUEA(io_uring_enter), BLOQUEA(io_uring_register),
        BLOQUEA(ptrace), BLOQUEA(process_vm_writev), BLOQUEA(process_vm_readv),
        BLOQUEA(pidfd_getfd), BLOQUEA(open_by_handle_at), BLOQUEA(name_to_handle_at),
        BLOQUEA(userfaultfd), BLOQUEA(bpf), BLOQUEA(perf_event_open),
        BLOQUEA(kexec_load), BLOQUEA(kexec_file_load), BLOQUEA(init_module),
        BLOQUEA(finit_module), BLOQUEA(delete_module), BLOQUEA(reboot),
        BLOQUEA(add_key), BLOQUEA(request_key), BLOQUEA(keyctl),
        BLOQUEA(mq_open), BLOQUEA(mq_unlink), BLOQUEA(fanotify_init),
        BLOQUEA(setns), BLOQUEA(swapon), BLOQUEA(swapoff),
        BLOQUEA(quotactl), BLOQUEA(quotactl_fd),
        /* Ninguna orden de modificación de ficheros, volúmenes o terminal.
         * Se necesitan consultas inocuas, control del descriptor y la familia
         * DRM del trabajador gráfico. Solo ese recinto recibe un nodo render. */
        SI(__NR_ioctl,1,0), RET(SECCOMP_RET_ALLOW), CARGA(ARG(1)),
        SI(TCGETS,0,1), RET(SECCOMP_RET_ALLOW),
        SI(TIOCGWINSZ,0,1), RET(SECCOMP_RET_ALLOW),
        SI(FIONBIO,0,1), RET(SECCOMP_RET_ALLOW),
        SI(FIONREAD,0,1), RET(SECCOMP_RET_ALLOW),
        SI(FIOCLEX,0,1), RET(SECCOMP_RET_ALLOW),
        SI(FIONCLEX,0,1), RET(SECCOMP_RET_ALLOW),
        BPF_STMT(BPF_ALU|BPF_AND|BPF_K,0xff00),
        SI('d'<<8,1,0), FALLO,
        RET(SECCOMP_RET_ALLOW)
    };
    return sin_volcados() || ACTIVAR(f);
}
