from ensayo import *
from pistas import video
with Laboratorio(sys.argv[1]) as l:
    (l.fotos/"av1.mkv").write_bytes(video("mkv","libaom-av1",tam="240x128",rate=4,seg=1,mas=("-cpu-used","8")))
    traza=l.base/"senal"
    l.orden=["strace","-qq","-f","-e","trace=exit,exit_group","-o",str(traza),sys.argv[1]]
    l.orden[0]="/usr/bin/strace"
    try:
        print(l.hacer("video").decode("ascii"))
    finally:
        print(traza.read_text()[-1900:])
