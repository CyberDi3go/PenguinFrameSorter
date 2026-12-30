/* SPDX-License-Identifier: GPL-3.0-or-later
 * ES · No publicar una consola de Python con el programa. Esta segunda etapa
 * solo ejecuta el punto de entrada fijo, después del lanzador estático.
 * EN · One fixed Python entry point. No interpreter CLI, scripts or user flags.
 */
#include "filtro.h"
#include <dlfcn.h>
#include <limits.h>
#include <stdlib.h>
#include <string.h>

/* CPython stable ABI since 3.8. No access to interpreter internals. */
typedef int (*arranque_t)(int, char **);

int main(int argc, char **argv) {
    /* exec resets dumpability on Linux. Restore the limit before loading
     * the interpreter, including when a user invokes this file directly. */
    if (prctl(PR_GET_NO_NEW_PRIVS,0,0,0,0)!=1 ||
        prctl(PR_GET_SECCOMP,0,0,0,0)!=SECCOMP_MODE_FILTER ||
        inicial() || argc!=1 || !argv[0] || strcmp(argv[0],"nucleo/bin/pfsorter-core") ||
        getuid()==0 || getuid()!=geteuid() || getgid()!=getegid()) return 108;
    char raiz[PATH_MAX+1],ruta[PATH_MAX+1];
    const char *base=getenv("PFSORTER_BASE");
    const char *enlace=getenv("LD_BIND_NOW");
    if (!base || !enlace || strcmp(enlace,"1") || !getcwd(raiz,sizeof(raiz)) ||
        strcmp(raiz,base) || base[0]!='/') return 108;
    ssize_t n=readlink("/proc/self/exe",ruta,PATH_MAX);
    size_t l=strlen(raiz);
    if (n<1 || n>=PATH_MAX || (size_t)n<=l) return 108;
    ruta[n]=0;
    if (strncmp(ruta,raiz,l) || strcmp(ruta+l,"/nucleo/bin/pfsorter-core")) return 108;
    /* Load only after restoring the kernel protections. The package manifest
     * covers this library, its dependencies and the complete library path. */
    void *lib=dlopen("nucleo/lib/libpython3.13.so.1.0",RTLD_NOW|RTLD_GLOBAL);
    if (!lib) return 109;
    arranque_t ejecutar=(arranque_t)dlsym(lib,"Py_BytesMain");
    if (!ejecutar) return 109;
    char *args[]={"nucleo/bin/pfsorter-core","-I","-S","-B","-X","utf8",
                  "nucleo/app/inicio.py",NULL};
    return ejecutar(7,args);
}
