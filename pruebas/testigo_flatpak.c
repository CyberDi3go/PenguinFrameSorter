/* SPDX-License-Identifier: GPL-3.0-or-later
 * Additional test binary, linked only for a throwaway VM. This never goes
 * into the shipped Flatpak bundle or the standard Linux build.
 */
#define _GNU_SOURCE
#include <unistd.h>
#include <sys/prctl.h>
#include <stdlib.h>
#include <string.h>
extern int Py_BytesMain(int, char **);
int main(int argc, char **argv) {
    const char *home=getenv("HOME");
    if ((argc!=1 && (argc!=2 || (strcmp(argv[1],"negativo") && strcmp(argv[1],"vacio") &&
         strcmp(argv[1],"lectura") && strcmp(argv[1],"catalogo")))) ||
        getuid()!=1000 || getuid()!=geteuid() || !home || strcmp(home,"/datos/home") ||
        prctl(PR_GET_NO_NEW_PRIVS,0,0,0,0)!=1 || prctl(PR_SET_DUMPABLE,0,0,0,0) ||
        access("/.flatpak-info",R_OK) || access("/app/.ensayo-privado-pf",R_OK) ||
        chdir("/app/bin") || clearenv()) return 203;
    if (setenv("PYTHONHOME","/app/bin/nucleo",1) ||
        setenv("PFSORTER_USUARIO","/datos/home",1) ||
        setenv("PFSORTER_BASE","/app/bin",1) ||
        setenv("HOME","/inexistente",1) || setenv("LANG","C.UTF-8",1))return 204;
    char *args[]={"/app/bin/testigo","-P","-s","-S","-B","-u","/app/cercas.py",argc==2?argv[1]:NULL,NULL};
    return Py_BytesMain(argc==2?8:7,args);
}
