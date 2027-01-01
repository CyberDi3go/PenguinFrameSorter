"""Ordenar la propia carpeta elegida. Plan previo, diario de cada paso y vuelta atrás."""
import collections
import itertools
import json
import secrets
from base import *
from conceptos import ramas_copias
from rutas import excluida
from planes import comparable
from inventario import nombre_ordenado

LOTE=32

def numerar(nombres,i):
    """Los mismos nombres con un número. La foto y sus acompañantes lo comparten."""
    if i<2:
        return list(nombres)
    sin=lambda n:n.rsplit(".",1)[0] if "." in n.strip(".") else n
    tronco=min((sin(n) for n in nombres),key=len)
    return [t+f" ({i})"+n[len(t):] for n in nombres for t in [tronco if n.startswith(tronco) else sin(n)]]

class Ordenes:
    ordenador=None
    orden=None          # Resumen previo. Nada se mueve hasta que se acepta.
    ordenado=None       # Resultado de la última vez en esta sesión.

    def sitio_final(self,r,anio,en,juntas):
        d=self.ubicacion(r,anio,True,en,juntas)
        p=d["carpeta"].split("/")
        if r["conjunto"]:
            p.pop()
        return ("/".join(p[:1] if d["adicional"] else p[1:]),d)

    def elegir_principales(self,*opciones):
        """De varias iguales, la que ya está ordenada sigue siendo la principal.

        Otherwise a later analysis could pick another equal copy and swap both."""
        apartadas=ramas_copias(opciones[1])[2]+"/"
        for i,(g,) in enumerate(self.sql("SELECT gid FROM grupos WHERE n>1 ORDER BY gid").fetchall()):
            r=self.sql("SELECT r.* FROM rutas r JOIN grupos g ON g.primero=r.u WHERE g.gid=?",(g,)).fetchone()
            sitio,_=self.sitio_final(r,*opciones)
            actual=self.leer(r["ruta"])
            if actual.rpartition("/")[0]!=sitio:
                otra=None
                for u,p in self.sql("SELECT u,ruta FROM rutas WHERE activo=1 AND gid=? ORDER BY u",(g,)):
                    p=self.leer(p)
                    if p.rpartition("/")[0]==sitio:
                        otra=u
                        break
                    if otra is None and actual.startswith(apartadas) and not p.startswith(apartadas):
                        otra=u
                if otra:
                    self.sql("UPDATE grupos SET primero=? WHERE gid=?",(otra,g))
            if i%160==159:
                yield

    def prever_orden(self,q):
        """Decide el sitio de cada archivo sin mover ninguno."""
        comprobar(self.cargar("listo",False) and not self.cargar("muestra",False),"REVISION")
        comprobar(all(type(q.get(k)) is bool for k in ("fecha","juntas","carpetas_en")),"SELECCION")
        # Una carpeta ya ordenada conserva el idioma de sus nombres.
        en=self.cargar("orden_en",q["carpetas_en"]) if self.ordenadas() else q["carpetas_en"]
        self.sql("DELETE FROM orden WHERE estado='PENDIENTE'")
        self.sql("CREATE TEMP TABLE IF NOT EXISTS mudanza(u TEXT PRIMARY KEY,clave TEXT,sitio BLOB) WITHOUT ROWID")
        self.sql("CREATE TEMP TABLE IF NOT EXISTS ocupados(i TEXT PRIMARY KEY) WITHOUT ROWID")
        self.sql("DELETE FROM mudanza")
        self.sql("DELETE FROM ocupados")
        total=self.escalar("SELECT count(*) FROM rutas WHERE activo=1")
        self.fase("Decidiendo el sitio de cada archivo",total)
        yield from self.elegir_principales(q["fecha"],en,q["juntas"])
        arbol=collections.Counter()
        c=collections.Counter(mover=0,quietos=0,fuera=0,repetidas=0,sin=0)
        for r in self.sql("SELECT * FROM rutas WHERE activo=1 ORDER BY u"):
            ruta=self.leer(r["ruta"])
            self.sql("INSERT OR IGNORE INTO ocupados VALUES(?)",(self.id(comparable(ruta)),))
            if r["tipo"] in ("foto","video","aux"):
                sitio,d=self.sitio_final(r,q["fecha"],en,q["juntas"])
                padre=r["conjunto"] or self.escalar(
                    "SELECT a FROM relaciones WHERE b=? AND segura=1 LIMIT 1",(r["u"],),r["u"])
                if excluida(sitio,self.excluidas):
                    c["fuera"]+=1
                else:
                    arbol[sitio]+=1
                    c["repetidas"]+=d["adicional"]
                    c["sin"]+=sitio.split("/")[0] in ("Sin clasificar","Unclassified")
                    if ruta.rpartition("/")[0]==sitio:
                        c["quietos"]+=1
                    else:
                        self.sql("INSERT INTO mudanza VALUES(?,?,?)",(r["u"],padre,self.cod(sitio)))
            self.avance["hechos"]+=1
            if self.avance["hechos"]%160==0:
                yield
        lote=1+self.escalar("SELECT ifnull(max(lote),0) FROM orden")
        filas=self.sql("""SELECT m.clave,m.sitio,r.u,r.ruta FROM mudanza m JOIN rutas r ON r.u=m.u
                          ORDER BY m.clave,m.u""")
        for _,grupo in itertools.groupby(filas,lambda f:f[0]):
            grupo=[(u,self.leer(s),self.leer(p)) for _,s,u,p in grupo]
            nombres=[p.rsplit("/",1)[-1] for _,_,p in grupo]
            for i in range(1,100000):
                metas=[s+"/"+n for (_,s,_),n in zip(grupo,numerar(nombres,i))]
                claves=[self.id(comparable(m)) for m in metas]
                if len(set(claves))==len(claves) and not any(
                        self.escalar("SELECT 1 FROM ocupados WHERE i=?",(k,)) for k in claves):
                    break
                if i==1 and len(set(claves))<len(claves):
                    # Dos del mismo conjunto se llaman igual en carpetas distintas.
                    nombres=[n if k==0 else numerar([n],k+1)[0] for k,n in enumerate(nombres)]
            for (u,_,p),m,k in zip(grupo,metas,claves):
                self.sql("INSERT INTO ocupados VALUES(?)",(k,))
                self.sql("INSERT INTO orden(lote,de,a,estado) VALUES(?,?,?,'PENDIENTE')",(lote,self.cod(p),self.cod(m)))
                c["mover"]+=1
            if c["mover"]%160==0:
                yield
        self.sql("DROP TABLE mudanza")
        self.sql("DROP TABLE ocupados")
        self.guardar("orden_en",en)
        c["pendientes"]=self.escalar("SELECT count(*) FROM rutas WHERE activo=1 AND (tipo='error' OR problema IN ('NO_MEDIO','INTEGRIDAD','AUX_DUDA'))")
        self.orden=dict(id=secrets.token_hex(12),lote=lote,arbol=dict(arbol),cuentas=dict(c),epoca=self.cargar("epoca"))
        self.confirmar()

    def ordenadas(self):
        """Archivos que se pueden devolver al sitio que tenían antes de la última vez."""
        return self.escalar("SELECT count(*) FROM orden WHERE estado IN ('HECHO','EN_CURSO') AND lote=(SELECT max(lote) FROM orden WHERE estado<>'PENDIENTE')")

    def mudar(self,de,a,h):
        """El mismo archivo en otro sitio. Conserva su contenido, su tema y lo decidido."""
        u,v=self.id("ruta:"+de),self.id("ruta:"+a)
        nombre,d,base,_=nombre_ordenado(a)
        self.sql("DELETE FROM rutas WHERE u=? AND activo=0",(v,))
        self.sql("UPDATE rutas SET u=?,ruta=?,carpeta=?,nombre=?,base=?,raiz=?,firma=?,fisico=? WHERE u=?",
            (v,self.cod(a),self.id(d),self.id(d+"/"+nombre),self.id(d+"/"+base),
             self.id("nombre:"+nombre.casefold()),serializar(h).decode(),str(h[0])+":"+str(h[1]),u))
        self.sql("UPDATE grupos SET primero=? WHERE primero=?",(v,u))
        self.sql("UPDATE relaciones SET a=? WHERE a=?",(v,u))
        self.sql("UPDATE relaciones SET b=? WHERE b=?",(v,u))

    def llevar(self,filas,total,volver=False):
        """Mueve por lotes. Cada lote queda apuntado antes de empezar y al terminar."""
        self.fase("Devolviendo cada archivo a su sitio" if volver else "Moviendo cada archivo a su carpeta",total)
        hechos=seguidos=0
        errores=collections.Counter()
        while tanda:=[*itertools.islice(filas,LOTE)]:
            if not volver:
                self.sql(f"UPDATE orden SET estado='EN_CURSO' WHERE n IN ({','.join('?'*len(tanda))})",[f[0] for f in tanda])
                self.confirmar()
            for n,de,a,estado in tanda:
                de,a=self.leer(de),self.leer(a)
                if volver:
                    de,a=a,de
                r=self.sql("SELECT firma FROM rutas WHERE u=? AND activo=1",(self.id("ruta:"+de),)).fetchone()
                try:
                    if r is None and volver and estado=="EN_CURSO":
                        # Se cerró justo antes de moverlo. Ya está en su sitio.
                        self.sql("DELETE FROM orden WHERE n=?",(n,))
                        continue
                    comprobar(r is not None,"CAMBIO")
                    h=pedir(self.ordenador,"mover",de=de,a=a,huella=json.loads(r[0]))["huella"]
                    self.mudar(de,a,h)
                    self.sql("DELETE FROM orden WHERE n=?" if volver else "UPDATE orden SET estado='HECHO' WHERE n=?",(n,))
                    hechos+=1
                    seguidos=0
                except ConnectionError:
                    raise
                except (Fallo,OSError) as e:
                    detalle_prueba(e)
                    errores[codigo(e)]+=1
                    self.avance["incidencias"]+=1
                    self.sql("UPDATE orden SET estado='INCIDENCIA' WHERE n=?",(n,))
                    seguidos+=1
                    if seguidos>=100 or codigo(e) in ("ESPACIO","DISCO"):
                        self.confirmar()
                        raise
                self.avance["hechos"]+=1
            self.confirmar()
            yield
        return hechos,errores

    def aplicar_orden(self,q):
        o=self.orden
        comprobar(o and q.get("id")==o["id"] and o["epoca"]==self.cargar("epoca") and
                  q.get("otra_copia") is True and self.ordenador is not None,"SIN_PLAN")
        self.orden=None
        return self.cerrar_orden(o["lote"],"estado='PENDIENTE' ORDER BY n",o["cuentas"]["mover"],False)

    def deshacer_orden(self,q):
        comprobar(self.ordenador is not None and q.get("confirmar") is True,"SIN_PLAN")
        total=self.ordenadas()
        comprobar(total,"SIN_PLAN")
        lote=self.escalar("SELECT max(lote) FROM orden WHERE estado<>'PENDIENTE'")
        return self.cerrar_orden(lote,"estado IN ('HECHO','EN_CURSO') ORDER BY n DESC",total,True)

    def olvidar_lote(self,lote):
        """Lo que no se pudo mover no debe tapar la vuelta atrás anterior."""
        if not self.escalar("SELECT count(*) FROM orden WHERE lote=? AND estado IN ('HECHO','EN_CURSO')",(lote,)):
            self.sql("DELETE FROM orden WHERE lote=?",(lote,))
            self.confirmar()

    def cerrar_orden(self,lote,cuales,total,volver):
        filas=iter(self.sql("SELECT n,de,a,estado FROM orden WHERE lote=? AND "+cuales,(lote,)).fetchall())
        # Lo simulado antes hablaba de las rutas antiguas.
        self.simulacion=self.ordenado=None
        self.guardar("epoca",self.cargar("epoca",0)+1)
        try:
            hechos,errores=yield from self.llevar(filas,total,volver)
            self.ordenado=dict(hechos=hechos,errores=dict(errores),volver=volver)
            self.olvidar_lote(lote)
        finally:
            self.recuento_fijo=self.resumen_actual=None
