#!/usr/bin/python3
"""Read-only local preflight of main and its entire history, without any remote.

ES · Complementa la revisión manual del contenido antes de publicar código.
EN · This guard checks a narrow list of common mistakes. It cannot certify
the absence of secrets. Use trusted Git and a trusted copy of this tool.
"""
from pathlib import Path
import argparse
import hashlib
import os
import re
import subprocess
from kit import base, permitidas, GRAFICOS, BINARIOS

# Eight detached Arch package signatures exist only in earlier commits. Their
# exact bytes are listed in terceros/historico and anchored here.
SELLO="4b33fd6f554c6c0c0bf1cec5029f061d756ca0de562acfab3ef08b3001669804"
EJECUTABLES={"pruebas/arch_entorno.py","util/charla.sh","util/ffmpeg.sh","util/portable.py"}
ENTORNO=dict(PATH="/usr/bin:/bin",LC_ALL="C",HOME="/inexistente",GIT_CONFIG_NOSYSTEM="1",
             GIT_CONFIG_GLOBAL="/dev/null",GIT_NO_LAZY_FETCH="1",GIT_ALLOW_PROTOCOL="",
             GIT_TERMINAL_PROMPT="0",GIT_OPTIONAL_LOCKS="0",GIT_NO_REPLACE_OBJECTS="1")
MARCAS=re.compile(
    rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY(?: BLOCK)?-----"
    rb"|(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16}"
    rb"|https?://[^/\s@]{1,100}:[^/\s@]{2,100}@|authorization:\s*(?:Basic|Bearer)\s+\S{8,}"
    rb"|/home/(?!prueba(?:[/\x22'\s:]|$))[A-Za-z0-9._-]+/|/(?:Users|workspace)/[A-Za-z0-9_.-]+"
    rb"|/tmp/[a-z0-9._-]+-remote-attachments/|git-lfs\.github\.com/spec/v1",re.I)


def git(repo,*args):
    return subprocess.run(["/usr/bin/git","--no-pager","-c","core.fsmonitor=false",
                           "-c","core.hooksPath=/dev/null","-c","protocol.allow=never",*args],
                          cwd=repo,env=ENTORNO,check=True,timeout=60,stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL).stdout


def revisar_texto(b):
    if b"\x00" in b or MARCAS.search(b):
        raise ValueError("Revisar contenido no autorizado. Se omite el valor.")
    b.decode("utf-8",errors="strict")


def firmas():
    huellas={}
    sello=hashlib.sha256()
    for fila in (base/"terceros/historico/firmas-arch.sha256").read_text("ascii").splitlines():
        h,k=fila.split("  ")
        huellas[k]=bytes.fromhex(h)
        sello.update(k.encode("ascii")+b"\0"+huellas[k])
    if len(huellas)!=8 or sello.hexdigest()!=SELLO:
        raise ValueError("Revisar las firmas históricas de los paquetes")
    return huellas


# Dibujos sustituidos que siguen en el historial. Solo se admiten esos bytes.
ANTERIORES={"assets/PenguinFrameSorter.svg":("3371fdf985566f3ae807e524deb9726d2a597547bfd3a801092d4a5ca20be89c",
                                             "6588f7f70f6f430b6da83671cfae6955b57ed86c88b359c25b78ae0c60b499d3",
                                             "67eba0c7c77d62628a371c53043ebfeeb0178f2773b4d5e18c4cc0149a2bd36f",),
            "assets/workflow.en.svg":("1c9ae10be36b3449a4f34f1368470e41401a673d2d0a8f2cc6bd6a8488ebc364",),
            "assets/workflow.es.svg":("87bb57aaf20a46339076ef48a9b56887accc54765e0e1e726feffaf05a3645e3",),
            "assets/precision.en.svg":("4c8eab0fadad27cf3a23bef952a34df51c5d5fa67d5c676e91ef623c7fb3df58",
                                       "60cf4828dac50214f2c89468184ae111f8b1e8f1272f1b96e0a3eebe2623459f",
                                       "187c7e62b051294c9f75a702225748492e88cba94eb7405e2ee57f12d54bf247",
                                       "a542a170020cb312e511697ee364d0e965e6f19c809cc5da6d949017e1eb134d",),
            "assets/precision.es.svg":("69abf053035b67d1865acfbdbafb30c73ea169457aa4fa50a2506f6367df43df",
                                       "62aa917e27d9a47e8e1c05fd3172bc305e51eb1c4fc2ea78eecffc54c82aa310",
                                       "3e50a71db11e0b439e504dce02b559c7eaf38117bff10aa4db482692e6efa67d",
                                       "bde7958adf7e9de07176296835d91079f7a193bd63699adc12f0967370bff13b",),
            "terceros/papirus/escudo.svg":("2218ceac8b998b3924c604d29a7c776cd2297a9eeba3f1082668e0be3070a569",)}
# La capa del modelo que se retiró antes de publicar la 2.0 y la que se volvió a
# ajustar con fotos estropeadas, con más temas y con ejemplos.
BINARIOS_ANTERIORES={"pfsorter/temas-preciso.f16":("b7cdda8fbec9fe3d059013c41af8cbe061ad1f6d0e726c3604c1651d09a3dc2d",
                                                   "6d9a69e339161ecbe551d1543c5ac45157eb68c9c54fcdacfbb54c0a5f97562e",
                                                   "2e18995df6119de2491358a8d6acb481bf31a9b2fe8da644f4a92d67aa18208e",
                                                   "5d5e87c85353f8a1e648aef72d82ef99c264b971ac043a6fc30a558c1fe8bdcb",),
                     "pfsorter/temas-rapido.f16":("c4ad456975c22e85315d92d6d9d08da8c4601563bb9fcb09ef0e03bb9b6da714",)}
# Archivos que existieron y ya no están en la versión actual. Solo se admiten en
# commits anteriores y su contenido pasa la misma revisión.
RETIRADOS=frozenset((base/"terceros/historico/retirados.lista").read_text("ascii").splitlines())


def revisar(repo,estricto=False):
    if (repo/".git/shallow").exists() or git(repo,"rev-parse","--is-shallow-repository")!=b"false\n":
        raise ValueError("Se necesita el historial completo")
    if git(repo,"rev-parse","--show-toplevel").rstrip(b"\n")!=os.fsencode(repo):
        raise ValueError("Se necesita la raíz del proyecto")
    if git(repo,"rev-parse","--git-path","info/grafts").strip()!=b".git/info/grafts" or (
            repo/".git/info/grafts").exists():
        raise ValueError("Trabaja con la historia original")
    admisibles=set(permitidas())
    sellos=firmas()
    commits=git(repo,"rev-list","refs/heads/main").decode("ascii").splitlines()
    if not commits:
        raise ValueError("Falta main")
    visitados=set()
    for pos,rev in enumerate(commits):
        if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}",rev):
            raise ValueError("Referencia inesperada")
        cabecera=git(repo,"cat-file","commit",rev)
        revisar_texto(cabecera)
        if estricto:
            autores=re.findall(rb"^(?:author|committer) (.*) \d+ [+-]\d{4}$",
                               cabecera.partition(b"\n\n")[0],re.M)
            identidad=b"PenguinFrameSorter contributors <project@pfsorter.invalid>"
            if autores!=[identidad]*2:
                raise ValueError("Revisar identidad de autor o responsable antes de compartir")
        lista=git(repo,"ls-tree","-rzl","--full-tree",rev).split(b"\0")
        vistos=set()
        for entrada in lista:
            if not entrada:
                continue
            detalle,sep,ruta=entrada.partition(b"\t")
            modo,tipo,obj,peso=detalle.split()
            k=ruta.decode("ascii")
            if (not sep or k in vistos or not (k in admisibles or pos and k in RETIRADOS) or tipo!=b"blob"
                    or modo not in (b"100644",b"100755") or modo==b"100755" and k not in EJECUTABLES
                    or not peso.isdigit() or int(peso)>((8<<20) if k in BINARIOS else 512*1024)):
                raise ValueError("Revisar rutas, modos y tamaños en "+rev[:12])
            vistos.add(k)
            if (k,obj) not in visitados:
                datos=git(repo,"cat-file","blob",obj.decode("ascii"))
                if k in sellos:
                    if hashlib.sha256(datos).digest()!=sellos[k]:
                        raise ValueError("Firma histórica no reconocida")
                elif k in BINARIOS or k in BINARIOS_ANTERIORES:
                    if hashlib.sha256(datos).hexdigest() not in (*BINARIOS.get(k,()),*BINARIOS_ANTERIORES.get(k,())):
                        raise ValueError("Capa de temas o captura no reconocida")
                else:
                    revisar_texto(datos)
                    if k.endswith(".svg") and hashlib.sha256(datos).hexdigest() not in (GRAFICOS.get(k),*ANTERIORES.get(k,())):
                        raise ValueError("Gráfico histórico no reconocido")
                visitados.add((k,obj))
        if not pos and vistos!=admisibles:
            raise ValueError("El contenido de main difiere de las listas revisadas")
    if git(repo,"rev-parse","refs/heads/main").strip()!=commits[0].encode("ascii"):
        raise ValueError("main cambió durante el examen")
    return commits[0],len(commits),len(admisibles),len(visitados)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repositorio",type=Path,default=base)
    cli.add_argument("--entrega-inicial",action="store_true")
    args=cli.parse_args()
    try:
        version,n,r,v=revisar(args.repositorio.resolve(strict=True),args.entrega_inicial)
    except (ValueError,OSError,subprocess.SubprocessError) as e:
        if type(e) is ValueError:
            raise SystemExit(str(e))
        raise SystemExit("Revisión local incompleta. No se muestran valores privados.")
    print("main",version)
    print("Commits",n,"· rutas",r,"· versiones de archivos revisadas",v)
    print("Sin acceso remoto. Revisa también el contenido y verifica el destino autorizado.")
