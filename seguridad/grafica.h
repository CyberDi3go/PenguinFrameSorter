/* SPDX-License-Identifier: GPL-3.0-or-later
 * ES · Límites del único proceso que puede hablar con la tarjeta gráfica.
 * Todo son listas cerradas. Lo que no aparece aquí no se permite.
 * EN · Confinement of the only process allowed to talk to the graphics card.
 * Allow-lists only. Anything missing here is refused.
 */
#pragma once
/* El filtro común a los demás procesos no se usa en este. */
__attribute__((unused)) static int inicial(void);
#include "filtro.h"
#include <drm/drm.h>
#include <drm/amdgpu_drm.h>
#include <drm/i915_drm.h>
#include <drm/nouveau_drm.h>
#include <drm/xe_drm.h>
#include <linux/landlock.h>
#include <stdint.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/sysmacros.h>

#define G_LEER (LANDLOCK_ACCESS_FS_READ_DIR|LANDLOCK_ACCESS_FS_READ_FILE)
#define G_NODO (LANDLOCK_ACCESS_FS_READ_FILE|LANDLOCK_ACCESS_FS_WRITE_FILE|LANDLOCK_ACCESS_FS_IOCTL_DEV)
#define G_TODOS ((LANDLOCK_ACCESS_FS_IOCTL_DEV<<1)-1)
#define DEJA(n) SI(__NR_##n,0,1), RET(SECCOMP_RET_ALLOW)
/* El núcleo reparte estas órdenes por número y acepta varios tamaños. Mesa y
 * las cabeceras no coinciden en GEM_VA, así que se comparan tipo y número. */
#define ORDEN(n) SI((uint32_t)(n)&0xffff,0,1), RET(SECCOMP_RET_ALLOW)
#define CARGA_ORDEN CARGA(ARG(1)), BPF_STMT(BPF_ALU|BPF_AND|BPF_K,0xffff)

static int g_regla(int rs,const char *p,uint64_t permisos) {
    int fd=open(p,O_PATH|O_CLOEXEC);
    if(fd<0) return -1;
    struct landlock_path_beneath_attr r={.allowed_access=permisos,.parent_fd=fd};
    int e=(int)syscall(SYS_landlock_add_rule,rs,LANDLOCK_RULE_PATH_BENEATH,&r,0);
    close(fd);
    return e;
}

/* Lo que cada controlador de Mesa necesita para calcular en un nodo de render.
 * Sin pantalla, sin compartir memoria con otros procesos, sin prioridades ni
 * colas de usuario. Cada tarjeta recibe solo su lista. El mismo número
 * significa otra cosa en otro controlador. */
#define COMUNES_DRM \
    ORDEN(DRM_IOCTL_VERSION), ORDEN(DRM_IOCTL_GET_CAP), ORDEN(DRM_IOCTL_GEM_CLOSE), \
    ORDEN(DRM_IOCTL_SYNCOBJ_CREATE), ORDEN(DRM_IOCTL_SYNCOBJ_DESTROY), ORDEN(DRM_IOCTL_SYNCOBJ_WAIT), \
    ORDEN(DRM_IOCTL_SYNCOBJ_RESET), ORDEN(DRM_IOCTL_SYNCOBJ_SIGNAL), ORDEN(DRM_IOCTL_SYNCOBJ_TIMELINE_WAIT), \
    ORDEN(DRM_IOCTL_SYNCOBJ_TIMELINE_SIGNAL), ORDEN(DRM_IOCTL_SYNCOBJ_QUERY), ORDEN(DRM_IOCTL_SYNCOBJ_TRANSFER)
#define ORDENES_AMDGPU COMUNES_DRM, \
    ORDEN(DRM_IOCTL_AMDGPU_GEM_CREATE), ORDEN(DRM_IOCTL_AMDGPU_GEM_MMAP), ORDEN(DRM_IOCTL_AMDGPU_CTX), \
    ORDEN(DRM_IOCTL_AMDGPU_CS), ORDEN(DRM_IOCTL_AMDGPU_INFO), ORDEN(DRM_IOCTL_AMDGPU_GEM_VA), \
    ORDEN(DRM_IOCTL_AMDGPU_GEM_WAIT_IDLE), ORDEN(DRM_IOCTL_AMDGPU_WAIT_CS), ORDEN(DRM_IOCTL_AMDGPU_GEM_OP), \
    ORDEN(DRM_IOCTL_AMDGPU_GEM_METADATA)
/* Intel con i915. Sin memoria ajena (USERPTR), contadores de rendimiento ni registros. */
#define ORDENES_I915 COMUNES_DRM, \
    ORDEN(DRM_IOCTL_I915_GETPARAM), ORDEN(DRM_IOCTL_I915_QUERY), ORDEN(DRM_IOCTL_I915_GET_RESET_STATS), \
    ORDEN(DRM_IOCTL_I915_GEM_CREATE), ORDEN(DRM_IOCTL_I915_GEM_CREATE_EXT), ORDEN(DRM_IOCTL_I915_GEM_MMAP), \
    ORDEN(DRM_IOCTL_I915_GEM_MMAP_OFFSET), ORDEN(DRM_IOCTL_I915_GEM_EXECBUFFER2), ORDEN(DRM_IOCTL_I915_GEM_WAIT), \
    ORDEN(DRM_IOCTL_I915_GEM_BUSY), ORDEN(DRM_IOCTL_I915_GEM_CONTEXT_CREATE), ORDEN(DRM_IOCTL_I915_GEM_CONTEXT_DESTROY), \
    ORDEN(DRM_IOCTL_I915_GEM_CONTEXT_GETPARAM), ORDEN(DRM_IOCTL_I915_GEM_CONTEXT_SETPARAM), \
    ORDEN(DRM_IOCTL_I915_GEM_VM_CREATE), ORDEN(DRM_IOCTL_I915_GEM_VM_DESTROY), ORDEN(DRM_IOCTL_I915_GEM_GET_APERTURE), \
    ORDEN(DRM_IOCTL_I915_GEM_SET_CACHING), ORDEN(DRM_IOCTL_I915_GEM_SET_TILING), ORDEN(DRM_IOCTL_I915_GEM_GET_TILING)
/* Intel con xe. */
#define ORDENES_XE COMUNES_DRM, \
    ORDEN(DRM_IOCTL_XE_DEVICE_QUERY), ORDEN(DRM_IOCTL_XE_GEM_CREATE), ORDEN(DRM_IOCTL_XE_GEM_MMAP_OFFSET), \
    ORDEN(DRM_IOCTL_XE_VM_CREATE), ORDEN(DRM_IOCTL_XE_VM_DESTROY), ORDEN(DRM_IOCTL_XE_VM_BIND), \
    ORDEN(DRM_IOCTL_XE_EXEC_QUEUE_CREATE), ORDEN(DRM_IOCTL_XE_EXEC_QUEUE_DESTROY), \
    ORDEN(DRM_IOCTL_XE_EXEC_QUEUE_GET_PROPERTY), ORDEN(DRM_IOCTL_XE_EXEC)
/* NVIDIA con el controlador libre del núcleo. El de la marca no pasa por aquí. */
#define ORDENES_NOUVEAU COMUNES_DRM, \
    ORDEN(DRM_IOCTL_NOUVEAU_GETPARAM), ORDEN(DRM_IOCTL_NOUVEAU_CHANNEL_ALLOC), ORDEN(DRM_IOCTL_NOUVEAU_CHANNEL_FREE), \
    ORDEN(DRM_IOWR(DRM_COMMAND_BASE+DRM_NOUVEAU_NVIF,int)), ORDEN(DRM_IOCTL_NOUVEAU_GEM_NEW), \
    ORDEN(DRM_IOCTL_NOUVEAU_GEM_INFO), ORDEN(DRM_IOCTL_NOUVEAU_GEM_CPU_PREP), ORDEN(DRM_IOCTL_NOUVEAU_GEM_CPU_FINI), \
    ORDEN(DRM_IOCTL_NOUVEAU_VM_INIT), ORDEN(DRM_IOCTL_NOUVEAU_VM_BIND), ORDEN(DRM_IOCTL_NOUVEAU_EXEC)
enum { AMDGPU,I915,XE,NOUVEAU };
#define SEGUN(controlador,filtro) do { switch(controlador) { \
    case AMDGPU: filtro(ORDENES_AMDGPU); case I915: filtro(ORDENES_I915); \
    case XE: filtro(ORDENES_XE); case NOUVEAU: filtro(ORDENES_NOUVEAU); default: return -1; } } while(0)

/* Memoria, hilos, reloj y un canal. Solo puede mandarse señales a sí mismo. */
#define COMUNES(yo) \
    DEJA(read), DEJA(write), DEJA(writev), DEJA(recvfrom), DEJA(close), DEJA(poll), DEJA(ppoll), DEJA(futex), \
    DEJA(mmap), DEJA(munmap), DEJA(mremap), DEJA(madvise), DEJA(brk), DEJA(mprotect), \
    DEJA(rt_sigprocmask), DEJA(rt_sigaction), DEJA(rt_sigreturn), DEJA(restart_syscall), \
    DEJA(clock_gettime), DEJA(gettimeofday), DEJA(clock_nanosleep), DEJA(nanosleep), DEJA(sched_yield), \
    DEJA(getpid), DEJA(gettid), DEJA(getcpu), DEJA(getrandom), DEJA(alarm), \
    DEJA(sched_getaffinity), DEJA(rseq), DEJA(set_robust_list), DEJA(exit), DEJA(exit_group), \
    SI(__NR_tgkill,0,4), CARGA(ARG(0)), SI((uint32_t)(yo),0,1), RET(SECCOMP_RET_ALLOW), FALLO

/* Hilos sí, procesos y espacios de nombres no. glibc prueba clone si falta clone3. */
#define HILOS \
    SI(__NR_clone3,0,1), RET(SECCOMP_RET_ERRNO|ENOSYS), \
    SI(__NR_clone,0,4), CARGA(ARG(0)), BPF_JUMP(BPF_JMP|BPF_JSET|BPF_K,CLONE_THREAD,1,0), FALLO, \
    RET(SECCOMP_RET_ALLOW)

/* Primera fase. Cargar el controlador oficial, el modelo y los programas. */
#define ARRANQUE(...) { struct sock_filter f[]={ \
        BASE, COMUNES(getpid()), HILOS, \
        DEJA(openat), DEJA(open), DEJA(access), DEJA(faccessat), DEJA(faccessat2), DEJA(stat), DEJA(lstat), DEJA(fstat), \
        DEJA(newfstatat), DEJA(statx), DEJA(readlink), DEJA(readlinkat), DEJA(getdents64), DEJA(lseek), DEJA(pread64), \
        DEJA(fcntl), DEJA(getcwd), DEJA(uname), DEJA(sysinfo), DEJA(prlimit64), DEJA(getuid), DEJA(geteuid), DEJA(getgid), \
        DEJA(getegid), DEJA(getppid), DEJA(memfd_create), DEJA(ftruncate), DEJA(sched_setaffinity), \
        DEJA(sched_getparam), DEJA(sched_getscheduler), DEJA(sched_setscheduler), DEJA(setpriority), DEJA(eventfd2), \
        SI(__NR_prctl,0,6), CARGA(ARG(0)), SI(PR_SET_NAME,0,1), RET(SECCOMP_RET_ALLOW), SI(PR_GET_SECCOMP,1,0), FALLO, RET(SECCOMP_RET_ALLOW), \
        DEJA(seccomp), \
        SI(__NR_ioctl,1,0), FALLO, CARGA_ORDEN, __VA_ARGS__, FALLO \
    }; \
    return ACTIVAR(f); }
static int g_arranque(int controlador) { SEGUN(controlador,ARRANQUE); }

/* Segunda fase, antes de aceptar la primera imagen. Ya no abre ni consulta
 * ningún archivo. Crear un canal, recibir descriptores o ejecutar lo mata.
 * Una orden desconocida a la tarjeta se niega y Mesa decide si puede seguir. */
#define MUERTE RET(SECCOMP_RET_KILL_PROCESS)
#define SERVICIO(...) { struct sock_filter f[]={ \
        BASE, COMUNES(getpid()), HILOS, \
        DEJA(fstat), DEJA(lseek), \
        SI(__NR_prctl,0,4), CARGA(ARG(0)), SI(PR_SET_NAME,1,0), FALLO, RET(SECCOMP_RET_ALLOW), \
        SI(__NR_openat,0,1), FALLO, SI(__NR_readlink,0,1), FALLO, SI(__NR_newfstatat,0,1), FALLO, \
        SI(__NR_sched_setaffinity,0,1), FALLO, SI(__NR_getppid,0,1), RET(SECCOMP_RET_ALLOW), \
        SI(__NR_ioctl,1,0), MUERTE, CARGA_ORDEN, __VA_ARGS__, FALLO \
    }; \
    return ACTIVAR(f); }
static int g_servicio(int controlador) { SEGUN(controlador,SERVICIO); }
