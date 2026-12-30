#!/usr/bin/python3
"""Source-only Windows lab. Cross-build and inspect the PE file, never execute it."""
import os,hashlib,subprocess,re,sys,tempfile
from pathlib import Path
base=Path(__file__).resolve().parents[1]
src=base/"plataformas/windows"
tools=base/"build/windows/herramientas/usr/bin"
cc=tools/"x86_64-w64-mingw32-gcc-14-posix"
objdump=tools/"x86_64-w64-mingw32-objdump"
imports=set("""EqualSid FreeSid GetTokenInformation IsValidSid OpenProcessToken CloseHandle
CreateFileMappingW CreateJobObjectW CreateProcessW DeleteProcThreadAttributeList
DuplicateHandle ExitProcess GetCommandLineW GetCurrentProcess GetDriveTypeW
GetExitCodeProcess GetLastError GetModuleFileNameW GetProcAddress GetProcessHeap
GetProcessMitigationPolicy GetSystemDirectoryW GetSystemWindowsDirectoryW HeapAlloc
HeapFree InitializeProcThreadAttributeList IsProcessInJob LoadLibraryExW
MapViewOfFile QueryDosDeviceW ResumeThread SetDefaultDllDirectories SetErrorMode SetInformationJobObject
UnmapViewOfFile UpdateProcThreadAttribute VirtualQuery WaitForSingleObject""".split())

def test():
    if not __debug__ or os.getuid()==0 or Path.cwd()!=base or not (cc.is_file() and objdump.is_file()):
        raise SystemExit("Trabaja en el constructor desechable y prepara antes util/windows.py")
    assert all(f.resolve()==f and f.is_relative_to(base) for f in (cc,objdump,src))
    os.umask(0o077)
    with tempfile.TemporaryDirectory(dir=base/"build/windows") as td:
        d=Path(td)
        env={"PATH":"/usr/bin:/bin","TMPDIR":td,"HOME":"/inexistente","LC_ALL":"C","SOURCE_DATE_EPOCH":"1796060900"}
        def run(*cmd):
            return subprocess.check_output(cmd,cwd=d,env=env,stdin=subprocess.DEVNULL,timeout=120,text=True)
        args=["-std=gnu17","-Wall","-Wextra","-Wshadow","-Werror","-O2"]
        host=["/usr/bin/gcc",*args,"-D_FORTIFY_SOURCE=3","-fstack-protector-strong",
              "-Wl,-z,now,-z,relro,-z,noexecstack","-fsanitize=undefined",
              "-fno-sanitize-recover=all","-fanalyzer"]
        run(*host,src/"fixture.c","-o",d/"host")
        run(d/"host")
        print("Linux · seis verificaciones de recuento en RAM, cambio de byte, límites y fallo del proveedor.")
        run(*host,src/"path_fixture.c","-o",d/"paths")
        print("Linux · filtro previo en memoria.",run(d/"paths").strip())
        print("Ambos controles de datos compilados con -fanalyzer y UBSan en Linux.")
        print(run(cc,"--version").splitlines()[0])
        archivo=d/"PenguinFrameSorterLab.exe"
        hashes=set()
        for i in range(2):
            run(cc,*args,"-ffreestanding","-fno-builtin","-minline-all-stringops",
                "-fstack-clash-protection","-fno-ident","-nostdlib",
                "-Wl,--entry=lab_entry,--subsystem,console:10.0,--no-insert-timestamp,--dynamicbase,--high-entropy-va,--nxcompat,--disable-auto-import",
                "-s",src/"lab.c","-lkernel32","-ladvapi32","-lgcc","-o",archivo)
            b=archivo.read_bytes()
            hashes.add(hashlib.sha256(b).hexdigest())
            tabla=run(objdump,"-p",archivo)
            assert "file format pei-x86-64" in tabla and all(k in tabla for k in ("HIGH_ENTROPY_VA","DYNAMIC_BASE","NX_COMPAT"))
            assert set(re.findall(r"DLL Name: ([^\s]+)",tabla))=={"ADVAPI32.dll","KERNEL32.dll"}
            assert set(re.findall(r"<none>\s+[a-f0-9]+\s+(\w+)",tabla))==imports
            assert not re.search(r"\b(?:ws2_32|winhttp|wininet|urlmon|shell32)\.dll",tabla,re.I)
            for x in ("BCryptHash","BCryptOpenAlgorithmProvider","BCryptCloseAlgorithmProvider","BCryptGenRandom",
                      "DeriveAppContainerSidFromAppContainerName"):
                assert x.encode("ascii")+b"\0" in b
            secciones=run(objdump,"-h",archivo)
            assert "CODE" in secciones and all("READONLY" in s for s in secciones.splitlines() if "CODE" in s)
        assert len(hashes)==1
        print("Dos compilaciones PE x86-64 iguales",next(iter(hashes)))
        print("ASLR, alta entropía, NX y código de solo lectura indicados en el archivo.")
        print(len(imports),"importaciones estáticas cotejadas. Solo KERNEL32 y ADVAPI32.")
        print("La prueba solicita bcrypt.dll y userenv.dll de System32 por nombre fijo.")
        print("No se entrega el PE. Se ejecutó únicamente el comprobador de datos sintéticos en Linux.")
        print("AppContainer, restricciones, Windows y prueba de red en Windows · No ejecutada.")
if __name__=="__main__":
    test()
