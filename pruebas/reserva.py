"""Dibujos de validación. Escenas nuevas, sin variantes de los dibujos del ajuste funcional."""
from arte import fuente,base,mezclar
from PIL import Image,ImageDraw
from math import sin,cos,pi
import random

def diseno(inicio,fin):
    im=base(inicio,fin)
    return im,ImageDraw.Draw(im)

def escena_prueba(k):
    r=random.Random(781001+k)
    if k==0:
        im,d=diseno("#f99368","#dcde93")
        d.ellipse((498,114,592,208),fill="#fff59a")
        for j in range(3):
            c=["#917065","#494453","#1d2535"][j]
            for x in range(-10,833,61):
                y=r.randint(130,320)+j*63
                d.rectangle((x,y,x+62,540),fill=c)
                if x%3:
                    d.line((x+17,y,x+17,y-30),fill=c,width=6)
                for yy in range(y+16,528,27):
                    for xx in range(x+12,x+54,18):
                        if r.randrange(5)==1:
                            d.rectangle((xx,yy,xx+9,yy+12),fill="#eaa95b")
        d.rectangle((0,470,800,540),fill="#2c3647")
        for _ in range(80):
            x,y=r.randrange(800),r.randrange(471,540)
            d.line((x,y,x+28,y),fill="#837064",width=3)
    elif k==1:
        im,d=diseno("#438ebf","#f0f3db")
        d.rectangle((0,230,800,540),fill="#1ba9b2")
        d.polygon([(0,283),(492,398),(800,445),(800,540),(0,540)],fill="#fae2b3")
        d.line((0,280,490,395,800,443),fill="#d5efef",width=8)
        d.polygon([(523,285),(612,285),(580,306),(548,306)],fill="#293857")
        d.polygon([(564,189),(564,280),(519,280)],fill="#ffefd7")
        d.polygon([(569,210),(569,280),(609,280)],fill="#e4533e")
        for i in range(-2,3):
            d.line((132+i*4,415,105+i*3,229,125+i*2,106),fill="#744437",width=7)
        for t in range(7):
            a=t*pi/4
            d.polygon([(125,106),(125+181*cos(a),143+135*sin(a)),(137+82*cos(a),76+89*sin(a))],fill="#1a7251")
    elif k==2:
        im,d=diseno("#44251d","#96503b")
        d.ellipse((173,58,660,524),fill="#4e2e33")
        d.ellipse((158,49,648,507),fill="#cdddde",outline="#7895a3",width=8)
        d.ellipse((492,239,633,341),fill="#b1b8c2",outline="#ecede8",width=23)
        d.ellipse((237,112,564,464),fill="#f3efe9",outline="#d5c9b8",width=12)
        d.ellipse((253,135,548,438),fill="#703824")
        for n in range(5):
            d.arc((287+n*12,155+n*18,517-n*12,361+n*13),330,568,fill="#f6ddb4",width=11)
        d.line((398,191,401,398),fill="#f2dec0",width=13)
    elif k==3:
        im,d=diseno("#b8c4de","#695679")
        d.ellipse((73,315,746,540),fill="#d9e8e4")
        d.ellipse((108,236,691,498),fill="#c47929")
        for a,b,c in [(318,365,"#6f3a29"),(292,317,"#ffc42d"),(246,284,"#bc2929"),(188,245,"#438230")]:
            d.rounded_rectangle((123,a,677,b),17,fill=c)
        d.chord((127,27,673,395),180,360,fill="#daa04e")
        for j in range(40):
            x,y=r.randrange(181,620),r.randrange(80,197)
            if ((x-400)/265)**2+((y-195)/164)**2<1:
                d.ellipse((x,y,x+11,y+4),fill="#ffe9ad")
    elif k==4:
        im,d=diseno("#eaecf5","#fffafe")
        for n,(s,c) in enumerate([("Preferencias","#1a202a"),("Pantalla","#329ad2"),("Sonido","#d37131"),
               ("Herramientas","#38b78d"),("Aplicaciones","#6394cf"),("Opciones avanzadas","#b45d89")]):
            y=23+n*82
            d.rounded_rectangle((27,y+4,79,y+56),14,fill=c)
            d.text((106,y+9),s,fill="#20252c",font=fuente(28,n==0))
            if n>0:
                d.rounded_rectangle((673,y+15,754,y+52),20,fill="#45ae95" if n%2 else "#999da3")
                x=734 if n%2 else 695
                d.ellipse((x-14,y+19,x+14,y+47),fill="white")
    elif k==5:
        im,d=diseno("#1a2934","#17222e")
        for n,t in enumerate(("Archivo   Editar   Ver   Herramientas","", "def area(circulo):",
                  "    radio = circulo.radio","    return pi * radio ** 2","","def doble(x):","    return 2 * x","","Resultado    1256.637061")):
            d.text((22,n*48+19),str(n+1).rjust(2),font=fuente(24),fill="#697a8c")
            d.text((84,n*48+18),t,font=fuente(26),fill="#e6c6ff" if "def " in t else "#b1ecd7")
    elif k==6:
        im,d=diseno("#725757","#322e32")
        d.rounded_rectangle((210,238,648,382),8,fill="#171b22",outline="#7b8383",width=6)
        for x in (229,620):
            d.line((x,236,x+(x-420)//3,38),fill="black",width=22)
        for x in range(254,583,38):
            d.ellipse((x,322,x+13,335),fill="#72ff74" if x%4 else "#bddd44")
        for y in range(266,288,5):
            d.line((226,y,630,y),fill="#475562",width=2)
        for j,c in enumerate(["#445ac9","#ba9241","#1d2020"]):
            d.arc((40+j*28,180,405+j*28,499),5,310,fill=c,width=12)
            d.rectangle((369+j*28,375,401+j*28,415),fill="#b1bbc4",outline="#777e82",width=3)
    elif k in (7,8):
        im,d=diseno("#221b37","#414570")
        for n in range(108):
            x,y=r.randrange(797),r.randrange(430)
            d.ellipse((x,y,x+3,y+3),fill="#f3e7ea")
        d.ellipse((482,80,725,325),fill="#a993cd")
        for y in range(457,540,27):
            for x in range(-9,845,58):
                d.rectangle((x,y,x+56,y+25),fill="#5d426f",outline="#161525")
        for x,y in [(98,332),(307,251),(629,301)]:
            d.rectangle((x,y,x+127,y+20),fill="#73c9af")
            for j in range(3):
                x0=x+15+j*39
                d.ellipse((x0,y-43,x0+18,y-18),fill="#ffce47",outline="#da9035",width=3)
        d.text((19,15),"SCORE  1500    ♥ ♥ ♥     LEVEL 3",font=fuente(29,True),fill="#fff9cd")
        d.rectangle((135,264,172,327),fill="#f96c3f")
        d.ellipse((129,251,178,291),fill="#91f6df")
        if k==8:
            otra,d=diseno("#b49c89","#d29a6d")
            d.rectangle((0,399,800,540),fill="#52372d")
            d.rectangle((342,107,446,427),fill="#4a505b")
            d.rounded_rectangle((230,397,560,443),14,fill="#2a2a3d")
            d.rounded_rectangle((115,23,685,390),16,fill="#252734")
            otra.paste(im.resize((536,323)),(132,37))
            d.polygon([(103,452),(566,452),(632,532),(39,532)],fill="#272a32")
            for y in range(460,523,16):
                for x in range(113,547,24):
                    d.rectangle((x,y,x+19,y+12),fill="#5c6771")
            d.ellipse((672,442,735,528),fill="#242835")
            im=otra
    elif k==9:
        im,d=diseno("#6f6b6c","#4b5c62")
        d.rectangle((168,0,638,540),fill="#f8f6df")
        for j in range(16,525,29):
            d.line((170,j,634,j),fill="#a2c3d6",width=2)
        d.line((225,0,225,540),fill="#ff817e",width=2)
        for j,t in enumerate(("Funciones", "f(x) = x + 1", "g(x) = 2x", "Matemáticas", "puntos de corte")):
            d.text((247,26+56*j),t,font=fuente(28,True),fill="#244778")
        d.line((279,333,279,511,544,511),fill="#274964",width=4)
        d.line((279,481,544,336),fill="#ae626a",width=6)
    elif k==10:
        im,d=diseno("#536b83","#3a4147")
        d.rounded_rectangle((80,67,720,474),27,fill="#eadbb0")
        d.rectangle((98,103,699,145),fill="#334e63")
        d.text((116,109),"DOCUMENTO DE IDENTIDAD",font=fuente(25,True),fill="#fcf5e1")
        d.rectangle((120,170,306,414),fill="#b4c6ce")
        d.ellipse((161,201,267,337),fill="#967760")
        d.ellipse((135,324,281,421),fill="#475578")
        for i,t in enumerate(("PRUEBA FICTICIA","NO VÁLIDO","Apellidos","EJEMPLO","DNI 00000000X")):
            d.text((338,172+i*50),t,fill="#242b33",font=fuente(26,i<2))
    elif k==11:
        im,d=diseno("#9caeec","#fae7ad")
        for x,y,col in [(95,145,"#216375"),(336,94,"#804647"),(598,139,"#d78044")]:
            d.ellipse((x-112,y+85,x+136,701),fill=col)
            d.ellipse((x-73,y-85,x+92,y+100),fill="#483226")
            d.ellipse((x-59,y-45,x+89,y+104),fill="#c3906b")
            for a in (x-21,x+46):
                d.ellipse((a-7,y+6,a+7,y+18),fill="#342724")
            d.arc((x-15,y+33,x+42,y+71),15,166,fill="#743d40",width=5)
    elif k==12:
        im,d=diseno("#74b7bd","#0b6d6f")
        d.ellipse((57,77,739,468),fill="#5cb888")
        d.ellipse((109,170,669,390),fill="#237851")
        for x in (217,530):
            d.ellipse((x-91,60,x+91,249),fill="#f4f3ea")
            d.ellipse((x-51,117,x+18,191),fill="#28262c")
        d.text((400,405),"YO UN LUNES",anchor="mm",font=fuente(68,True),fill="white",stroke_width=5,stroke_fill="black")
    elif k==13:
        im,d=diseno("#ebca93","#9b5b40")
        d.ellipse((51,200,734,567),fill="#b99365")
        d.ellipse((124,83,625,507),fill="#e8d4a9")
        for x in (142,618):
            d.ellipse((x-97,38,x+108,348),fill="#6b402a")
        for x in (282,488):
            d.ellipse((x-29,201,x+16,244),fill="#221b1d")
        d.ellipse((303,275,457,465),fill="#262122")
        d.ellipse((331,387,424,523),fill="#d65167")
        d.ellipse((255,273,508,396),fill="#fcf0d7")
        d.ellipse((330,264,425,330),fill="#272329")
    elif k==14:
        im,d=diseno("#5aa7d9","#e8ecca")
        d.rectangle((0,271,800,540),fill="#6caace")
        d.ellipse((89,226,653,407),fill="#a97545")
        d.ellipse((188,245,518,353),fill="#846242")
        d.ellipse((432,114,606,316),fill="#114134")
        d.ellipse((512,169,537,195),fill="#111310")
        d.polygon([(586,185),(719,213),(581,236)],fill="#e59f31")
        d.line((452,281,578,281),fill="#f2efe7",width=9)
    elif k==15:
        im,d=diseno("#d8e6e5","#a6c2b2")
        d.polygon([(442,327),(215,496),(376,222)],fill="#173c67")
        d.ellipse((271,133,511,399),fill="#42afcb")
        d.ellipse((302,39,520,241),fill="#edf5f5")
        d.ellipse((422,86,448,112),fill="#171d27")
        d.polygon([(477,132),(540,162),(503,205)],fill="#c59431")
        d.ellipse((393,151,430,185),fill="#3e4499")
        for j in range(6):
            d.arc((304,51+j*12,391,120+j*12),80,168,fill="#1d2735",width=5)
            d.arc((262,164+j*21,382,259+j*21),60,198,fill="#151e28",width=8)
        for x in (416,453):
            d.line((x,375,x,417,x+15,417),fill="#b49483",width=9)
        d.line((0,414,800,427),fill="#674a34",width=16)
    else:
        raise ValueError(k)
    return im

if __name__=="__main__":
    from calidad import ejecutar,Laboratorio,etiqueta,sys
    with Laboratorio(sys.argv[1]) as l:
        for i in range(16):
            escena_prueba(i).save(l.fotos/etiqueta(i))
        ejecutar(l,"evaluar")
