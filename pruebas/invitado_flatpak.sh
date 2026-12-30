#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Solo en el sistema invitado de prueba. Guest VM only.
set -eu
[ "$UID" = 1000 ] && [ "$PPID" = 1 ] && [ "$HOME" = /datos/home ] &&
 [ -f /ensayo/pfsorter-solo-vm ] && [ -e /datos/home/.pf-local ] || exit 201
export PATH=/usr/bin:/bin
/usr/bin/dbus-daemon --config-file=/ensayo/bus.conf --fork --nopidfile
/usr/bin/flatpak --version
/usr/bin/flatpak list --user --columns=application,branch
/usr/bin/flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0-dev
export DISPLAY=:560 XAUTHORITY=/tmp/autoridad OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONHOME=/datos/data/flatpak/app/local.pfsorter.PenguinFrameSorter/current/active/files/bin/nucleo
export LD_LIBRARY_PATH="/ensayo/lib:$PYTHONHOME/lib:/usr/lib"
exec /ensayo/verificador
