"""Reportes voluntarios. Only bounded indices cross the reporting boundary.

No interpolated text or raw measurements, even from the catalog. The UI
and the isolated file writer use exactly the same closed vocabulary.
"""
from bisect import bisect_right
from base import comprobar,recinto

CANTIDAD=(1,5,10,25,50,100,250,500,1000,2500,5000,10000,25000,50000,100000,250000,500000,1000000)
SEGUNDOS=(10,30,60,120,300,600,1200,1800,3600,7200,14400,28800,57600,86400)
MIB=(64,128,256,512,1024,2048,4096,8192,16384)
MODOS=(("Catálogo","Catalog"),("Solo en memoria","Memory only"),("Búsqueda en memoria","In-memory search"))
OPERACIONES=(("Análisis","Analysis"),("Simulación","Simulation"),("Exportación","Export"),("Búsqueda","Search"))
ESTADOS=(("Finalizada","Finished"),("Cancelada","Cancelled"),("Interrumpida","Interrupted"))
# Field order is part of the schema. Missing is distinct from a measured zero.
FILAS=(
    ("Duración de la última operación (s)","Last operation duration (s)",SEGUNDOS),
    ("Pico del proceso de catálogo (MiB)","Catalog process peak (MiB)",MIB),
    ("Pico de análisis registrado (MiB)","Recorded analysis peak (MiB)",MIB),
    ("Medios encontrados","Media paths found",CANTIDAD),
    ("Fotos encontradas","Photo paths",CANTIDAD),
    ("Vídeos encontrados","Video paths",CANTIDAD),
    ("Contenidos distintos","Distinct items",CANTIDAD),
    ("Copias adicionales","Additional copies",CANTIDAD),
    ("Análisis pendientes o fallidos","Pending or failed analyses",CANTIDAD),
    ("Incidencias","Issues",CANTIDAD),
    ("Fotos procesadas","Photos processed",CANTIDAD),
    ("Vídeos procesados","Videos processed",CANTIDAD),
    ("Lecturas parciales","Partial reads",CANTIDAD),
    ("Análisis reutilizados","Reused analyses",CANTIDAD),
    ("Omisiones en búsqueda","Search skips",CANTIDAD),
    ("Consultas completadas","Completed queries",CANTIDAD),
    ("Copias de medios verificadas","Verified media copies",CANTIDAD),
    ("Copias pendientes","Pending copies",CANTIDAD),
    ("Valoraciones independientes de etiquetas","Independent label judgments",CANTIDAD),
)

def intervalo(n,limites):
    if n is None:
        return -1
    comprobar(type(n) is int and 0<=n<2**63,"SELECCION")
    return bisect_right(limites,n)

def proporcion(a,b):
    # Hide small denominators. Do not count unreviewed labels as correct.
    return min(9,10*a//b) if b>=20 else -1

def proyectar(m):
    """Project engine state once. No media, category names or paths are needed."""
    comprobar(m.trabajo is None and m.operacion in ("analisis","simulacion","exportacion","busqueda"),"PENDIENTE")
    op=("analisis","simulacion","exportacion","busqueda").index(m.operacion)
    p=m.estado()["progreso"]
    estado={"Finalizado":0,"Cancelado":1,"Interrumpido":2}.get(p["fase"])
    comprobar(estado is not None,"PENDIENTE")
    buscar=op==3
    modo=2 if buscar else int(m.memoria)
    r=t=d=c={}
    precision=cobertura=juicios=None
    fotos=videos=medios=None
    if buscar:
        if m.buscador is not None:
            d=m.buscador.estado()
            t=p
    elif m.cargar("listo",False):
        r=m.recuento_fijo or m.recuento_inventario()
        t=m.cargar("rendimiento",{})
        fotos=r["tipos"].get("foto",0)
        videos=r["tipos"].get("video",0)
        medios=r["rutas"]
        if m.escalar("SELECT 1 FROM manual WHERE k < -1000 LIMIT 1"):
            filas=m.medicion()["filas"]
            vp,fp,fn,juicios=(sum(f[k] for f in filas) for k in ("vp","fp","fn","n"))
            precision=proporcion(vp,vp+fp)
            cobertura=proporcion(vp,vp+fn)
        if op==2 and estado==0 and m.informe:
            c=m.informe
    rss=max(t.get("rss",0),m.motor.get("rss",0))
    valores=(p["segundos"],p["rss_catalogo"]//1024,rss//1024 if rss else None,
             medios,fotos,videos,r.get("principales"),r.get("adicionales"),r.get("pendientes"),
             r.get("incidencias",p["incidencias"]),t.get("n_foto"),t.get("n_video"),
             d.get("parciales",t.get("parciales")),t.get("reusados"),d.get("omitidas"),
             d.get("consultas"),c.get("medios"),c.get("pendientes"),juicios)
    return [modo,op,estado,int(bool(r.get("muestra"))),-1 if precision is None else precision,
            -1 if cobertura is None else cobertura]+[
            intervalo(n,f[2]) for n,f in zip(valores,FILAS,strict=True)]

def texto(indices,ingles):
    comprobar(type(ingles) is bool and type(indices) is list and len(indices)==6+len(FILAS)
              and all(type(v) is int for v in indices),"SELECCION")
    modo,op,estado,muestra,pr,co=indices[:6]
    comprobar(0<=modo<3 and 0<=op<4 and 0<=estado<3 and muestra in (0,1)
              and -1<=pr<=9 and -1<=co<=9 and (modo==2)==(op==3),"SELECCION")
    idioma=int(ingles)
    def elegir(es,en):
        return en if ingles else es
    lineas=["Penguin Frame Sorter 1.0.1  /  "+elegir("Resumen local","Local summary"),
            elegir("Intervalos aproximados","Approximate ranges")+(" · CPU" if recinto.FLATPAK else ""),
            MODOS[modo][idioma]+" · "+OPERACIONES[op][idioma]+" · "+ESTADOS[estado][idioma]]
    if muestra:
        lineas.append(elegir("Análisis de muestra","Sample analysis"))
    lineas.append("")
    for (es,en,limites),i in zip(FILAS,indices[6:],strict=True):
        comprobar(-1<=i<=len(limites),"SELECCION")
        if i==-1:
            continue
        if not i:
            valor="0" if limites[0]==1 else "< "+str(limites[0])
        elif i==len(limites):
            valor=str(limites[-1])+"+"
        else:
            valor=f"{limites[i-1]}–{limites[i]-1}"
        lineas.append(elegir(es,en)+" · "+valor)
    if modo!=2:
        lineas.append("")
        for titulo,i in ((elegir("Precisión global de etiquetas","Overall label precision"),pr),
                         (elegir("Exhaustividad global de etiquetas","Overall label recall"),co)):
            valor=elegir("sin datos suficientes","insufficient data") if i<0 else f"{i*10}–{i*10+10} %"
            lineas.append(titulo+" · "+valor)
        lineas.append(elegir("Cada tasa requiere al menos 20 casos evaluables.",
                             "Each rate requires at least 20 eligible cases."))
    lineas.extend(["",elegir("Revisa este resumen antes de compartirlo.",
                             "Review this summary before sharing it.")])
    return "\n".join(lineas)+"\n"
