#!/bin/bash
# Penguin Frame Sorter · Elegir carpetas con ventanas y abrir la aplicación.
# Choose folders with regular windows, then open the app.
# GPL-3.0-or-later · Sin garantía / No warranty
#
#   bash elegir-carpetas.sh              Elegir y abrir / Choose and open
#   bash elegir-carpetas.sh --instalar   Añadir al menú / Add to the menu
#   bash elegir-carpetas.sh --quitar     Quitar del menú / Remove from the menu
#
# Se ejecuta fuera de la aplicación. Le concede las rutas elegidas solo para
# este arranque y el origen en solo lectura. No usa red, no guarda las rutas,
# no lee el contenido de las carpetas y no cambia permisos de Flatpak.
# Runs outside the app. Grants the chosen paths for this launch only, with a
# read-only source. No network, no stored paths, no permanent overrides.
set -euo pipefail
umask 077
APP="local.pfsorter.PenguinFrameSorter"
RAMA="1.0"
TITULO="Penguin Frame Sorter"
MENU="${XDG_DATA_HOME:-$HOME/.local/share}/applications/local.pfsorter.elegir.desktop"
PROPIO="${XDG_DATA_HOME:-$HOME/.local/share}/pfsorter-elegir/elegir-carpetas.sh"

case "${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}" in es*) ES=1;; *) ES=0;; esac
t() { if [ "$ES" = 1 ]; then printf '%s' "$1"; else printf '%s' "$2"; fi; }

# Ventanas del escritorio: zenity, kdialog, GTK de GNOME o el terminal.
motor() {
    local orden="zenity kdialog gjs" k
    case "${XDG_CURRENT_DESKTOP:-}" in *KDE*) orden="kdialog zenity gjs";; esac
    if [ -n "${WAYLAND_DISPLAY:-}${DISPLAY:-}" ]; then
        for k in $orden; do
            if command -v "$k" >/dev/null 2>&1; then printf '%s' "$k"; return; fi
        done
    fi
    if [ -t 0 ]; then printf terminal; else printf nada; fi
}
MOTOR="$(motor)"

GTK='imports.gi.versions.Gtk="4.0";
const {Gtk,Gio,GLib}=imports.gi;
const [modo,texto,a,b]=ARGV;
Gtk.init();
const bucle=new GLib.MainLoop(null,false);
let salida=1;
if (modo==="carpeta") {
    const d=new Gtk.FileDialog({title:texto,modal:true,initial_folder:Gio.File.new_for_path(a)});
    d.select_folder(null,null,(o,r)=>{
        try { print(o.select_folder_finish(r).get_path()); salida=0; } catch (e) {}
        bucle.quit();
    });
} else {
    const botones=b ? [a,b] : [a];
    const d=new Gtk.AlertDialog({message:"Penguin Frame Sorter",detail:texto,buttons:botones,cancel_button:-1});
    d.choose(null,null,(o,r)=>{
        try { const k=o.choose_finish(r); if (k>=0) { print(botones[k]); salida=0; } } catch (e) {}
        bucle.quit();
    });
}
bucle.run();
imports.system.exit(salida);'

carpeta() { # texto, inicio
    case "$MOTOR" in
        zenity) zenity --file-selection --directory --title="$1" --filename="$2/" 2>/dev/null;;
        kdialog) kdialog --title "$1" --getexistingdirectory "$2" 2>/dev/null;;
        gjs) gjs -c "$GTK" carpeta "$1" "$2" 2>/dev/null;;
        terminal) local r; printf '%s\n> ' "$1" >&2; IFS= read -r r; r="${r/#\~\//$HOME/}"; [ -n "$r" ] && printf '%s\n' "$r";;
        *) return 1;;
    esac
}
aviso() {
    case "$MOTOR" in
        zenity) zenity --error --no-markup --width=460 --title="$TITULO" --text="$1" 2>/dev/null || true;;
        kdialog) kdialog --title "$TITULO" --error "$1" 2>/dev/null || true;;
        gjs) gjs -c "$GTK" aviso "$1" OK >/dev/null 2>&1 || true;;
    esac
    printf '%s\n' "$1" >&2
}
# Devuelve 0 con la primera opción, 1 con la segunda y 2 al cancelar.
opcion() { # texto, primera, segunda
    local r=0 s=""
    case "$MOTOR" in
        zenity) s="$(zenity --list --radiolist --hide-header --width=560 --height=300 --title="$TITULO" --text="$1" \
                    --column= --column= TRUE "$2" FALSE "$3" 2>/dev/null)" || return 2;;
        kdialog) kdialog --title "$TITULO" --yesnocancel "$1" --yes-label "$2" --no-label "$3" 2>/dev/null || r=$?
                 [ "$r" -le 1 ] && return "$r"; return 2;;
        gjs) s="$(gjs -c "$GTK" opcion "$1" "$2" "$3" 2>/dev/null)" || return 2;;
        terminal) printf '%s\n1) %s\n2) %s\n> ' "$1" "$2" "$3" >&2; IFS= read -r r || return 2
                  case "$r" in 1) return 0;; 2) return 1;; *) return 2;; esac;;
        *) return 2;;
    esac
    case "$s" in "$2") return 0;; "$3") return 1;; *) return 2;; esac
}
parar() { aviso "$1"; exit 1; }

# Las mismas ubicaciones que admite la aplicación, que vuelve a comprobarlas.
admitida() { # ruta real, 1 si se añadirá una carpeta dentro
    local p="$1" extra="${2:-0}" resto n k
    case "$p" in *[[:cntrl:]]*|*:*|*\;*|*\\*) return 1;; esac
    case "$p/" in
        "$CASA/"*) resto="${p#"$CASA"}"; n=1;;
        /run/media/*) resto="${p#/run/media}"; n=3;;
        /media/*) resto="${p#/media}"; n=3;;
        /mnt/*) resto="${p#/mnt}"; n=2;;
        *) return 1;;
    esac
    local IFS=/ partes
    read -r -a partes <<<"${resto#/}"
    [ $((${#partes[@]}+extra)) -ge "$n" ] || return 1
    for k in "${partes[@]}"; do
        case "$k" in ""|.*|" "*|*" ") return 1;; esac
    done
}
dentro() { case "$2/" in "$1/"*) return 0;; esac; return 1; }

propia() { # Crear la carpeta privada o comprobar la que ya existe.
    local d="$1" modo
    if [ ! -e "$d" ] && [ ! -L "$d" ]; then
        mkdir -m 700 -- "$d" 2>/dev/null || parar "$(t "No se ha podido crear esta carpeta:" "This folder could not be created:")

$d"
    fi
    modo="$(stat -c %a -- "$d")"
    if [ -L "$d" ] || [ ! -d "$d" ] || [ ! -O "$d" ] || [ $((0$modo & 022)) -ne 0 ]; then
        parar "$(t "Esta carpeta ya existe y no es privada de tu usuario. No se ha cambiado nada. Elige otra ubicación o revisa sus permisos." \
                   "This folder already exists and is not private to your user. Nothing was changed. Choose another location or review its permissions.")

$d"
    fi
}

case "${1:-}" in
    "") ;;
    --instalar)
        [ -f "$0" ] || { t "Descarga el archivo y ejecútalo desde el disco." "Download the file and run it from disk."; echo; exit 1; }
        case "$PROPIO" in *[!A-Za-z0-9/._@+-]*) parar "$(t "La ruta de tu carpeta personal tiene caracteres que el menú no admite. Ejecuta el archivo desde el terminal." "Your home path has characters the menu does not support. Run the file from a terminal.")";; esac
        mkdir -p -- "${PROPIO%/*}" "${MENU%/*}"
        [ "$0" -ef "$PROPIO" ] || install -m 700 -- "$0" "$PROPIO"
        cat >"$MENU" <<FIN
[Desktop Entry]
Type=Application
Name=Penguin Frame Sorter · Choose folders
Name[es]=Penguin Frame Sorter · Elegir carpetas
Comment=Choose folders and open the app with access to them only
Comment[es]=Elegir carpetas y abrir la aplicación con acceso solo a ellas
Exec=/bin/bash $PROPIO
Icon=$APP
Terminal=false
Categories=Graphics;
FIN
        t "Listo. Busca «Penguin Frame Sorter · Elegir carpetas» en el menú de aplicaciones." "Done. Look for “Penguin Frame Sorter · Choose folders” in the application menu."; echo
        exit 0;;
    --quitar)
        rm -f -- "$MENU" "$PROPIO"
        rmdir -- "${PROPIO%/*}" 2>/dev/null || true
        t "Quitado del menú. La aplicación y tus carpetas siguen igual." "Removed from the menu. The app and your folders are unchanged."; echo
        exit 0;;
    *) sed -n '2,8p' "$0"; exit 2;;
esac

[ "$(id -u)" -ne 0 ] || parar "$(t "Usa tu cuenta normal, no la de administrador." "Use your regular account, not the administrator.")"
[ "$MOTOR" != nada ] || { echo "Instala zenity o ejecuta este archivo en un terminal. / Install zenity or run this file in a terminal." >&2; exit 1; }
command -v flatpak >/dev/null 2>&1 || parar "$(t "Flatpak no está instalado." "Flatpak is not installed.")"
flatpak info --user "$APP//$RAMA" >/dev/null 2>&1 || parar "$(t "Penguin Frame Sorter no está instalado para tu usuario." "Penguin Frame Sorter is not installed for your user.")"
CASA="$(realpath -e -- "$HOME")"

while :; do
    ORIGEN="$(carpeta "$(t "Elige la carpeta con tus fotos y vídeos (solo lectura)" "Choose the folder with your photos and videos (read-only)")" "$CASA")" || exit 0
    ORIGEN="$(realpath -e -- "$ORIGEN" 2>/dev/null)" && [ -d "$ORIGEN" ] && admitida "$ORIGEN" && break
    aviso "$(t "Esa ubicación no se puede usar. Elige una subcarpeta concreta de tu carpeta personal o de un disco, no la carpeta personal ni el disco enteros. No se admiten carpetas ocultas ni nombres con dos puntos, punto y coma o barra invertida." \
               "That location cannot be used. Choose a specific folder inside your home or a drive, not the whole home or drive. Hidden folders and names with a colon, semicolon or backslash are not supported.")"
    [ "$MOTOR" != terminal ] || exit 1
done

PERMISOS=("--filesystem=$ORIGEN:ro")
R=0
opcion "$(t "¿Qué quieres hacer? Los originales no se modifican en ningún caso." "What do you want to do? Originals are never modified.")" \
       "$(t "Organizar y hacer copias por temas" "Organize and copy by topic")" "$(t "Solo buscar, sin guardar nada" "Search only, saving nothing")" || R=$?
[ "$R" -ne 2 ] || exit 0
if [ "$R" -eq 0 ]; then
    while :; do
        SITIO="$(carpeta "$(t "Elige dónde guardar. Se usarán dos carpetas ahí: Catalogos y Copias" "Choose where to save. Two folders are used there: Catalogos and Copias")" "$CASA")" || exit 0
        if SITIO="$(realpath -e -- "$SITIO" 2>/dev/null)" && [ -d "$SITIO" ] && admitida "$SITIO" 1 &&
           ! dentro "$ORIGEN" "$SITIO/Catalogos" && ! dentro "$SITIO/Catalogos" "$ORIGEN" &&
           ! dentro "$ORIGEN" "$SITIO/Copias" && ! dentro "$SITIO/Copias" "$ORIGEN"; then break; fi
        aviso "$(t "Ahí no se puede guardar. Elige una ubicación tuya que esté fuera de la carpeta de fotos." "Saving there is not possible. Choose a location of yours outside the photo folder.")"
        [ "$MOTOR" != terminal ] || exit 1
    done
    propia "$SITIO/Catalogos"
    propia "$SITIO/Copias"
    PERMISOS+=("--filesystem=$SITIO/Catalogos" "--filesystem=$SITIO/Copias")
fi
exec flatpak run --user "${PERMISOS[@]}" "$APP//$RAMA"
