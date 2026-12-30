/* SPDX-License-Identifier: GPL-3.0-or-later
 * Only in the virtual machine. Never packaged with the desktop program.
 */
#include <unistd.h>
#include <sys/prctl.h>
extern int Py_BytesMain(int, char **);
int main(void) {
    if (getppid()!=1 || getuid()!=1000 || getuid()!=geteuid() ||
        prctl(PR_GET_NO_NEW_PRIVS,0,0,0,0)!=1 || prctl(PR_SET_DUMPABLE,0,0,0,0) ||
        access("/ensayo/pfsorter-solo-vm",R_OK)) return 203;
    char *args[]={"/ensayo/verificador","-P","-s","-S","-B","-u","/ensayo/invitado.py",NULL};
    return Py_BytesMain(7,args);
}
