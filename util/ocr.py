#!/usr/bin/python3
"""Genera Tesseract 5.5 sin descargas, libarchive ni ScrollView y ZBar sin cámara ni bus."""
import os,re,sys,stat,tarfile,shutil,subprocess
from pathlib import Path
from debs import Archivos,dest
from procedencia import datos,sha

base=Path(__file__).resolve().parents[1]
build=base/"build"
usr=dest/"usr"
biblios="usr/lib/x86_64-linux-gnu/"
firmas={"tesseract_5.5.0.orig.tar.gz":"f2fb34ca035b6d087a42875a35a7a5c4155fa9979c6132365b1e5a28ebc3fc11",
        "zbar_0.23.93.orig.tar.gz":"212dfab527894b8bcbcc7cd1d43d63f5604a07473d31a5f02889e372614ebe28"}

def preparar(nom):
    f=next(n for n in firmas if n.startswith(nom+"_"))
    p=datos/"fuentes"/nom/f
    if sha(p)!=firmas[f]:
        raise ValueError(nom)
    d=build/"lectura"
    d.mkdir(exist_ok=True)
    with tarfile.open(p) as original:
        original.extractall(d,filter="data")
    return d/f.removesuffix(".orig.tar.gz").replace("_","-")

def llamada(*args,**kw):
    subprocess.run(args,check=True,**kw)

def validar(p,permitidas):
    t=subprocess.check_output(["readelf","-d",str(p)],text=True)
    necesarias=set(re.findall(r"NEEDED.*\[(.+)\]",t))
    if not necesarias or necesarias-permitidas or "RPATH" in t:
        raise ValueError(str(necesarias))
    print(p.name,"enlazada solo con",sorted(necesarias),flush=True)

def ocr():
    fuente=preparar("tesseract")
    compilador=Archivos()
    auxiliar=build/"herramientas"
    auxiliar.mkdir(exist_ok=True)
    for k,n,o in [("libuv1t64","libuv.so.1.0.0","libuv.so.1"),("librhash1","librhash.so.1.4.5","librhash.so.1"),
                  ("libleptonica6","libleptonica.so.6.0.0","libleptonica.so")]:
        p,_=compilador.obtener(k,biblios+n)
        shutil.copyfile(p,auxiliar/o)
    cmake=compilador.obtener("cmake","usr/bin/cmake")[0]
    cmake.chmod(0o700)
    pc=compilador.obtener("libleptonica-dev",biblios+"pkgconfig/lept.pc")[0].read_text()
    pc=pc.replace("prefix=/usr","prefix="+str(usr)).replace("libdir=$"+"{prefix}/lib/x86_64-linux-gnu","libdir="+str(auxiliar))
    (auxiliar/"lept.pc").write_text(pc)
    d=build/"compilar-tesseract"
    env=dict(os.environ,LD_LIBRARY_PATH=str(auxiliar),PKG_CONFIG_PATH=str(auxiliar),TMPDIR=str(auxiliar))
    prefijo="-fstack-protector-strong -D_FORTIFY_SOURCE=3 -ffile-prefix-map="+str(base)+"=. -I"+str(usr/"include")
    llamada(cmake,"-S",fuente,"-B",d,"-DBUILD_SHARED_LIBS=ON","-DSW_BUILD=OFF","-DCMAKE_BUILD_TYPE=Release",
           "-DGRAPHICS_DISABLED=ON","-DOPENMP_BUILD=OFF","-DFAST_FLOAT=ON","-DENABLE_NATIVE=OFF",
           "-DBUILD_TRAINING_TOOLS=OFF","-DBUILD_TESTS=OFF","-DDISABLE_CURL=ON","-DDISABLE_ARCHIVE=ON",
           "-DDISABLE_TIFF=ON","-DINSTALL_CONFIGS=OFF","-DCMAKE_SKIP_RPATH=ON","-DFETCHCONTENT_FULLY_DISCONNECTED=ON",
           "-DCMAKE_CXX_FLAGS="+prefijo,"-DCMAKE_C_FLAGS="+prefijo,
           "-DCMAKE_SHARED_LINKER_FLAGS=-Wl,-z,relro,-z,now,-z,noexecstack -L"+str(auxiliar),env=env)
    llamada(cmake,"--build",d,"--parallel",os.environ.get("JOBS","3"),"--target","libtesseract",env=env)
    p=next(x for x in d.glob("**/libtesseract.so.*") if x.is_file() and not x.is_symlink())
    salida=build/"libtesseract.so.5"
    shutil.copyfile(p,salida)
    llamada("strip","--strip-unneeded",salida)
    validar(salida,{"libleptonica.so.6","libm.so.6","libstdc++.so.6","libgcc_s.so.1","libc.so.6"})

def codigos():
    d=preparar("zbar")
    macros="HAVE_UNISTD_H HAVE_ERRNO_H HAVE_FCNTL_H HAVE_FEATURES_H HAVE_INTTYPES_H HAVE_LONGJMP HAVE_POLL_H HAVE_STDLIB_H HAVE_SYS_IOCTL_H HAVE_SYS_MMAN_H HAVE_SYS_STAT_H HAVE_SYS_TIME_H HAVE_SYS_TYPES_H"
    clases="EAN DATABAR CODE128 CODE93 CODE39 CODABAR I25 QRCODE SQCODE"
    conf="".join("#define "+x+" 1\n" for x in macros.split())
    conf+="".join("#define ENABLE_"+x+" 1\n" for x in clases.split())
    conf+='#define ZBAR_VERSION_MAJOR 0\n#define ZBAR_VERSION_MINOR 23\n#define ZBAR_VERSION_PATCH 93\n'
    conf+='#define PACKAGE_VERSION "0.23.93"\n#define ZBAR_VERSION "0.23.93"\n#define ENABLE_PDF417 0\n'
    (d/"config.h").write_text(conf)
    unidades="config error symbol image convert refcnt img_scanner scanner decoder misc sqcode".split()
    unidades+=["decoder/"+x for x in "ean databar code128 code93 code39 codabar i25 qr_finder sq_finder".split()]
    unidades+=["qrcode/"+x for x in "qrdec qrdectxt rs isaac bch15_5 binarize util".split()]
    archivos=["zbar/"+p+".c" for p in unidades]
    salida=build/"libzbar.so.0"
    llamada("gcc","-O2","-std=gnu17","-fstack-protector-strong","-fPIC","-D_FORTIFY_SOURCE=3","-I.","-Iinclude",
           "-Izbar","-ffunction-sections","-fdata-sections","-Wl,--gc-sections,--version-script="+str(base/"seguridad/zbar.map"),
           "-ffile-prefix-map="+str(base)+"=.","-shared","-Wl,-soname,libzbar.so.0,-z,defs,-z,relro,-z,now,-z,noexecstack",
           "-o",salida,*archivos,"-lm",cwd=d)
    llamada("strip","--strip-unneeded",salida)
    validar(salida,{"libm.so.6","libc.so.6"})

if __name__=="__main__":
    os.umask(0o077)
    os.environ.update(LC_ALL="C",PATH="/usr/bin:/bin",TMPDIR=str(build),SOURCE_DATE_EPOCH="1796060900")
    for nombre in (sys.argv[1:] or ("ocr","codigos")):
        {"ocr":ocr,"codigos":codigos}[nombre]()
