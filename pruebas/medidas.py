"""Muestreo, continuaciones e invalidación de informes entre inventarios."""
from ensayo import *
from PIL import Image,ImageDraw

def crear(p,i):
    a=Image.new("RGB",(248,186),((i*3)%256,(i*7)%256,(i*5)%256))
    t=ImageDraw.Draw(a)
    t.ellipse((18+i%9,33,127,148),fill=(222,158,112))
    t.polygon([(90,31),(161+i%10,83),(129,156)],fill=(62,118,166))
    if i==104:
        a=a.transpose(Image.Transpose.ROTATE_90)
    ex=Image.Exif()
    ex[272]="Camara alternativa" if i==103 else "Camara ordinaria"
    ex[36867]="1998:02:21 17:01:14" if i==102 else "2015:03:06 10:11:12"
    a.save(p,exif=ex)

def ejecutar(lanzador):
    with Laboratorio(lanzador) as l:
        for i in range(105):
            crear(l.fotos/f"figura.{i}.png",i)
        normal=l.fotos/"figura.2.png.supplemental-metadata.json"
        normal.write_bytes(b'{"description":""}')
        dudoso=l.fotos/"figura.1.json"
        dudoso.write_bytes(b'{}')
        antes=mapa(l.fotos)
        for k in ("coste","coste_todo","coste_cambio"):
            if k=="coste_cambio":
                crear(l.fotos/"figura.0.png",155)
                antes=mapa(l.fotos)
            with no_acceso([dudoso]):
                salida=l.hacer(k,limite=720)
            for linea in salida.splitlines():
                if linea.startswith(b"['"):
                    print(linea.decode("ascii"),flush=True)
            assert antes==mapa(l.fotos)
        assert not list(l.salida.rglob(dudoso.name))
        assert len(list(l.salida.rglob(normal.name)))==1
        assert len(list(l.salida.rglob("*.png")))==105
        print("El JSON dudoso no se abrió. Se copió el auxiliar de nombre completo. No se modificó la exportación anterior.")

def estimacion(lanzador):
    """Measure a mixed sample and its continuation with two workers in each run."""
    from cien_mil import escena
    import ast
    with Laboratorio(lanzador) as l:
        excluida=l.fotos/"Excluir"
        excluida.mkdir()
        (excluida/"omitir.jpg").write_bytes(escena(150,"jpg"))
        contenidos=set()
        for i in range(96):
            for tipo in ("jpg","mov"):
                datos=escena(i+37,tipo)
                h=hashlib.sha256(datos).hexdigest()
                assert h not in contenidos
                contenidos.add(h)
                p=l.fotos/(h[:20]+"."+tipo)
                with p.open("xb") as f:
                    assert f.write(datos)==len(datos)
                marca=1435780000000000000+100000*i
                os.utime(p,ns=(marca,marca))
        antes=mapa(l.fotos)
        print("96 fotos JPG y 96 MOV independientes. Un elemento excluido. Perfil Equilibrado con dos procesos.",flush=True)
        tabla=[]
        for paso in ("estimar_muestra","estimar_resto"):
            with no_acceso([excluida,excluida/"omitir.jpg"]):
                salida=l.hacer(paso,limite=4150)
            assert antes==mapa(l.fotos) and not list(l.salida.iterdir())
            for linea in salida.decode("utf8").splitlines():
                if linea.startswith(("['estimacion', ","['coste', ")):
                    fila=ast.literal_eval(linea)
                    assert all(type(x) in (float,int) and x>=0 for x in fila[1:])
                    tabla.append(fila)
        e,a,b=tabla
        assert [x[0] for x in tabla]==["estimacion","coste","coste"]
        assert [a[1],b[1]]==[1,0] and b[2:4]==e[1:3]
        assert a[2]+b[2]==a[3]+b[3]==96 and b[5]==96
        for i in (0,1):
            # Recover the estimates from measured phase and per-type times.
            esperado=a[7]*a[9+i]/(a[9]+a[10])*b[2+i]/a[2+i]
            assert abs(esperado-e[3+i])<.1
        print("Por fase. Fotos, vídeos, fotogramas, reusados, s lectura, s visual, s total, s acumulados foto y vídeo.")
        for titulo,fila in (("muestra",a),("resto",b)):
            print(titulo,*fila[2:])
        print("Pronóstico s foto, vídeo, suma y duración visual observada",*e[3:],round(sum(e[3:]),2),b[7])
        print("ESTIMACION_OK · 192 contenidos, dos aperturas, árbol íntegro, exclusión sin sucesos y destino vacío.")

if __name__=="__main__":
    if "--estimacion" in sys.argv:
        estimacion(sys.argv[1])
    else:
        ejecutar(sys.argv[1])
