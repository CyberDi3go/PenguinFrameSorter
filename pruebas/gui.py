"""Arranque de la GUI real en Qt offscreen. Ninguna foto ni socket de la sesión del usuario."""
from caso_b import *
import base64
sonda="--sonda" in sys.argv
demo="--muestra" in sys.argv
etiquetas="--etiquetas" in sys.argv
ram="--memoria" in sys.argv
ingles="--ingles" in sys.argv
buscar="--buscar" in sys.argv
# Caso de regresión determinista para sufijos con doble guion bajo.
prefijo=("gui_sonda__" if sonda else "gui_demo_" if demo else "gui_ram_" if ram else "gui_")
if etiquetas:
    prefijo="gui_etiquetas_ram_" if ram else "gui_etiquetas_"
if buscar:
    assert not (sonda or demo or etiquetas)
    prefijo="gui_busqueda_"
if ingles:
    prefijo+="bilingual_"
rotura="--interrumpir" in sys.argv
fallo="--fallo" in sys.argv or rotura
if fallo:
    prefijo="gui_rotura_" if rotura else "gui_fallo_"
with tempfile.TemporaryDirectory(prefix="pfsorter-qa-"+prefijo,dir="/dev/shm") as d:
    base=Path(d)
    if demo or etiquetas:
        from muestra import galeria
        galeria(base)
    else:
        preparar(base)
    if sonda:
        (base/"origen"/"sonda.txt").write_bytes(b"test")
    antes=mapa(base/"origen")
    previo=mapa(base) if ram or buscar else None
    env={"PFSORTER_QA":base.name.split("pfsorter-qa-")[1]}
    import threading
    c=subprocess.Popen([sys.argv[1]],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    seguridad=threading.Timer(1050 if etiquetas else 760 if demo or buscar else 240,c.kill)
    seguridad.daemon=True
    seguridad.start()
    sondas=set()
    pantallas=set()
    exportada=False
    ok=False
    interrumpido=False
    for ln in c.stderr:
        ln=ln.rstrip()
        interrumpido|=ln==b"RUPTURA_CONFIRMADA"
        ok|=b"GUI_OK" in ln
        exportada|=ln.startswith(b"EXPORTACION_GUI_OK ")
        if ln.startswith(b"SONDA "):
            sondas.add(ln.split()[1])
            continue
        if ln.startswith(b"PNG "):
            _,n,png=ln.split()
            pantallas.add(n)
            variante="ram-" if etiquetas and ram else ""
            (Path("build")/(("en-" if ingles else "")+variante+n.decode()+".png")).write_bytes(base64.b64decode(png))
            print(n.decode(),flush=True)
        else:
            print(ln.decode("utf8","replace")[:230],flush=True)
    c.wait(timeout=20)
    seguridad.cancel()
    print("estado",c.returncode)
    if fallo:
        # Verificar la conservación incluso si el código de salida no coincide.
        assert antes==mapa(base/"origen")
        for nombre in ("catalogo","copias"):
            assert not list((base/nombre).iterdir())
        assert c.returncode==107 and not ok
        if rotura:
            assert interrumpido
        print("Cierre anómalo de la interfaz detectado sin catálogo, exportación ni cambios en el origen.")
        sys.exit(0)
    assert c.returncode==0 and ok
    if buscar:
        assert not exportada and mapa(base)==previo
        assert {b"buscar-inicio",b"buscar-exclusiones",b"buscar-muestras",b"buscar-resultados",b"buscar-instante"}<=pantallas
        print("BUSCAR_GUI_OK", "EN" if ingles else "ES", "· Sin cambios en los tres directorios.")
    if demo:
        assert exportada and {b"previa-copias",b"arbol",b"resultado-copias",b"informe",b"atributos"}<=pantallas
    assert antes==mapa(base/"origen")
    if etiquetas:
        # iterdir() puede modificar atime del propio destino y causar que
        # falle el cotejo posterior de toda la sesión en memoria. mapa()
        # enumera por descriptor con O_NOATIME y también incluye la raíz.
        assert not exportada and set(mapa(base/"copias"))=={"."}
        assert {b"correccion",b"calidad",b"calidad-compacta"}<=pantallas
        print("ETIQUETAS_OK", "EN" if ingles else "ES", "· Origen sin cambios y destino vacío.")
    if ram:
        assert mapa(base)==previo
        if not etiquetas:
            assert {b"prueba-ram",b"exclusiones-ram"}<=pantallas
        print("RAM · Sin cambios en la carpeta de prueba, sin catálogo ni copias.")
    if demo:
        salidas=[p for p in (base/"copias").rglob("*") if p.is_file() and p.suffix!=".jsonl"]
        incluidas=[p for p in (base/"origen").rglob("*") if p.is_file() and p.suffix!=".txt" and not set(p.parts)&{"Familia","Privado"}]
        assert len(incluidas)==len(salidas)==30
        ramas=[p.relative_to(base/"copias").parts[1:-1] for p in salidas]
        assert all(not any(s.isdecimal() or s in ("Fecha desconocida","Unknown date") for s in r) for r in ramas)
        privada,principal,repetida=("Private","Organized","Duplicates") if ingles else ("Privadas","Organizadas","Repetidas")
        normales=[r[1:] if r[0]==privada else r for r in ramas]
        assert all(len(r)>=2 and r[0] in (principal,repetida) for r in normales)
        assert sum(r[0]==repetida for r in normales)==2 and any(r[0]==principal for r in normales)
        assert any(r[0]==privada for r in ramas)
        print("Carpetas nuevas",principal,repetida,privada)
        print("TEMAS_OK · 30 rutas, sin carpetas de fecha, con repetidas aparte.")
        comparar=lambda rutas:sorted((p.name,datos(p)[-1],datos(p)[3]) for p in rutas)
        assert comparar(incluidas)==comparar(salidas)
        print("30/30 nombres, SHA-256 y mtime correctos por verificación externa.")
    if sonda:
        assert {b"interfaz-qt",b"modelos",b"validacion",b"clasificador",b"lector",b"catalogo",b"ocr",b"decodificador"}<=sondas
        print("SONDAS_OK",len(sondas),sorted(s.decode("ascii") for s in sondas))
    print("GUI_INTEGRIDAD_OK")
