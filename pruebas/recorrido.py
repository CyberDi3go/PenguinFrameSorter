"""Manejo de entradas sobre el servidor X desechable del ensayo en Arch, sin hooks de QA."""
import ctypes as C
import os,re,subprocess,time
from pathlib import Path
from PIL import Image
from caso_b import datos

class Pantalla:
    def __init__(self,env,vid,lugar):
        u=str(os.getuid())
        if (u=="0" or os.getpid()!=1 or Path("/proc/self/uid_map").read_text().split()!=[u,u,"1"] or
            not re.fullmatch(r"/dev/shm/pfsorter-x11-[a-zA-Z0-9_]+/\.Xauthority",env["XAUTHORITY"]) or
            not re.fullmatch(r":[3-6]\d\d",env["DISPLAY"]) or not os.path.ismount("/dev/shm")
            or not os.path.ismount("/tmp") or not Path(env["XAUTHORITY"]).is_file()):
            raise RuntimeError("Utiliza únicamente el entorno de Arch de laboratorio")
        self.env=env
        self.lugar=lugar
        self.x=C.CDLL("libX11.so.6")
        self.t=C.CDLL("libXtst.so.6")
        self.x.XOpenDisplay.restype=C.c_void_p
        old=dict(os.environ)
        os.environ.update(env)
        try:
            self.d=C.c_void_p(self.x.XOpenDisplay(env["DISPLAY"].encode()))
            if not self.d.value:
                raise RuntimeError("Pantalla ficticia no disponible")
        finally:
            os.environ.clear()
            os.environ.update(old)
        self.vid=vid
        self.ventana()
    def ventana(self,nombre=None,timeout=30):
        t=time.monotonic()
        anterior=getattr(self,"v",None)
        if nombre is None and anterior and int(anterior,16)!=self.vid:
            # La ventana principal permanece visible detrás de un diálogo modal.
            # Esperar su retirada antes de cambiar el foco o enviar más teclas.
            while True:
                q=subprocess.run(["xwininfo","-id",anterior],env=self.env,
                                 stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=5)
                if q.returncode or b"Map State: IsViewable" not in q.stdout:
                    break
                if time.monotonic()-t>timeout:
                    raise AssertionError("El diálogo anterior sigue ocupando el foco")
                time.sleep(.15)
        # XWayland puede publicar una ventana provisional antes del diseño final.
        estable=None
        while True:
            visible=None
            tree=subprocess.check_output(["xwininfo","-root","-tree"],env=self.env).decode()
            for v,tit,w,h,x,y in re.findall(r'(0x[0-9a-f]+) "([^"]+)"[^\n]*?\s(\d+)x(\d+)[+-]\d+[+-]\d+\s+([+-]\d+)([+-]\d+)',tree):
                if (int(v,16)==self.vid if nombre is None else tit==nombre) and int(w)>100:
                    r=subprocess.run(["xwininfo","-id",v],env=self.env,
                                     stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=5)
                    if r.returncode or b"Map State: IsViewable" not in r.stdout:
                        continue
                    if nombre=="Penguin Frame Sorter  ·  Exportar copias" and (int(w)<450 or int(h)<350):
                        continue
                    visible=(v,tit,w,h,x,y)
                    if estable==visible:
                        self.x.XSetInputFocus(self.d,int(v,16),2,0)
                        self.x.XSync(self.d,0)
                        self.a,self.b,self.w,self.h,self.v=int(x),int(y),int(w),int(h),v
                        return
            estable=visible
            if time.monotonic()-t>timeout:
                self.grabar("error",raiz=True)
                print(tree[-800:])
                raise AssertionError("Falta diálogo "+str(nombre))
            time.sleep(.15)
    def grabar(self,s,raiz=False):
        time.sleep(.2)
        p=self.lugar/("arch-"+s+".png")
        subprocess.run(["import","-window","root" if raiz else self.v,str(p)],env=self.env,check=True)
        return p
    def pagina_preparada(self,archivo,carpetas=False):
        # Observar el estado final de Qt a través de X11, sin instrumentar el producto.
        inicio=time.monotonic()
        while True:
            ruta=self.grabar(archivo)
            with Image.open(ruta) as f:
                im=f.convert("RGB")
                assert im.size==(1340,855)
                r,g,b=im.getpixel((1307,806))
                arbol=im.getpixel((800,110))==(17,23,28)
                if r<170 and g>180 and b>150 and arbol==carpetas:
                    return
            if time.monotonic()-inicio>30:
                raise AssertionError("Falta la pantalla preparada para continuar · "+archivo)
            time.sleep(.35)
    def pulsar(self,x,y):
        if x<0:x+=self.w
        if y<0:y+=self.h
        assert 0<=x<self.w and 0<=y<self.h
        assert self.t.XTestFakeMotionEvent(self.d,0,x+self.a,y+self.b,0)
        for k in (1,0):
            assert self.t.XTestFakeButtonEvent(self.d,1,k,5)
        self.x.XSync(self.d,0)
        time.sleep(.12)
    def tecla(self,c,accion=(1,0)):
        k=self.x.XKeysymToKeycode(self.d,ord(c) if len(c)==1 else self.x.XStringToKeysym(c.encode()))
        assert k
        for a in accion:
            assert self.t.XTestFakeKeyEvent(self.d,k,a,3)
        self.x.XSync(self.d,0)
    def editar(self,x,y,cadena):
        assert re.fullmatch("/datos/[a-z]+",cadena)
        self.pulsar(x,y)
        self.tecla("Control_L",[1])
        self.tecla("a")
        self.tecla("Control_L",[0])
        for c in cadena:
            self.tecla(c)
    def cierre(self):
        self.x.XCloseDisplay(self.d)

    def marcador(self):
        # Solo en el servidor sintético privado. Guardamos el dueño, nunca
        # solicitamos los datos de las selecciones ni copiamos texto en ellas.
        self.x.XDefaultRootWindow.restype=C.c_ulong
        self.x.XCreateSimpleWindow.restype=C.c_ulong
        self.x.XGetSelectionOwner.restype=C.c_ulong
        self.x.XInternAtom.restype=C.c_ulong
        root=self.x.XDefaultRootWindow(self.d)
        self.testigo=self.x.XCreateSimpleWindow(self.d,C.c_ulong(root),0,0,1,1,0,0,0)
        assert self.testigo
        self.atomos=[self.x.XInternAtom(self.d,k,0) for k in (b"PRIMARY",b"CLIPBOARD")]
        for a in self.atomos:
            self.x.XSetSelectionOwner(self.d,C.c_ulong(a),C.c_ulong(self.testigo),0)
        self.propiedad()
    def propiedad(self):
        self.x.XSync(self.d,0)
        assert all(self.x.XGetSelectionOwner(self.d,C.c_ulong(a))==self.testigo for a in self.atomos)
    def comprobar_campo(self):
        self.pulsar(406,371)
        for modificador,tecla in (("Control_L","a"),("Control_L","c"),("Control_L","Insert"),
                       (None,"End"),("Shift_L","Left"),("Shift_L","Home"),("Shift_L","End")):
            if modificador:
                self.tecla(modificador,[1])
            self.tecla(tecla)
            if modificador:
                self.tecla(modificador,[0])
            time.sleep(.18)
            self.propiedad()
        assert self.t.XTestFakeMotionEvent(self.d,0,self.a+278,self.b+371,0)
        assert self.t.XTestFakeButtonEvent(self.d,1,1,5)
        assert self.t.XTestFakeMotionEvent(self.d,0,self.a+412,self.b+371,35)
        assert self.t.XTestFakeButtonEvent(self.d,1,0,15)
        self.x.XSync(self.d,0)
        time.sleep(.3)
        self.propiedad()
        print("Sin cambios de titular en PRIMARY ni CLIPBOARD al seleccionar por teclado, arrastrar o intentar copiar.",flush=True)

def navegar(env,vid,raiz,lugar,memoria=False,*,plano=False):
    assert not (memoria and plano)
    p=Pantalla(env,vid,lugar)
    try:
        if memoria:
            p.marcador()
        # Las tres ubicaciones de Flatpak ya están propuestas por el programa.
        if not plano:
            # Se prueba el selector local y la escritura directa de la otra ruta.
            p.pulsar(779,371)
            p.ventana("Penguin Frame Sorter  ·  Elegir carpeta de origen")
            p.editar(212,76,"/datos/origen")
            p.pulsar(-55,76)
            p.grabar("selector")
            p.pulsar(-66,-41)
            p.ventana()
            if memoria:
                p.comprobar_campo()
                p.pulsar(704,435)
            else:
                p.editar(393,469,"/datos/catalogo")
        p.pulsar(250,-41)
        p.pagina_preparada("ram" if memoria else "ubicaciones")
        p.pulsar(-80,-41)
        p.pagina_preparada("carpetas",carpetas=True)
        p.pulsar(375,295)
        p.tecla("Control_L",[1])
        p.pulsar(376,358)
        p.tecla("Control_L",[0])
        p.pulsar(330,-264)
        p.grabar("seleccion")
        p.pulsar(-80,-41)
        p.ventana("Penguin Frame Sorter")
        p.grabar("analizar")
        p.pulsar(-61,-42)
        p.ventana()
        t=time.monotonic()
        while True:
            portada=p.grabar("biblioteca-ram" if memoria else "biblioteca")
            with Image.open(portada) as im:
                r,g,b=im.convert("RGB").getpixel((p.w-25,24))
                if memoria and im.convert("RGB").getpixel((184,179))==(22,54,47):
                    break
                if g>180 and r<160 and b>150:
                    assert not memoria
                    break
            if time.monotonic()-t>240:
                p.grabar("error",raiz=True)
                raise AssertionError("No concluyó el análisis desde la pantalla ficticia")
            time.sleep(1.7)
        print("Análisis por interfaz finalizado",flush=True)
        if plano:
            guardar_resumen(p,raiz)
        if memoria:
            p.propiedad()
            p.pulsar(115,218)
            limite=time.monotonic()+18
            while True:
                with Image.open(p.grabar("repetidas-ram")) as vista:
                    rgb=vista.convert("RGB")
                    if rgb.getpixel((184,218))==(22,54,47) and rgb.getpixel((184,179))!=(22,54,47):
                        print("Vista de Repetidas activa en memoria",flush=True)
                        break
                assert time.monotonic()<limite,"No cambió el filtro de repetidas"
                time.sleep(.25)
            p.propiedad()
            return
        p.pulsar(-87,27)
        p.ventana("Penguin Frame Sorter  ·  Exportar copias")
        p.grabar("copias")
        if not plano:
            p.editar(157,152,"/datos/copias")
        p.pulsar(33,278)
        p.grabar("destino")
        p.pulsar(-62,-42)
        p.ventana("Confirmación de copias",timeout=45)
        p.grabar("simulacion")
        assert not list((raiz/("Copias" if plano else "datos/copias")).iterdir())
        p.pulsar(31,-85)
        p.pulsar(-71,-42)
        p.ventana("Penguin Frame Sorter",timeout=100)
        p.grabar("resultado")
        p.pulsar(-65,-42)
        p.ventana()
    finally:
        p.cierre()

def guardar_resumen(p,raiz):
    # The preview must not write. One explicit save creates one private file.
    salida=raiz/"Catalogos/Informes PenguinFrameSorter"
    assert not salida.exists()
    p.tecla("Control_L",[1])
    p.tecla("i")
    p.tecla("Control_L",[0])
    p.ventana("Resumen local")
    p.grabar("resumen")
    assert not salida.exists()
    p.pulsar(-71,-38)
    p.ventana("Penguin Frame Sorter")
    p.pulsar(-65,-42)
    p.ventana()
    archivo,=salida.iterdir()
    assert archivo.name=="PenguinFrameSorter-001.txt" and archivo.lstat().st_mode&0o777==0o600
    s=archivo.read_text("utf-8")
    assert s.startswith("Penguin Frame Sorter 2.0  /  Resumen local\n") and len(s)<4096
    assert "Medios encontrados · 5–9" in s and str(raiz) not in s
    assert not re.search(r"[0-9a-f]{24}|\.[a-zA-Z]{2,5}\b",s)
    print("Resumen voluntario · vista previa sin escritura y un archivo 0600 sin rutas ni nombres.",flush=True)

def buscar_en_arch(env,vid,lugar,*,plano=False):
    """Drive the shipped binary on a virtual display. Only synthetic case B.
    With plano the installed Flatpak already proposes its single :ro grant.
    """
    from PIL import ImageOps
    import io
    p=Pantalla(env,vid,lugar)
    def palabra(x,y,valor):
        assert valor in ("playa","perro")
        p.pulsar(x,y)
        p.tecla("Control_L",[1])
        p.tecla("a")
        p.tecla("Control_L",[0])
        for c in valor:
            p.tecla(c)
    def leer(im,rect,cifras=False):
        # The external verifier reads only public, synthetic UI controls.
        # Never pass file names or the desktop to OCR. Do not log its output.
        q=ImageOps.invert(im.crop(rect).convert("L"))
        buf=io.BytesIO()
        q.resize((q.width*3,q.height*3)).save(buf,format="PNG")
        opciones=["-c","tessedit_char_whitelist=0123456789"] if cifras else []
        return subprocess.check_output(["/usr/bin/tesseract","stdin","stdout","-l","eng","--psm","7",*opciones],
            input=buf.getvalue(),timeout=30,stderr=subprocess.DEVNULL,
            env={"OMP_THREAD_LIMIT":"1","HOME":"/inexistente","LC_ALL":"C.UTF-8"}).decode().lower().strip()
    def estado(n,lista):
        limite=time.monotonic()+(300 if n==1 and not lista else 90)
        while time.monotonic()<limite:
            with Image.open(p.grabar(f"busqueda-{n}")) as anterior:
                im=anterior.convert("RGB")
            assert im.size==(1340,855)
            # All seven candidates stay masked, including weak matches.
            if lista:
                cajas=[im.getpixel((x,y)) for x in (259,532,804,1078) for y in (263,530)]
                if cajas.count((37,49,58))!=7:
                    time.sleep(.65)
                    continue
            if "finalizado" in leer(im,(232,176,535,210)):
                assert leer(im,(232,176,535,210),True)=="52"
                if lista:
                    assert leer(im,(232,772,319,813),True)=="177"
                    assert ("playa" if n==1 else "perro") in leer(im,(241,130,378,165))
                    p.propiedad()
                    print("Tema",n,"· estado finalizado · 5 fotos y 2 vídeos · 7 tarjetas ocultas",flush=True)
                return
            time.sleep(2.5)
        raise TimeoutError("No concluyó la búsqueda del caso B en la pantalla de pruebas")
    try:
        p.marcador()
        p.pulsar(115,139)
        palabra(364,343,"playa")
        if not plano:
            p.editar(368,480,"/datos/origen")
        p.pulsar(250,-41)
        p.pagina_preparada("busqueda-origen")
        p.pulsar(-80,-41)
        p.pagina_preparada("busqueda-carpetas",carpetas=True)
        p.pulsar(375,295)
        p.tecla("Control_L",[1])
        p.pulsar(376,358)
        p.tecla("Control_L",[0])
        # The search tree has a different button height from the library.
        # Check both the highlighted rows and the effective check marks.
        for x,rgb,nombre in ((800,(35,80,70),"seleccion"),(309,(118,223,188),"exclusiones")):
            if nombre=="exclusiones":
                p.pulsar(330,548)
            limite=time.monotonic()+26
            while time.monotonic()<limite:
                with Image.open(p.grabar("busqueda-"+nombre)) as vista:
                    im=vista.convert("RGB")
                if [im.getpixel((x,y))==rgb for y in (296,328,360)]==[True,False,True]:
                    break
                time.sleep(.4)
            else:
                raise TimeoutError("Perfil de búsqueda no confirmado en pantalla")
        p.pulsar(-80,-41)
        p.ventana("Penguin Frame Sorter")
        p.grabar("busqueda-confirmar")
        p.pulsar(-61,-42)
        p.ventana()
        print("Búsqueda en origen de solo lectura con dos exclusiones",flush=True)
        estado(1,False)
        p.pulsar(1030,195)
        estado(1,True)
        palabra(343,148,"perro")
        p.pulsar(-65,148)
        estado(2,True)
        print("Consulta cambiada en la misma sesión, sin tomar PRIMARY ni CLIPBOARD",flush=True)
    finally:
        p.cierre()


def aceptar_salida(env,vid,lugar):
    p=Pantalla(env,vid,lugar)
    try:
        p.ventana("Penguin Frame Sorter",timeout=30)
        p.grabar("cerrar-ram")
        p.pulsar(-60,-40)
    finally:
        p.cierre()

def comprobar(base,*,plano=False):
    copias=base/("Copias" if plano else "copias")
    catalogo=base/("Catalogos" if plano else "catalogo")
    origen=base/("Originales" if plano else "origen")
    salidas=[p for p in copias.rglob("*") if p.is_file() and p.suffix!=".jsonl"]
    assert len(salidas)==7 and sum("Repetidas apartadas" in p.parts for p in salidas)==3
    assert all("Privadas" in p.parts for p in salidas if p.suffix==".mov")
    assert not any("No se pudo analizar" in p.parts or "Sin analizar" in p.parts for p in salidas)
    assert len(list(copias.rglob("*.jsonl")))==1
    assert (catalogo/"Catalogo PenguinFrameSorter/memoria.sqlite").is_file()
    def huellas(archivos):
        return sorted((p.name,datos(p)[-1],datos(p)[3]) for p in archivos)
    incluidos=[p for p in origen.rglob("*") if p.is_file() and p.suffix!=".txt" and "Lote" not in p.parts]
    assert huellas(incluidos)==huellas(salidas)
    print("B mediante X11 · 7/7 medios con nombre, SHA-256 y mtime correctos, 4 principales y 3 repetidas.")
    print("Cero copias en ramas sin analizar o con fallo visual.")

def menu_usuario(env,vid,raiz,lugar):
    p=Pantalla(env,vid,lugar)
    acceso=raiz/"home/prueba/.local/share/applications/org.pfsorter.Organizador.desktop"
    assert (raiz/"Aplicación de prueba/PenguinFrameSorter").is_file() and not acceso.exists()
    def opciones():
        p.ventana("Opciones de Penguin Frame Sorter")
        time.sleep(.5)
    try:
        p.pulsar(88,-79)
        opciones()
        p.grabar("opciones")
        for paso in ("cancelar","crear","quitar"):
            p.pulsar(-115 if paso=="quitar" else 115,-150)
            p.ventana("Penguin Frame Sorter")
            p.grabar("menu-"+paso)
            assert acceso.exists()==(paso=="quitar")
            if paso=="cancelar":
                p.tecla("Escape")
                opciones()
                assert not list(acceso.parent.iterdir())
                print("Cancelado el alta antes de confirmar. Sin cambios en el menú.",flush=True)
                continue
            p.pulsar(-60,-42)
            limite=time.monotonic()+35
            while acceso.exists()!=(paso=="crear"):
                assert time.monotonic()<limite,"El menú no llegó al estado esperado"
                time.sleep(.25)
            p.ventana("Penguin Frame Sorter")
            if paso=="crear":
                assert list(acceso.parent.iterdir())==[acceso] and not acceso.is_symlink()
                assert acceso.stat().st_mode&0o777==0o600 and acceso.stat().st_nlink==1
                assert 'Exec="/Aplicación de prueba/PenguinFrameSorter"' in acceso.read_text().splitlines()
                icono="/Aplicación de prueba/nucleo/PenguinFrameSorter.svg"
                assert ("Icon="+icono) in acceso.read_text().splitlines()
                arte=(raiz/icono[1:]).read_text("ascii")
                assert arte.count("<path ")==9 and "href" not in arte and "<script" not in arte
                print("Icono vectorial integrado. Nueve trazados, sin referencias externas.",flush=True)
                r=subprocess.run(["/usr/bin/desktop-file-validate",acceso],
                    env={"HOME":env["HOME"],"LANG":"C.UTF-8"},capture_output=True,timeout=10)
                assert r.returncode==0,r.stdout[:220]
                print("Acceso único 0600 para ruta con espacios. desktop-file-validate · válido",flush=True)
            p.pulsar(-60,-42)
            opciones()
        assert not list(acceso.parent.iterdir())
        print("Retirada confirmada. Accesos de menú restantes · 0",flush=True)
        p.pulsar(-55,-42)
        p.ventana()
    finally:
        p.cierre()
