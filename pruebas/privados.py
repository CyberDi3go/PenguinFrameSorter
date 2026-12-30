"""Comprobación funcional de protección en carteles ficticios legibles.
No se registran frases, nombres de archivo, retratos ni resultados por elemento.
"""
import ast,os,sys,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
from ensayo import Laboratorio,mapa
from arte import fuente,escena
from texto import palabra,busqueda

# Títulos de categoría genéricos, sin identificadores ni credenciales reales.
TEMAS=("DNI identidad","NIE identidad","Pasaporte","Permiso de conducir",
       "Tarjeta bancaria","Cuenta IBAN","Transferencia","Justificante banco",
       "Informe médico","Receta","Historia clínica","Contrato","Nómina","Impuestos",
       "Factura personal","Firma","Domicilio","Contraseña","Código de autenticación",
       "Clave de recuperación","Banca","Mensajes privados","Confidencial","Paciente")

TOPICS=("Driving licence","Identity card","Date of birth","Passport details",
        "Credit card","Debit card","Bank statement","Routing number","Insurance",
        "Health record","Medical history","Prescription","Patient record","Diagnosis",
        "Employment contract","Payroll","Invoice","Tax return","Signature","Home address",
        "Recovery key","Verification code","Authentication","Private messages","Confidential")

def crear(i,tema,marca,ingles=False):
    a=Image.new("RGB",(900,606),"#e3eaef")
    d=ImageDraw.Draw(a)
    d.rounded_rectangle((25,25,875,580),15,fill="#ffffff",outline="#d5dde5",width=3)
    d.text((70,74),tema,fill="#192635",font=fuente(45,True))
    d.text((70,155),marca,fill="#173455",font=fuente(42))
    d.text((70,250),"Fictitious sample" if ingles else "Material ficticio",fill="#324056",font=fuente(28))
    for y in range(340,461,27):
        d.line((70,y,440+(i*19+y)%70,y),fill="#8d9ba4",width=3)
    if i<4:
        a.paste(escena("familia",106+i).resize((305,206)),(533,277))
    p=Image.Exif()
    p[272]="Test camera" if ingles else "Camara inventada"
    p[36867]="2024:07:31 23:59:59"
    return a,p

def prueba(lanzador,ingles=False):
    if not __debug__ or os.getuid()==0 or os.getpid()!=1 or len(Path("/proc/net/dev").read_text().splitlines())!=3:
        raise SystemExit("Este ensayo solo admite el banco aislado.")
    with Laboratorio(lanzador) as l:
        frases=[]
        temas=TOPICS if ingles else TEMAS
        for i,k in enumerate(temas):
            frase=palabra()+" "+palabra()
            frases.append(frase)
            a,ex=crear(i,k,frase,ingles)
            nombre=hashlib.sha256(str(i).encode("ascii")).hexdigest()
            p=l.fotos/(nombre[:16]+".png")
            a.save(p,exif=ex)
            (l.fotos/(nombre[16:32]+".png")).write_bytes(p.read_bytes())
        revisar=busqueda(frases)
        previo=mapa(l.fotos)
        c=l.lanzar("documentos_en" if ingles else "documentos")
        try:
            stdout,stderr=c.communicate(timeout=720)
        finally:
            if c.poll() is None:
                c.kill()
                c.wait()
        assert mapa(l.fotos)==previo and not list(l.salida.iterdir())
        control=revisar(stderr)+revisar(stdout)
        for k in l.trabajo.rglob("*"):
            if k.is_file():
                control+=revisar(k.read_bytes())
        print("Coincidencias persistentes con marcas de control",control,flush=True)
        assert not control
        for ln in stderr.splitlines():
            if ln.startswith(b"['conteos',"):
                datos=ast.literal_eval(ln.decode("ascii"))[1:]
                assert len(datos)==6 and all(type(x)==int for x in datos)
                n,ocultos,k,etiquetados,ocr,grupos=datos
                assert n==len(temas)
                print("Contenidos",n,"rutas",n*2,"protegidos",ocultos,"OCR activo",ocr,flush=True)
                print("Etiqueta aceptada o sugerida",k,"aceptada",etiquetados,"grupos de personas",grupos,flush=True)
                break
        else:
            raise AssertionError("El banco no recibió el recuento final")
        assert c.returncode==0 and b"PROTEGIDOS_OK" in stderr and b"ENSAYO_OK" in stderr
        if ingles:
            aciertos=stderr.count(b"INDICIO_INGLES\n")
            print("Indicios del OCR en inglés",aciertos,"sobre",n,flush=True)
            assert 0<aciertos<=n
        print("Marcadores en todos los duplicados. Cero entradas de caras, similitud o listas de filtros. Destino vacío.")
        print("Control funcional con textos grandes y dibujos. Precisión en documentos reales · No ejecutada.")
if __name__=="__main__":
    prueba(sys.argv[1],"--ingles" in sys.argv)
