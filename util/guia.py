#!/usr/bin/python3
"""ES/EN. Build a static trial guide from trusted synthetic GUI test captures only.

No part of this script ships inside the application. Do not copy real users'
screenshots into build/. Capture both GUI test runs before using this tool.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import os

from icono import trazos
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import registerFont, stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "PenguinFrameSorter-1.0-dev-guia.pdf"
W, H = A4
LEFT = 36
RIGHT = W - LEFT
BODY = RIGHT - LEFT
INK = "#122732"
TEAL = "#096753"
DIM = "#435963"
MIST = "#E8F4F0"
PALE = "#FDF1D8"
SIENNA = "#794507"
LINE = "#CBDCD8"
# Embedded subsets of Liberation Sans (SIL OFL 1.1), Debian fonts-liberation.
BOLD = "LiberationSans-Bold"
PLAIN = "LiberationSans-Regular"


def fonts():
    for name, digest in (
        (PLAIN, "bade59d822652f76e6941aa87b40a87c13d1cc70db98ededb5011127efafd1d3"),
        (BOLD, "1b5f2da6f4cadce4c05b9ecebe3a6fcd374eb95ae443605e799f4c3287978939"),
    ):
        data = (Path("/usr/share/fonts/truetype/liberation") / (name + ".ttf")).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError("Check Debian fonts-liberation and its license before rebuilding.")
        registerFont(TTFont(name, BytesIO(data), validate=1))


def box(x, y, w, h, color, radius=0):
    c.setFillColor(HexColor(color))
    c.roundRect(x, H-y-h, w, h, radius, stroke=0, fill=1)


def label(x, y, s, size=11, color=INK, font=PLAIN, width=BODY, align="left"):
    s.encode("cp1252")
    if stringWidth(s, font, size) > width + .01:
        raise ValueError(f"Line too wide ({width}) for {s!r}")
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    draw = {"left": c.drawString, "right": c.drawRightString}[align]
    draw(x, H-y, s)


def para(x, y, s, width, max_lines, size=11.4, leading=15, color=INK):
    lines = []
    pending = ""
    for word in s.split():
        trial = (pending + " " + word).strip()
        if stringWidth(trial, PLAIN, size) > width:
            lines.append(pending)
            pending = word
        else:
            pending = trial
    lines.append(pending)
    if len(lines) > max_lines:
        raise ValueError(f"Too many lines ({len(lines)} > {max_lines}): {lines}")
    for i, line in enumerate(lines):
        label(x, y+i*leading, line, size, color, width=width)


def logo():
    c.saveState()
    c.translate(LEFT, H-22)
    c.scale(24/512, -24/512)
    for color, contorno in trazos():
        q=c.beginPath()
        ys=[]
        for op, *xy in contorno:
            {"M":q.moveTo, "L":q.lineTo, "C":q.curveTo}[op](*xy)
            ys+=xy[-1:]
        q.close()
        tonos=(color,) if isinstance(color,str) else color
        opacos=[HexColor(t[:7]) for t in tonos]
        alfas=[int(t[7:] or "FF",16)/255 for t in tonos]
        c.saveState()
        c.setFillAlpha(sum(alfas)/len(alfas))
        if len(tonos)==2 and alfas==[1,1]:
            c.clipPath(q, stroke=0, fill=0)
            c.linearGradient(0, min(ys), 0, max(ys), opacos)
        else:
            c.setFillColor(opacos[0])
            c.drawPath(q, stroke=0, fill=1)
        c.restoreState()
    c.restoreState()


# A fixed set of synthetic QA screenshots. Verify dimensions and cap file size
# before embedding, never accepting arbitrary image paths from the CLI.
def shot(name, x, top, width, max_h):
    expected = {"portada": (1340, 855), "buscar-muestras": (1340, 855), "exclusiones-ram": (1480, 955),
                "biblioteca": (1480, 955), "previa-copias": (730, 556),
                "resultado-copias": (435, 324 if english else 339)}[name]
    p = ROOT / "build" / (("en-" if english else "") + name + ".png")
    if p.is_symlink() or p.resolve() != p or not p.is_file() or p.stat().st_size > 2500000:
        raise ValueError(p)
    raw = p.read_bytes()
    # The synthetic ID can wrap to a second line. Accept only the observed
    # Qt dialog heights in each locale, keeping the width fixed.
    if name=="resultado-copias":
        height=int.from_bytes(raw[20:24],"big")
        if height in ((309,324,369) if english else (324,339,400)):
            expected=(435,height)
    if raw[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" or raw[16:24] != b"".join(
            n.to_bytes(4, "big") for n in expected):
        raise ValueError(p)
    im = ImageReader(BytesIO(raw))
    height = width * expected[1] / expected[0]
    if height > max_h or im.getSize() != expected:
        raise ValueError((p, height))
    c.drawImage(im, x, H-top-height, width, height)


def page(i, kicker, title, intro):
    number = i + (7 if english else 0)
    key = "page-"+str(number)
    c.bookmarkPage(key)
    c.addOutlineEntry(("EN  " if english else "ES  ")+title,key)
    logo()
    label(LEFT+32, 41, "Penguin Frame Sorter", 16.5, INK, BOLD, 211)
    label(RIGHT, 39, "1.0-dev    /    LINUX    /    x86_64", 9.5, DIM, BOLD, 220, "right")
    box(LEFT, 60, BODY, 0.7, LINE)
    label(LEFT, 82, f"0{i}     /     {kicker}", 10, TEAL, BOLD)
    label(LEFT, 116, title, 28.5, INK, BOLD)
    label(LEFT, 139, intro, 12, DIM)
    box(LEFT, H-45, BODY, 0.65, LINE)
    lang = "EN  /  8-14" if english else "ES  /  1-7"
    other = "Español  1-7" if english else "English  8-14"
    label(LEFT, H-26, lang+"      ·      "+other, 9.3, DIM, BOLD, 195)
    footer = "Validation pending   /   Disposable samples only" if english else \
             "Validación pendiente   /   Solo muestras desechables"
    label(RIGHT-42, H-26, footer, 9.2, DIM, PLAIN, 248, "right")
    label(RIGHT, H-26, f"{number} / 14", 10, TEAL, BOLD, 38, "right")


def note(top, title, s, warn=False):
    bg, fg = (PALE, SIENNA) if warn else (MIST, TEAL)
    box(LEFT, top, BODY, 69, bg, 6)
    box(LEFT, top+12, 3, 45, fg, 1)
    label(LEFT+14, top+20, title, 12, fg, BOLD, BODY-25)
    para(LEFT+14, top+38, s, BODY-28, 2, 11.1, 14.3)


def steps(top, rows):
    for i, (head, detail) in enumerate(rows):
        y = top + i*60
        box(LEFT, y-13, 20, 20, MIST, 5)
        label(LEFT+7, y+1, str(i+1), 11, TEAL, BOLD, 12)
        label(LEFT+30, y, head, 12.2, TEAL, BOLD, BODY-30)
        para(LEFT+30, y+16, detail, BODY-31, 2, 11.2, 14.3)


def flow(i, header, image, caption, rows, highlight):
    page(i+2, *header)
    shot(image, LEFT, 155, BODY, 338)
    label(LEFT, 508, caption, 9.3, DIM)
    steps(535, rows)
    note(711, *highlight)
    c.showPage()


def export(header, captions, rows, highlight):
    page(6, *header)
    shot("previa-copias", LEFT, 156, 309, 236)
    shot("resultado-copias", LEFT+323, 156, BODY-323, 186)
    label(LEFT, 406, captions[0], 9.4, DIM, width=315)
    label(LEFT+323, 355, captions[1], 9.4, DIM, width=BODY-323)
    label(LEFT+323, 383, "28 + 2 = 30", 18, TEAL, BOLD, BODY-323)
    label(LEFT+323, 403, captions[2], 10.2, DIM, width=BODY-323)
    steps(439, rows)
    note(711, *highlight)
    c.showPage()


def xlate(es, en):
    return en if english else es


def packages():
    page(1, xlate("GUÍA LOCAL", "OFFLINE GUIDE"),
         xlate("Elige cómo probarlo", "Choose a way to try it"),
         xlate("Una carpeta de prueba, un catálogo privado y copias por tema solo si las autorizas.",
               "One test folder, a private catalog and copies by topic only with your approval."))
    box(LEFT, 160, BODY, 152, INK, 10)
    label(LEFT+17, 184, xlate("LA PRIMERA PRUEBA", "THE FIRST TEST"), 10, "#9BEFD3", BOLD)
    for i, (n, caption) in enumerate((
        ("7", xlate("rutas incluidas", "included paths")),
        ("4", xlate("contenidos distintos", "distinct items")),
        ("3", xlate("repeticiones exactas", "exact duplicates")),
    )):
        x=LEFT+17+169*i
        label(x, 227, n, 34, "#FFFFFF", BOLD, 68)
        label(x, 247, caption, 12.5, "#DAF1EB", PLAIN, 150)
        if i<2:
            box(x+149, 202, .75, 43, "#4D656D")
    box(LEFT+17, 264, BODY-34, .6, "#4D656D")
    label(LEFT+17, 292, xlate("La exportación completa debe conservar los siete archivos.",
                             "A full export must preserve all seven files."), 14, "#FFD485", BOLD, BODY-34)
    for i,(tag,title,body) in enumerate((
        ("FLATPAK", xlate("Instalar en tu cuenta", "Install for your account"),
         xlate("Un archivo con la IA. Solo las carpetas autorizadas. Para Linux x86_64 con Flatpak. Sigue la página 2.",
               "One file includes the AI. Only explicitly granted folders. For x86_64 Linux with Flatpak. See page 9.")),
        ("PORTABLE", xlate("Extraer y abrir", "Extract and open"),
         xlate("Sin instalación. Elige carpetas locales independientes. En Arch Linux x86_64 empieza en la página 3.",
               "No installation. Choose separate local folders. For x86_64 Arch Linux, start on page 10.")))):
        x=LEFT+i*(BODY+14)/2
        w=(BODY-14)/2
        box(x, 332, w, 147, MIST if not i else "#EBF1F4", 8)
        label(x+14, 356, tag, 10.2, TEAL, BOLD, w-28)
        label(x+14, 383, title, 17.5, INK, BOLD, w-28)
        para(x+14, 406, body, w-28, 4, 11.6, 15.3)
    steps(518,[
        (xlate("Usa solo la muestra desechable", "Use the disposable sample only"),
         xlate("La muestra es opcional y va aparte. Para el ensayo usa Muestra-PenguinFrameSorter.tar.zst. Evita carpetas compartidas o sincronizadas.",
               "The optional sample is distributed separately. For this trial use Muestra-PenguinFrameSorter.tar.zst. Avoid shared or synced folders.")),
        (xlate("Verifica antes de abrir o instalar", "Check before opening or installing"),
         xlate("Lee SEGURIDAD.md y AVISOS.md. Coteja SHA-256 con una referencia de confianza. Una suma suministrada junto al archivo no prueba por sí sola quién lo publicó.",
               "Read SAFETY.md and AVISOS.md. Compare SHA-256 with a trusted reference. A checksum delivered with a file cannot by itself establish the publisher.")),
        (xlate("Confirma el aislamiento", "Confirm isolation"),
         xlate("Comprueba el bloqueo de red y los motores en la ventana. Si falta una protección, detente. Nunca desactives la seguridad del sistema para continuar.",
               "Check the network block and engine status in the window. Stop if a protection is missing. Never weaken the system's security settings to continue."))])
    note(711, xlate("Proyecto de CyberDi3go en desarrollo", "A CyberDi3go project in development"),
         xlate("Código propio creado íntegramente por IA. Sin firma de un editor de confianza ni auditoría independiente. Si las necesitas, revisa solo los textos. Sin garantía en la medida permitida por la ley.",
               "Original code written entirely by AI. No trusted publisher signature or independent audit. If required, inspect the text only. No warranty to the extent allowed by law."),True)
    c.showPage()


def flatpak():
    page(2, "FLATPAK", xlate("Un archivo para Linux", "One file for Linux"),
         xlate("Requiere Flatpak, X11 o Xwayland local, Landlock ABI 5+ y Freedesktop 26.08.",
               "Requires Flatpak, local X11 or Xwayland, Landlock ABI 5+ and Freedesktop 26.08."))
    label(LEFT, 172, xlate("Instalar sin red con la plataforma ya disponible", "Install offline with the platform already present"),
          14, TEAL, BOLD)
    para(LEFT, 192, xlate("En la carpeta de descarga, comprueba la plataforma. Si falta, consulta FLATPAK.md. Instala el archivo verificado y revisa los permisos. Solo se espera X11.",
                         "In the download folder, check for the platform. If missing, see FLATPAK.md. Install the verified file and check permissions. Expect only X11."), BODY, 2)
    box(LEFT, 226, BODY, 84, INK, 7)
    for i,cmd in enumerate([
        "flatpak info --user org.freedesktop.Platform/x86_64/26.08",
        "flatpak install --user --bundle --no-related --no-deps ./PenguinFrameSorter-1.0-dev-x86_64.flatpak",
        "flatpak info --user --show-permissions local.pfsorter.PenguinFrameSorter//1.0-dev",
    ]):
        label(LEFT+13, 249+i*22, cmd, 10.2, "#ECFFFC", PLAIN, BODY-26)
    label(LEFT, 342, xlate("Autorizar solo la muestra en este inicio", "Grant access just to the sample for this run"),
          14, TEAL, BOLD)
    para(LEFT, 363, xlate("Extrae la muestra en tu carpeta personal. Crea Catalogos y Copias vacías dentro de Prueba PenguinFrameSorter. Sin permisos previos, inicia así. El origen va en lectura.",
                         "Extract the sample into your home folder. Create empty Catalogos and Copias folders under Prueba PenguinFrameSorter. Start without prior grants. The source is read-only."), BODY, 2)
    box(LEFT, 397, BODY, 92, MIST, 7)
    for i,cmd in enumerate([
        "flatpak run --user \\",
        "  '--filesystem=~/Prueba PenguinFrameSorter/1 Recuento/origen:ro' \\",
        "  '--filesystem=~/Prueba PenguinFrameSorter/Catalogos' \\",
        "  '--filesystem=~/Prueba PenguinFrameSorter/Copias' \\",
        "  local.pfsorter.PenguinFrameSorter//1.0-dev",
    ]):
        label(LEFT+14, 414+i*15, cmd, 10.7, INK, PLAIN, BODY-28)
    steps(522,[
        (xlate("Comprueba el origen y el catálogo", "Check the source and catalog"),
         xlate("Verifica Flatpak, Sin red y Landlock. Revisa origen y catálogo. Deja Solo en memoria desactivado. Confirma la muestra y pulsa Revisar carpetas.",
               "Select English. Check Flatpak, offline status, Landlock, source and catalog. Leave Memory only off. Confirm the sample and click Review folders.")),
        (xlate("Excluye Lote y Reserva", "Exclude Lote and Reserva"),
         xlate("Mantén Lote adicional. Pulsa Iniciar para toda la selección. Comprueba el recuento de la página 1. Los fallos de análisis deben aparecer protegidos.",
               "Keep Lote adicional. Start the entire selection. Check the counts on page 8. Items that could not be analyzed must remain protected.")),
        (xlate("Simula antes de copiar", "Preview before copying"),
         xlate("Comprueba el destino Copias. Para esta muestra incluye la rama privada. Simula, revisa el árbol y confirma por separado. Espera 7 medios verificados y 0 pendientes.",
               "Check the Copias destination. Include private items for this sample. Preview, check the tree and confirm separately. Expect 7 verified media files and 0 pending."))])
    note(711,xlate("Las copias conservan la información privada", "Copies retain private data"),
         xlate("Las copias quedan sin cifrar. Revisa los atributos en Informes. FLATPAK.md explica cómo desinstalar y conservar datos. Portable en las páginas 3 a 6. Búsqueda en la 7.",
               "Output is unencrypted. Check attribute differences in Reports. See FLATPAK.md for removal while keeping data. Portable on pages 10 to 13. Search on page 14."),True)
    c.showPage()


def search():
    flow(5, (xlate("BÚSQUEDA LOCAL", "LOCAL SEARCH"),
             xlate("Encuentra fotos y vídeos", "Find photos and videos"),
             xlate("Prueba otro tema sin crear un catálogo ni exportar nada. El índice solo vive en esta sesión.",
                   "Try a topic without a catalog or an export. The search index lasts for this session only.")),
         "buscar-muestras",
         xlate("Ejemplo sintético con «Incluir parecidos débiles». Los dos vídeos muestran por qué conviene revisar.",
               "Synthetic example with “Include weak matches” on. The two videos show why a review matters."),
         [(xlate("Elige el origen y tu tema", "Choose a folder and a topic"),
           xlate("Abre Buscar con IA, elige el origen de la primera prueba y escribe «montañas al atardecer». Revisa las exclusiones antes de empezar. En Flatpak, usa Originales.",
                 "Open AI search, select the first sample’s source and type “mountains at sunset”. Check exclusions before starting. Use Originales with Flatpak.")),
          (xlate("Excluye las dos carpetas de la prueba", "Exclude both test folders"),
           xlate("Marca Lote y Reserva. Deja incluida Lote adicional. Pulsa Buscar y confirma. Espera cinco fotos y dos vídeos analizados. El filtro puede mostrar menos resultados.",
                 "Select Lote and Reserva. Leave Lote adicional included. Click Search and confirm. Expect five photos and two videos analyzed. The filter may show fewer matches.")),
          (xlate("Abre una vista o cambia la consulta", "Review one item or change your search"),
           xlate("Pulsa una tarjeta para ver la muestra y su ruta. Prueba «vídeos de círculos de colores». Editar exclusiones descarta el orden anterior. Cerrar búsqueda vacía la sesión.",
                 "Select a card to see the sample and relative path. Try “videos of colorful circles”. Edit exclusions discards the previous ranking. Close search clears the session."))],
         (xlate("Qué esperar de la IA", "What to expect from AI search"),
          xlate("CLIP ordena por parecido. Puede equivocarse u omitir escenas breves. Si hay intercambio de memoria a disco, la búsqueda directa se bloquea por privacidad. Consulta BUSCAR.md.",
                "CLIP ranks visual similarity. It can miss short scenes and include unrelated items. For privacy, disk-backed swap prevents direct search. See BUSCAR.md."), True))


def spanish():
    flow(1, ("PORTABLE", "Prueba Penguin Frame Sorter",
             "Prueba el organizador con la muestra descargada por separado. Deja tu archivo personal aparte."),
         "portada", "Inicio en español. Cambia el idioma y el tema en la esquina inferior izquierda antes de abrir un catálogo.",
         [("Revisa la procedencia",
           "Lee SEGURIDAD.md y AVISOS.md. Comprueba el SHA-256 del paquete y de la muestra con una referencia de confianza. Una suma por sí sola no acredita al autor."),
          ("Separa las carpetas",
           "Extrae el programa y la muestra por separado en un disco local privado, sin sincronización. Necesitas Linux x86_64, glibc 2.39 o posterior y una sesión local X11 o Xwayland."),
          ("Usa tu cuenta habitual",
           "En PenguinFrameSorter 1.0-dev, haz doble clic en PenguinFrameSorter. Comprueba el indicador Red bloqueada. Si el aislamiento falla, detente. Deja activas las protecciones del sistema.")],
         ("Versión independiente en pruebas",
          "Faltan una firma de confianza y una auditoría independiente. Si las necesitas antes de ejecutar el programa, consulta únicamente el paquete de revisión de texto.", True))

    flow(2, ("1 RECUENTO", "Comprueba los duplicados",
             "Busca siete rutas de medios y cuatro contenidos distintos en la primera muestra."),
         "exclusiones-ram", "Selección en memoria. Excluye Lote y Reserva. Mantén incluida Lote adicional.",
         [("Elige 1 Recuento/origen y marca Solo en memoria",
           "Este modo descarta la sesión al salir y desactiva la exportación. Si no está disponible, detente o inicia la prueba con un catálogo guardado como se explica en la página 5."),
          ("Excluye dos carpetas",
           "Confirma que usas la muestra desechable y pulsa Revisar carpetas. Con Ctrl elige Lote y Reserva. Pulsa Excluir selección y comprueba las dos raíces excluidas."),
          ("Elige Toda la selección y pulsa Iniciar",
           "Repasa la confirmación. Deben aparecer 7 rutas, 4 contenidos distintos y 3 copias adicionales. La foto editada cuenta por separado. El documento se omite.")],
         ("Qué significa una coincidencia",
          "Repetidas exige igualdad de tamaño, SHA-256 y bytes. Una foto parecida puede ser una versión distinta. Si el recuento no cuadra, revisa el origen, las exclusiones y las incidencias."))

    flow(3, ("2 GALERÍA", "Revisa las sugerencias",
             "Con la segunda muestra puedes comparar versiones, corregir etiquetas y probar las copias."),
         "biblioteca", "Biblioteca agrupa los contenidos idénticos. Abre Todas las rutas para ver cada una de las copias.",
         [("Abre otra sesión con un catálogo guardado",
           "En 2 Galería elige origen y catalogo por separado. Deja Solo en memoria sin marcar. Si eliges contraseña, guárdala. No se puede recuperar."),
          ("Repite las exclusiones y el análisis completo",
           "Espera 28 rutas de medios, 26 contenidos, 2 copias adicionales y 2 auxiliares. Elige un tema y Por confirmar para revisar solo sus dudas. Usa Ctrl o Mayús para corregir lotes."),
          ("Comprueba la privacidad antes de abrir una vista",
           "Un candado oculta el contenido. Revisa en privado. Si eliges un tema, el visor puede abrir el vídeo en una muestra que lo sugiera. Los detectores pueden equivocarse.")],
         ("Las decisiones se guardan en el catálogo",
          "Conservar o apartar cambia el estado de revisión. Ambas decisiones son reversibles y permiten incluir el archivo en una exportación completa. Las sugerencias pueden fallar."))

    export(("EXPORTACIÓN OPCIONAL", "Verifica cada copia",
            "Continúa en 2 Galería con el catálogo guardado y una carpeta de destino vacía."),
           ("Simulación previa a la escritura.", "Resultado de la muestra.", "Medios y auxiliares verificados."),
           [("Elige Exportar copias y selecciona 2 Galería/copias",
             "Marca Incluir privadas por separado. Deja las carpetas en español. Pulsa Simular y Ver árbol. Comprueba el destino, el espacio y que la carpeta siga vacía."),
            ("Confirma el destino privado solo si estás de acuerdo",
             "Las copias quedan sin cifrar y conservan los metadatos, incluido el GPS si existe. La contraseña solo protege algunos campos del catálogo. Pulsa Crear copias."),
            ("Espera 30 archivos verificados y 0 pendientes",
             "Revisa en Informes el destino y los atributos de cada ruta. Permisos o fechas pueden diferir según el disco. Ante un fallo de integridad, detente y conserva la prueba."),
            ("Cierra y revisa lo que queda",
             "Se conservan el catálogo guardado, las copias, el manifiesto y cualquier provisional interrumpido. El acceso al menú es opcional. Para retirarlo, consulta EMPEZAR.md.")],
           ("Siguiente comprobación",
            "Usa COMPROBAR.md para repetir el ensayo. El escritorio y otros programas pueden dejar rastros propios. Mantén tu archivo personal fuera de esta versión.", True))


def in_english():
    flow(1, ("PORTABLE", "Try Penguin Frame Sorter",
             "Explore the organizer with disposable samples. Keep your personal collection separate."),
         "portada", "The app starts in Spanish and dark mode. Select English at bottom left. This example also uses Light.",
         [("Check the source",
           "Read SAFETY.md and AVISOS.md. Check the SHA-256 hashes of the portable archive and the sample against a trusted reference. A hash alone cannot identify the publisher."),
          ("Keep the folders separate",
           "Extract the app and sample separately on a private, local disk with synchronization off. You need x86_64 Linux, glibc 2.39 or later and a local X11 or Xwayland session."),
          ("Use your regular account",
           "In PenguinFrameSorter 1.0-dev, double-click PenguinFrameSorter. After switching to English, check for Network blocked. If isolation fails, stop. Keep the system's security settings in place.")],
         ("An independent test build",
          "A trusted publisher signature and an independent audit are still pending. If you require them before running the app, use only the text review package.", True))

    flow(2, ("1 RECUENTO", "Count exact duplicates",
             "Check for seven media paths and four distinct items in the first sample."),
         "exclusiones-ram", "Memory only. Exclude Lote and Reserva. Keep Lote adicional in scope.",
         [("Select 1 Recuento/origen and choose Memory only",
           "In this mode, the session ends on exit and exports are disabled. If it is unavailable, stop or try a saved catalog as described on page 12."),
          ("Exclude two folders",
           "Confirm that the sample is disposable and click Review folders. Hold Ctrl to select Lote and Reserva. Choose Exclude selected and check for exactly two excluded roots."),
          ("Choose Entire selection, then Start",
           "Review the confirmation. Expect 7 media paths, 4 distinct items and 3 extra copies. The edited photo counts separately. The text document is skipped.")],
         ("What counts as a match",
          "Duplicates must have the same size, SHA-256 hash and bytes. A similar image can be a different version. If the count is off, check your source, exclusions and reported issues."))

    flow(3, ("2 GALERÍA", "Review the suggestions",
             "Compare versions, correct tags and try an export with the second sample."),
         "biblioteca", "Library groups identical content. Choose All paths to see each of the copies.",
         [("Start a new session with a saved catalog",
           "Choose origen and catalogo separately under 2 Galería. Leave Memory only unchecked. If you choose a password, keep it safe. There is no password recovery."),
          ("Repeat the exclusions and analyze the entire selection",
           "Expect 28 media paths, 26 distinct items, 2 extra copies and 2 sidecars. Select a topic and To confirm to see its pending matches. Use Ctrl or Shift for batches."),
          ("Check who can see your screen",
           "A lock hides protected content. Review in private. When you select a topic, the viewer can start the video at a matching sample. Detection can be wrong.")],
         ("The catalog records your decisions",
          "Keeping an item or setting it aside changes its review status. Both decisions are reversible and allow a full export. Check the suggestions before relying on them."))

    export(("OPTIONAL EXPORT", "Verify every copy",
            "Continue in 2 Galería with your saved catalog and an empty destination folder."),
           ("Preview before writing.", "Sample result.", "Media files and sidecars verified."),
           [("Choose Export copies and select 2 Galería/copias",
             "Select English folder names and Include private copies separately. Click Preview, then View tree. Check the destination and free space. The folder should still be empty."),
            ("Approve the private destination only if appropriate",
             "The copies are unencrypted and retain metadata, including GPS if present. A password only protects selected catalog fields. Click Create copies."),
            ("Expect 30 verified files and 0 pending",
             "Check the destination and attributes of each path in Reports. Permissions or timestamps may differ across filesystems. If an integrity check fails, stop and preserve the test data."),
            ("Close the app and check what remains",
             "A saved catalog, copies, manifest and any interrupted temporary files remain. The menu shortcut is optional. See START.md for removal instructions.")],
           ("Next check",
            "Use VERIFY.md to repeat the test. The desktop and other software may leave their own traces. Keep your personal collection separate from this build.", True))


if __name__ == "__main__":
    os.umask(0o077)
    buf = BytesIO()
    os.environ["SOURCE_DATE_EPOCH"] = "1798588800"
    fonts()
    c = Canvas(buf, pagesize=A4, invariant=1, pageCompression=1, initialFontName=PLAIN)
    c.setTitle("Penguin Frame Sorter 1.0-dev  |  Guía de prueba  /  Trial guide")
    c.setSubject("Linux x86_64  |  ES 1-7  /  EN 8-14")
    c.setAuthor("CyberDi3go")
    c.setCreator("Penguin Frame Sorter - offline guide")
    english = False
    packages()
    flatpak()
    spanish()
    search()
    english = True
    packages()
    flatpak()
    in_english()
    search()
    c.save()
    OUT.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if OUT.parent.resolve() != OUT.parent:
        raise ValueError(OUT.parent)
    data = buf.getvalue()
    if not OUT.exists():
        with OUT.open("xb") as f:
            f.write(data)
    if OUT.is_symlink() or not OUT.is_file() or OUT.read_bytes() != data:
        raise ValueError("Move the previous guide before rebuilding with different captures.")
    print(OUT.name, len(data))
