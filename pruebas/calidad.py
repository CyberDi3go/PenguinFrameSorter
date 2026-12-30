"""G. Separa el ejercicio funcional de dibujos reservados y datos reales sin evaluar."""
from ensayo import *
from arte import escena,TEMAS
import io

def etiqueta(i):
    return hashlib.sha256(("pfsorter"+str(i)).encode()).hexdigest()[:14]+".png"

def casos(l):
    for i,t in enumerate(TEMAS):
        escena(t,100+i).save(l.fotos/etiqueta(i))
    for j in range(7):
        escena("mascota",105+j).save(l.fotos/etiqueta(15+j))
    (l.fotos/"copia.png").write_bytes((l.fotos/etiqueta(4)).read_bytes())

def ejecutar(l,op):
    origen=mapa(l.fotos)
    s=l.hacer(op,limite=590)
    for k in s.splitlines():
        if k.startswith(b"['"):
            print(k.decode("ascii"),flush=True)
    assert mapa(l.fotos)==origen

def run(lanzador):
    with Laboratorio(lanzador) as l:
        casos(l)
        ejecutar(l,"g_ajuste")
        ejecutar(l,"g_reinicio")
    print("G · Funcional con escenas sintéticas generadas por el laboratorio. Sin inferencias sobre precisión personal.")
if __name__=="__main__":
    run(sys.argv[1])
