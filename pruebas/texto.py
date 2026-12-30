"""Prueba K. Las frases existen solo en la RAM del verificador y en los píxeles desechables."""
import sys,os,io,hashlib,subprocess,re,select,signal,time,secrets,contextlib,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from ensayo import Laboratorio,mapa
from caso_b import foto

def palabra():
    return "".join(secrets.choice("BCDFKLMNPRSTUZ" if i%2==0 else "AUE") for i in range(7))

def muestra(i,frase):
    if i==0:
        im=Image.open(io.BytesIO(foto("JPEG"))).convert("RGB")
    else:
        im=Image.new("RGB",(640,400),("#ffffff","#edecea","#272e38","#f4f4eb")[i])
    d=ImageDraw.Draw(im)
    if i==1:
        d.rectangle((54,12,580,382),fill="#ffffff",outline="#9a9080")
        for y in range(215,342,17):
            d.line((101,y,397+y%60,y),fill="#a9acb1",width=2)
    if i==3:
        d.rectangle((0,329,640,400),fill="#298677")
        d.ellipse((391,19,440,68),fill="#ffcc89")
    if i==2:
        for j in range(3):
            d.ellipse((26*j+20,12,26*j+34,26),fill=("#ba7251","#639ab3","#67b99a")[j])
        d.rounded_rectangle((36,60,604,368),15,fill="#eeeeee")
        d.rounded_rectangle((280,282,557,332),9,fill="#96c4b8")
    d.rectangle((71,107,569,198),fill="white")
    font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",37)
    d.text((320,151),frase,"black",font,anchor="mm")
    return im

def legible(im,frase):
    """Selecciona centinelas legibles para probar fugas. No mide la calidad del OCR."""
    import ctypes as c
    p,i,s=c.c_void_p,c.c_int,c.c_char_p
    lib=c.CDLL("libtesseract.so.5")
    def t(k,r,*a):
        f=getattr(lib,"TessBaseAPI"+k)
        f.argtypes=a
        f.restype=r
        return f
    api=t("Create",p)()
    assert api
    try:
        assert t("Init3",i,p,s,s)(api,os.fsencode((Path.cwd()/"modelos")),b"spa")==0
        t("SetPageSegMode",None,p,i)(api,11)
        variable=t("SetVariable",i,p,s,s)
        variable(api,b"debug_file",b"/dev/null")
        variable(api,b"user_defined_dpi",b"180")
        variable(api,b"tessedit_write_images",b"0")
        pix=im.convert("L").tobytes()
        t("SetImage",None,p,p,i,i,i,i)(api,pix,im.width,im.height,1,im.width)
        assert t("Recognize",i,p,p)(api,None)==0
        ptr=t("GetUTF8Text",p,p)(api)
        assert ptr
        b=c.string_at(ptr)
        c.memset(ptr,0,len(b))
        lib.TessDeleteText(c.c_void_p(ptr))
        limpio=b"".join(re.findall(rb"[A-Z]",b.upper()))
        return frase.replace(" ","").encode() in limpio
    finally:
        t("Delete",None,p)(api)

def generar(i):
    for _ in range(25):
        frase=palabra()+" "+palabra()
        im=muestra(i,frase)
        if legible(im,frase):
            comprimida=io.BytesIO()
            im.save(comprimida,"JPEG",quality=99 if i==0 else 86)
            if legible(Image.open(io.BytesIO(comprimida.getvalue())),frase):
                return frase
    raise AssertionError("Centinelas insuficientes")

def crear(l,frases):
    for i,frase in enumerate(frases):
        im=muestra(i,frase)
        if i==3:
            subprocess.run(["ffmpeg","-v","error","-nostdin","-f","rawvideo","-pix_fmt","rgb24","-s","640x400",
                "-r","6","-i","pipe:0","-c:v","libx264","-threads","1","-pix_fmt","yuv420p","-crf","11",
                str(l.fotos/"video.mp4")],input=im.tobytes()*12,check=True,timeout=60)
        else:
            k=("escena.jpg","documento.png","pantalla.png")[i]
            im.save(l.fotos/k,quality=99)
    (l.fotos/"duplicada.png").write_bytes((l.fotos/"documento.png").read_bytes())
    for k in ("inicio","temporales","cache","ejecucion"):
        (l.base/k).mkdir(mode=0o700)
    assert len(set(frases))==4
    return frases

def busqueda(frases):
    muestras=set()
    for f in frases:
        for s in f.split()+[f,f.replace(" ","")]:
            for v in (s,s.lower(),s.title()):
                for cod in ("utf8","utf-16le","utf-16be","utf-32le","utf-32be"):
                    muestras.add(v.encode(cod))
    # Prefiltro solo en RAM. Nunca se vuelca la traza de escrituras.
    hallado=re.compile(b"|".join(map(re.escape,sorted(muestras))))
    marcadores=[b"".join(b"\\x%02x"%z for z in v) for v in muestras]
    def leer(datos,traza=False):
        if traza:
            return sum(d in datos for d in marcadores)
        return int(bool(hallado.search(datos)))
    return leer

def correr(l,modo,frases,memoria=True):
    revisar=busqueda(frases)
    ids=[hashlib.sha256(s.replace(" ","").encode()).hexdigest() for s in frases]
    env={"PFSORTER_QA":"texto_"+modo+"_"+"_".join(ids)+"__"+l.nombre,"HOME":str(l.base/"inicio"),
        "TMPDIR":str(l.base/"temporales"),"XDG_CACHE_HOME":str(l.base/"cache"),"XDG_RUNTIME_DIR":str(l.base/"ejecucion")}
    # En la línea de argumentos no viaja texto de los píxeles. La variante de ensayo
    # compara en memoria con referencias efímeras y emite solo índices de aciertos.
    traza=os.memfd_create("observador-efimero",os.MFD_CLOEXEC)
    args=["/usr/bin/strace","--kill-on-exit","-f","-qq","-s","1048576","-xx",
          "-e","trace=write,writev,pwrite64,pwritev,pwritev2,execve,execveat,openat,creat,rename,renameat2,unlink,connect,bind,listen",
          "-o","/proc/self/fd/"+str(traza),*l.orden]
    p=subprocess.Popen(args,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(traza,),start_new_session=True)
    b=b""
    def disponer():
        nonlocal b
        if modo=="matar":
            limite=time.monotonic()+120
            while b"LISTO_PARA_INTERRUMPIR" not in b:
                if time.monotonic()>limite or not select.select([p.stderr],[],[],80)[0]:
                    raise TimeoutError()
                r=os.read(p.stderr.fileno(),4096)
                if not r:
                    raise RuntimeError("No se alcanzó el punto de interrupción")
                b+=r
            os.killpg(p.pid,signal.SIGKILL)
        stdout,stderr=p.communicate(timeout=320)
        b+=stderr
        return stdout
    try:
        stdout=disponer()
        rastreo=os.pread(traza,os.fstat(traza).st_size,0)
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()
        os.close(traza)
    n=set(int(x) for x in re.findall(rb"LECTURA ([0-3])\n",b))
    errores=revisar(b)+revisar(stdout)+revisar(rastreo,True)
    correctos=0
    # La instrumentación externa también debe dejar intacto el atime de las carpetas.
    inventario=mapa(l.base)
    assert not any(Path(k).name.startswith("core") for k in inventario)
    for k in inventario:
        z=l.base/k
        errores+=revisar(os.fsencode(z.name))
        if z.is_file():
            with os.fdopen(os.open(z,os.O_NOFOLLOW|os.O_NOATIME|os.O_RDONLY),"rb") as f:
                errores+=revisar(f.read())
            correctos+=1
    normal=modo not in ("matar","cancelar")
    objetivo=0 if modo=="apagado" else 4 if normal and modo!="reinicio" else 1
    proteccion=b"NEUTROS_OK" in b
    validas=rastreo.count(b"pwrite64(")
    print("K",modo,"frases reconocidas",len(n),"hallazgos persistentes",errores,"archivos inspeccionados",
          correctos,"escrituras SQLite observadas",validas,"marcadores neutros",proteccion,flush=True)
    assert validas>0 and errores==0 and b"connect(" not in rastreo and b"bind(" not in rastreo
    assert (modo=="matar" and p.returncode==-signal.SIGKILL) or (p.returncode==0 and b"ENSAYO_OK" in b)
    assert proteccion
    assert len(n)>=objetivo and (modo!="apagado" or not n)
    assert not any(list((l.base/k).iterdir()) for k in ("inicio","temporales","cache","ejecucion"))
    return n

def run(lanzador,diario=None):
    assert not any(x.strip() and "/dev/zram" not in x for x in Path("/proc/swaps").read_text().splitlines()[1:])
    os.environ["OMP_THREAD_LIMIT"]="1"
    frases=[generar(i) for i in range(4)]
    print("K · 4 centinelas legibles en el control en memoria.",flush=True)
    for modo in ("exito","erroneo","fallo","cancelar","matar","apagado"):
        with Laboratorio(lanzador) as l:
            f=crear(l,frases)
            antes=mapa(l.fotos)
            n=correr(l,modo,f)
            if diario:
                diario(modo,f)
            assert antes==mapa(l.fotos)
            if modo=="matar":
                n|=correr(l,"reinicio",f)
                if diario:
                    diario("reinicio",f)
                assert antes==mapa(l.fotos) and len(n)==4
            assert not list(l.trabajo.rglob("*-journal"))
    if diario:
        print("K · 0 coincidencias en las superficies del laboratorio, incluidos journald y syslog.",flush=True)
    else:
        print("K · 0 coincidencias. El ensayo del diario se ejecuta por separado con diario.py.",flush=True)
if __name__=="__main__":
    run(sys.argv[1])
