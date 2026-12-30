"""F · Two boots of an offline Arch guest. Real reader and writer, synthetic state.

This test isolates the durable copy protocol. The verifier retains a short
receipt in the disposable guest instead of invoking the GUI or catalog.
"""
from pathlib import Path
import hashlib, json, os, sys, time, select, stat

if not (__debug__ and os.getuid()==1000 and os.getppid()==1 and os.uname().release=="7.3.11-arch1-2"
        and Path("/ensayo/pfsorter-solo-vm").is_file() and Path("/corte/segunda.bmp").is_file()
        and Path("/proc/1/comm").read_text().strip()=="init"
        and len(Path("/proc/net/dev").read_text().splitlines())==3):
    raise SystemExit("Exclusivo de la máquina virtual de prueba")

app="/PenguinFrameSorter 1.0-dev"
sys.path[:0]=[app+"/nucleo/app",app+"/nucleo/lib/python3.13/site-packages"]
os.environ["PFSORTER_BASE"]=app
from base import B,BLOQUE,huella,pedir,recibir,enviar,hijo,terminar
from rutas import lector,anclar,separar,montajes
import exportar

fuente=Path("/corte")
destino=Path("/datos/copias")
sesion=Path("/datos/catalogo/comprobante")
identificador="7"*24
raiz=destino/("PenguinFrameSorter-"+identificador)
salida=raiz/"Organizadas/Ensayo"
ajeno=destino/"otro.bin"
nombres=("primera.JPG","segunda.bmp")
primera,segunda=[salida/n for n in nombres]
assert os.statvfs(fuente).f_flag & os.ST_RDONLY and fuente.stat().st_dev!=destino.stat().st_dev


def registro(p):
    t=p.lstat()
    assert stat.S_ISREG(t.st_mode) and t.st_nlink==1
    with os.fdopen(os.open(p,os.O_NOFOLLOW|os.O_NOATIME|os.O_RDONLY),"rb") as f:
        b=f.read()
    return [huella(t),t.st_atime_ns,t.st_uid,t.st_gid,hashlib.sha256(b).hexdigest()],b


def guardar(p,b):
    with p.open("xb") as f:
        assert f.write(b)==len(b)
        f.flush()
        os.fsync(f.fileno())
    d=os.open(p.parent,os.O_DIRECTORY|os.O_RDONLY)
    os.fsync(d)
    os.close(d)


datos={n:registro(fuente/n) for n in nombres}
origen={n:d[0] for n,d in datos.items()}
assert len(datos[nombres[1]][1])>5*BLOQUE
reinicio=sesion.is_file()
anterior=None
if reinicio:
    print("Disco tras interrupción. Comprobando la salida previa y el provisional.")
    anterior=json.loads(sesion.read_bytes())
    assert origen==anterior["origen"] and registro(ajeno)[0]==anterior["ajeno"]
    assert registro(primera)[0]==anterior["publicada"] and not segunda.exists()
    restos=list(salida.glob("*.parcial"))
    assert len(restos)==1
    parcial=restos[0]
    perdido,fragmento=registro(parcial)
    assert len(fragmento)<=BLOQUE and fragmento==datos[nombres[1]][1][:len(fragmento)]
    print("Bytes del provisional tras recuperar ext4",len(fragmento),"· éxito atribuido 0")
else:
    assert not list(destino.iterdir()) and not list(sesion.parent.iterdir())
    guardar(ajeno,b"test externo al conjunto de copias")
    testigo=registro(ajeno)[0]


def trabajador(avisar,continuar):
    assert not B.espacio()
    assert len(separar([str(fuente),str(destino)],[app],montajes()))==2
    d=anclar(str(destino))
    writer,w=hijo(exportar.servidor,d,conservar=(d,))
    os.close(d)
    assert recibir(writer).get("disco")
    assert B.solo_lectura()==B.sin_conexiones()==0
    d=anclar(str(fuente))
    reader,r=hijo(lector,d,app+"/nucleo/ranura",{},conservar=(d,))
    os.close(d)
    assert recibir(reader).get("ro")
    pedir(reader,"inicio")
    items=pedir(reader,"lote")["datos"]
    assert len(items)==2 and not any(c for n,h,c in items)
    fichas={n:h for n,h,c in items}
    sello=pedir(writer,"iniciar",id=identificador,continuar=anterior["sello"] if reinicio else None)["sello"]
    for i,n in enumerate(nombres):
        h=fichas[n]
        fd=pedir(reader,"abrir",ruta=n,huella=h)["_fd"]
        assert os.fstatvfs(fd).f_flag & os.ST_RDONLY and huella(os.fstat(fd))==h==origen[n][0]
        revalidar=reinicio and i==0
        rel="Organizadas/Ensayo/"+n
        x=pedir(writer,"preparar",rel=rel,verificado=revalidar,
                token=anterior["token"] if revalidar else None)
        assert bool(x["revisar"])==revalidar
        token=x["token"]
        if not reinicio and i==1:
            # Reporter is debounced for 250 ms. Cross that boundary so the
            # first whole block waits for an explicit acknowledgement.
            time.sleep(.31)
        enviar(writer,dict(op="copiar",firma=h,sha=origen[n][-1],token=token),fd)
        while True:
            x=recibir(writer)
            if "avance" not in x:
                break
            if i==1 and not reinicio:
                assert x["avance"]==BLOQUE
                os.write(avisar,b"B")
                # The host will terminate only this virtual machine. If it
                # does not, never let the writer publish the second copy.
                select.select([continuar],[],[],60)
                raise AssertionError("Corte del invitado pendiente")
            enviar(writer,{"seguir":True})
        assert x["integridad"]=="IDENTICA" and x["revalidada"]==revalidar
        os.close(x["_fd"])
        os.close(fd)
        pedir(writer,"verificar_salida",rel=rel,id=token["id"],firma=x["firma"])
        if not reinicio and not i:
            mensaje=json.dumps(dict(sello=sello,token=token),separators=(",",":")).encode()
            assert 0<len(mensaje)<512 and os.write(avisar,mensaje)==len(mensaje)
            assert os.read(continuar,1)==b"S"
    terminar(reader,r)
    terminar(writer,w)


a,b=os.pipe()
c,d=os.pipe()
pid=os.fork()
if not pid:
    os.close(a)
    os.close(d)
    try:
        trabajador(b,c)
    except Exception as e:
        print("Error de control",type(e).__name__,str(e)[:64],flush=True)
        import traceback
        traceback.print_exc()
        os._exit(1)
    os._exit(0)
os.close(b)
os.close(c)
if not reinicio:
    comprobante=json.loads(os.read(a,512))
    assert registro(primera)[1]==datos[nombres[0]][1]
    comprobante.update(publicada=registro(primera)[0],origen=origen,ajeno=testigo)
    guardar(sesion,json.dumps(comprobante).encode())
    os.write(d,b"S")
    assert os.read(a,1)==b"B"
    provisionales=list(salida.glob("*.parcial"))
    assert len(provisionales)==1 and provisionales[0].stat().st_size==BLOQUE and not segunda.exists()
    assert registro(ajeno)[0]==testigo and registro(primera)[0]==comprobante["publicada"]
    print("Una salida verificada. Segunda escritura detenida con",BLOQUE,"bytes provisionales.")
    print("CORTE_VM_BLOQUE_CONFIRMADO",flush=True)
    os.waitpid(pid,0)
    raise AssertionError("Se esperaba un reinicio")
assert os.waitpid(pid,0)[1]==0
assert registro(primera)[0]==anterior["publicada"] and registro(ajeno)[0]==anterior["ajeno"]
assert registro(parcial)[0]==perdido and set(salida.iterdir())=={primera,segunda,parcial}
assert set(destino.iterdir())=={raiz,ajeno}
for n in nombres:
    f,b=registro(salida/n)
    assert registro(fuente/n)==datos[n] and b==datos[n][1] and f[-1]==origen[n][-1]
    assert f[0][3]==origen[n][0][3] and f[1]==origen[n][1] and f[0][:2]!=origen[n][0][:2]
print("Dos fuentes y archivo ajeno intactos. Una revalidada, una nueva y un provisional conservado.")
print("2/2 nombres, bytes, SHA-256 y tiempos de acceso y modificación verificados.")
print("CORTE_VM_RECUPERADO",flush=True)
