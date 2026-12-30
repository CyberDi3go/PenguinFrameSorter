"""Ilustraciones de ensayo construidas localmente. No contienen fotografías ni ficheros externos."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageColor
from pathlib import Path
from math import cos,sin,pi
import random,io,os,math

def fuente(n,b=False):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if b else "")+".ttf",n)
def rgb(a):
    return ImageColor.getrgb(a) if isinstance(a,str) else a
def mezclar(a,b,t):
    t=min(1,max(0,t))
    return tuple(round(x*(1-t)+y*t) for x,y in zip(rgb(a),rgb(b)))
def base(a,b):
    im=Image.new("RGB",(800,540))
    d=ImageDraw.Draw(im)
    for y in range(540):
        d.line((0,y,800,y),fill=mezclar(a,b,y/540))
    return im
def esfera(d,x,y,w,h,a,b,brillo=.12):
    for i in range(48,0,-1):
        q=i/48
        cx=x-(1-q)*brillo*w
        cy=y-(1-q)*brillo*h
        d.ellipse((cx-w*q,cy-h*q,cx+w*q,cy+h*q),fill=mezclar(b,a,q*q))

def sierra(n):
    r=random.Random(274+n)
    paletas=[("#23598d","#ffd399","#619a98","#28576b","#122e49","#1e647a"),
             ("#a44662","#ffbf79","#db855b","#ab5a65","#45314b","#c8715f"),
             ("#8fc2d1","#ecedc2","#b5c29a","#638b78","#153f39","#427d75")]
    cielo,sol,c1,c2,c3,agua=paletas[n%3]
    im=base(cielo,sol)
    d=ImageDraw.Draw(im)
    x=r.randrange(110,680)
    d.ellipse((x-47,120,x+47,214),fill="#fff2b5")
    for j,c in enumerate((c1,c2,c3)):
        for t in range(-50,980,110):
            altura=r.randrange(106,198)+j*63
            d.polygon([(t-194,347),(t,altura),(t+204,348)],fill=c)
            if j==0:
                d.polygon([(t-56,altura+48),(t,altura),(t+61,altura+51),(t+27,altura+37),(t+4,altura+53),(t-29,altura+36)],fill="#fff8d8")
    d.rectangle((0,343,800,540),fill=agua)
    for i in range(1250):
        xx=r.randrange(800)
        yy=r.randint(344,540)
        ag=sol if abs(x-xx)<(yy-300)/3 else c1
        d.line((xx,yy,xx+r.randrange(3,62),yy),fill=mezclar(agua,ag,r.random()*.72),width=r.randrange(1,3))
    for j in range(53):
        tx=r.randrange(127) if j%2 else 800-r.randrange(110)
        ty=r.randrange(380,620)
        alto=r.randrange(80,240)
        col=mezclar(c3,"#171f27",r.random()*.73)
        d.rectangle((tx-2,ty-alto,tx+2,ty),fill=col)
        for k in range(6):
            w=alto*(.05+k*.02)
            y=ty-alto+k*alto*.127
            d.polygon([(tx,y),(tx-w,y+alto*.31),(tx+w,y+alto*.31)],fill=col)
    return im
def ave(n,comun=False):
    r=random.Random(200+n)
    im=base("#b0d1bf" if not comun else "#9cbab3","#4c7658")
    d=ImageDraw.Draw(im)
    for _ in range(48):
        x,y=r.randrange(800),r.randrange(540)
        w=r.randrange(8,102)
        d.ellipse((x-w,y-w,x+w,y+w),fill=mezclar("#2b5a40","#e8eab9",r.random()))
    im=im.filter(ImageFilter.GaussianBlur(25))
    d=ImageDraw.Draw(im)
    for j in range(16):
        d.line((0,439+j,801,372+j),fill=mezclar("#c89455","#6f4a32",j/16),width=2)
    if comun:
        d.polygon([(369,295),(288,390),(138,426),(165,382)],fill="#454b5c")
        esfera(d,393,307,148,91,"#667184","#b9c9c6")
        esfera(d,487,239,60,106,"#394252","#725784")
        esfera(d,494,176,57,54,"#434e60","#6a7d8c")
        d.polygon([(533,176),(596,195),(539,201)],fill="#b5804e")
        esfera(d,510,166,13,13,"#af4926","#ef9d4c")
        d.ellipse((505,161,515,171),fill="#161518")
        for a,b in [(342,394),(402,396)]:
            d.line((a,b-19,a+17,b+16,a+37,b+16),fill="#bb685c",width=6)
        for i in range(12):
            d.ellipse((197+i*8,305-i*5,453-i*4,360-i*5),fill=mezclar("#384258","#8e979e",i/12))
        for i in range(2):
            d.line((308+i*37,289-i*14,352+i*31,351-i*16),fill="#232f3f",width=14)
    else:
        cabeza="#f3f4db" if n%4==3 else "#f5e643"
        badan="#4397c9" if n%4==3 else "#76b637"
        d.polygon([(329,264),(387,336),(149,526),(179,472)],fill="#204c52")
        d.polygon([(348,299),(369,323),(137,511)],fill="#42746c")
        for i in range(2):
            cx=381+i*54
            d.line((cx,358,cx+3,407,cx+17,416),fill="#c9ada2",width=9)
            d.arc((cx-9,392,cx+13,422),180,375,fill="#79756e",width=4)
        esfera(d,410,266,111,135,"#317746",badan)
        esfera(d,445,265,80,113,badan,mezclar(badan,"#fcffae",.34))
        d.polygon([(305,185),(419,211),(387,300),(245,400),(283,307)],fill="#6a892e")
        for i in range(9):
            x=269+i*12
            y=369-i*15
            d.rounded_rectangle((x-22,y-45,x+28,y+3),21,fill="#252e2e",outline="#d7dd94",width=4)
        esfera(d,350,230,65,68,"#687940",cabeza)
        for i in range(5):
            for j in range(4):
                x=300+j*24+(i%2)*9
                y=177+i*19
                d.arc((x,y,x+29,y+24),25,165,fill="#2c3324",width=6)
        esfera(d,438,153,95,98,mezclar(cabeza,badan,.41),cabeza)
        esfera(d,471,166,62,69,cabeza,mezclar(cabeza,"#fff9b2",.45))
        for i in range(8):
            d.arc((351+i*4,94+i*8,422+i*3,146+i*8),122,206,fill="#333628",width=5)
        esfera(d,459,139,17,17,"#dad9af","#fff9d8")
        esfera(d,460,139,13,14,"#14171b","#1a2325")
        d.ellipse((461,130,467,136),fill="white")
        d.polygon([(508,157),(545,168),(544,182),(524,212),(523,182),(500,171)],fill="#cb8937")
        esfera(d,518,158,24,12,"#4d74a4","#b5c9d0")
        for i in range(2):
            d.ellipse((504+i*16,157,510+i*16,162),fill="#304d6b")
        d.ellipse((423,186,449,210),fill="#4b4d92")
        for i in range(4):
            d.ellipse((430+i*19,217-(i-1)**2*2,440+i*19,229-(i-1)**2*2),fill="#212822")
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if n%2 else im

def guacamayo(i):
    """Three synthetic examples for the gallery, separate from the benchmark."""
    cuerpo,pecho,ala,ceja,fondo=(
        ("#408542","#f6c440","#177c87","#74b83d","#e9ce8d"),
        ("#106eac","#f8b32e","#154577","#33b28d","#99d3d9"),
        ("#c62434","#ee4330","#15599c","#ed6338","#98bd8a"),
    )[i]
    im=base(fondo,"#275457")
    d=ImageDraw.Draw(im)
    r=random.Random(310+i)
    for _ in range(54):
        x,y=r.randrange(800),r.randrange(540)
        h=r.randint(55,172)
        d.ellipse((x-42,y-h,x+42,y+h),fill=mezclar("#225948",fondo,r.random()))
    im=im.filter(ImageFilter.GaussianBlur(24))
    d=ImageDraw.Draw(im)
    d.line((-20,493,826,355),fill="#63452f",width=34)
    d.line((-20,480,826,342),fill="#b0804d",width=10)
    for j in range(4):
        d.polygon([(318+j*24,277),(388+j*7,322),(72+j*26,531-j*6)],fill=mezclar(ala,cuerpo,j*.27))
    for x in (385,457):
        d.line((x,318,x,407-(x-385)//6),fill="#544644",width=15)
        for j in range(3):
            y=407-(x-385)//6
            d.arc((x+j*7-13,y-12,x+j*7+6,y+14),174,355,fill="#453f3b",width=6)
    esfera(d,416,249,125,146,cuerpo,pecho)
    esfera(d,464,232,81,118,pecho,mezclar(pecho,"#fff4c4",.23))
    esfera(d,358,203,95,96,ala,cuerpo)
    for j in reversed(range(6)):
        x=268+j*18
        y=177+j*16
        d.polygon([(x,y),(x+84,y+13),(x+49,y+81),(147+j*24,431-j*6)],fill=mezclar(ala,"#53a7cc",j*.097))
    for j in reversed(range(5)):
        x,y=269+j*23,154+j*11
        d.ellipse((x,y,x+62,y+108),fill=mezclar("#f4ca36" if i!=1 else "#229cba",cuerpo,j*.11))
    esfera(d,364,158,88,66,cuerpo,mezclar(cuerpo,ceja,.33))
    esfera(d,457,138,101,103,cuerpo,ceja)
    esfera(d,499,146,69,67,"#e2dac7","#fffbec")
    for j in range(3):
        d.arc((446,121+j*15,528,163+j*13),22,169,fill=mezclar(cuerpo,"#53423b",.45),width=3)
    esfera(d,507,119,20,20,"#97753d","#f0c741")
    d.ellipse((495,107,519,131),fill="#142329")
    d.ellipse((498,109,505,116),fill="#fffdf3")
    d.ellipse((535,144,607,222),fill="#131f2a")
    d.pieslice((531,103,655,255),161,338,fill="#242732")
    d.polygon([(536,174),(570,133),(644,146),(652,179),(643,218),(620,246),(610,205),(579,184)],fill="#242732")
    d.arc((548,114,641,215),217,349,fill="#70737a",width=6)
    d.ellipse((558,140,569,147),fill="#111719")
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if i==1 else im

def can(n,otro=False,persona=False):
    r=random.Random(400+n)
    im=base("#b7cda5","#5d8649") if n%3!=1 else base("#80aebf","#ead0a1")
    d=ImageDraw.Draw(im)
    for _ in range(350):
        x,y=r.randrange(800),r.randrange(540)
        w=r.randrange(4,58)
        d.ellipse((x-w,y-w,x+w,y+w),fill=mezclar("#346744","#efddad",r.random()))
    im=im.filter(ImageFilter.GaussianBlur(24))
    d=ImageDraw.Draw(im)
    if persona:
        humano(d,207,167,.82,n)
    x=512 if persona else 400+r.randint(-29,29)
    y=212+r.randint(-14,28)
    a,b,c=("#25232c","#525159","#e1a674") if otro else ("#9f522b","#df9d58","#ffddb0")
    esfera(d,x,y+275,183,224,a,b)
    esfera(d,x,y+259,91,178,b,c)
    d.rounded_rectangle((x-145,y+132,x+145,y+169),17,fill="#188782")
    d.ellipse((x-23,y+156,x+23,y+202),fill="#d0973b",outline="#fddb85",width=5)
    for j in (-1,1):
        if otro:
            d.polygon([(x+j*23,y-109),(x+j*170,y-196),(x+j*139,y-10)],fill=a)
            d.polygon([(x+j*74,y-96),(x+j*149,y-165),(x+j*123,y-48)],fill="#a77463")
        else:
            esfera(d,x+j*146,y+3,67,133,"#713725",a)
            for i in range(18):
                dx=j*int(r.randint(158,191))
                d.arc((x+dx-12,y-50+i*3,x+dx+16,y+71+i*3),28,162,fill="#b46736",width=2)
    esfera(d,x,y,157,160,a,b)
    esfera(d,x,y-19,145,131,b,mezclar(b,c,.55))
    for j in (-1,1):
        dx=x+j*69
        d.arc((dx-37,y-71,dx+35,y-30),192,348,fill=c,width=11)
        esfera(d,dx,y-20,28,31,a,"#3e2d25")
        esfera(d,dx,y-18,21,24,"#14141a","#412813")
        d.ellipse((dx-11,y-32,dx-1,y-22),fill="white")
    d.ellipse((x-68,y+57,x+68,y+139),fill="#3e2c29")
    d.rounded_rectangle((x-34,y+93,x+34,y+167),29,fill="#e77d79")
    d.line((x,y+111,x,y+145),fill="#9a5954",width=3)
    for j in (-1,1):
        esfera(d,x+j*37,y+65,62,47,mezclar(b,c,.74),c)
        for i in range(9):
            dx=x+j*(37+r.randrange(35))
            dy=y+61+r.randrange(24)
            d.ellipse((dx,dy,dx+2,dy+2),fill=a)
    esfera(d,x,y+33,51,31,"#1b1b1b","#443b32")
    for j in (-1,1):
        d.ellipse((x+j*22-10,y+30,x+j*22+10,y+43),fill="#0b1011")
    d.ellipse((x-13,y+15,x+19,y+20),fill="#8b817a")
    return im
def humano(d,x,y,f,n):
    p="#bf7856" if n%2 else "#dfac83"
    c="#2d2327"
    def E(dx,dy,w,h,col):
        d.ellipse((x+(dx-w)*f,y+(dy-h)*f,x+(dx+w)*f,y+(dy+h)*f),fill=col)
    E(0,359,237,226,"#43778a")
    d.rectangle((x-48*f,y+101*f,x+48*f,y+184*f),fill=mezclar(p,c,.2))
    E(0,-29,132,161,c)
    E(0,0,120,143,p)
    for j in (-1,1):
        E(j*118,14,12,30,p)
        E(j*43,-9,24,11,"#efede7")
        E(j*43,-9,11,11,"#42291f")
        E(j*43,-10,6,6,"#151618")
        E(j*42,-13,2,2,"white")
        d.line((x+(j*40-26)*f,y-38*f,x+(j*40+24)*f,y-40*f),fill=c,width=7)
    d.line((x+2*f,y,x-9*f,y+32*f,x+8*f,y+36*f),fill=mezclar(p,c,.29),width=4)
    d.arc((x-49*f,y+28*f,x+49*f,y+86*f),8,172,fill="#9e4945",width=7)
    E(-21,-120,108,49,c)

def pantalla(n,juego=False):
    r=random.Random(920+n)
    fondo="#242334" if n%2 else "#182738"
    if juego:
        im=base("#2676b9","#f3bd72")
        d=ImageDraw.Draw(im)
        for k in range(10):
            x=k*93
            h=r.randint(70,209)
            d.polygon([(x-158,270),(x,h),(x+179,271)],fill="#384077")
            d.polygon([(x-158,270),(x,h),(x-34,268)],fill="#825395")
        d.rectangle((0,260,800,540),fill="#579945")
        for i in range(-10,10):
            d.line((400+i*47,260,380+i*165,540),fill="#9dc14f",width=3)
        for i in (0,10,26,52,89,145,250):
            d.line((0,260+i,800,260+i),fill="#9dc14f",width=3)
        for i in range(11):
            x=r.randint(89,730)
            y=r.randint(175,256)
            d.rectangle((x,y,x+14,y+88),fill="#694938")
            d.polygon([(x-58,y+30),(x+7,y-50),(x+65,y+30)],fill="#285952")
            d.polygon([(x-42,y-10),(x+7,y-80),(x+48,y-10)],fill="#238470")
        d.rectangle((370,294,430,409),fill="#6346b1")
        d.rectangle((348,301,453,352),fill="#4a3792")
        d.rectangle((366,245,434,309),fill="#e1c66c")
        d.rectangle((380,256,426,275),fill="#573e37")
        d.line((442,334,519,237),fill="#dad7f4",width=14)
        d.line((459,336,427,309),fill="#deb051",width=11)
        for i in range(6):
            xi=24+i*36
            d.polygon([(xi,30),(xi+7,22),(xi+16,27),(xi+23,22),(xi+30,30),(xi+16,49)],fill="#f8555b",outline="white",width=2)
        d.rounded_rectangle((24,57,267,69),3,fill="#0b394c")
        d.rectangle((28,59,228,67),fill="#71d5ed")
        d.ellipse((668,15,780,127),fill="#8d9675",outline="#2a2a3a",width=5)
        d.polygon([(696,89),(717,36),(740,79)],fill="#f5db88")
        d.text((400,27),"LEVEL  0"+str(n%9+1),font=fuente(28,True),anchor="ma",fill="white",
               stroke_width=2,stroke_fill="#271e4e")
        for j in range(7):
            x=234+j*49
            d.rectangle((x,468,x+44,515),fill="#2c3d4c",outline="#f3d16f" if j==2 else "#f5ffff",width=3)
            d.ellipse((x+10,480,x+32,500),fill=r.choice(("#7fcfd1","#97c55e","#e05657")))
        return im
    im=Image.new("RGB",(800,540),fondo)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,800,40),fill="#434456")
    for x,k in enumerate(("Archivo","Editar","Ver","Buscar","Ayuda")):
        d.text((16+x*83,11),k,font=fuente(15),fill="#ebeef4")
    d.rectangle((0,42,174,539),fill="#141923")
    for i,k in enumerate(("Inicio","Eventos","Ajustes","Calidad","Etiquetas","Medios","Cambios")):
        y=75+i*45
        d.rounded_rectangle((14,y,30,y+14),3,fill="#7dcbda" if i==n%7 else "#868797")
        d.text((46,y-3),k,font=fuente(16),fill="white")
    d.text((199,74),"Resumen de la semana",font=fuente(29,True),fill="white")
    for i in range(3):
        x=206+190*i
        d.rounded_rectangle((x,145,x+172,238),10,fill="#354559")
        d.text((x+20,159),("Listos","Total","Nuevos")[i],font=fuente(14),fill="#c9d2fa")
        d.text((x+20,191),str(r.randrange(130,236)),font=fuente(22,True),fill="white")
    d.rounded_rectangle((206,261,759,499),10,fill="#2c3b4a")
    for i in range(13):
        x=232+39*i
        d.rounded_rectangle((x,r.randrange(291,455),x+27,460),6,fill="#7aceda" if i%2 else "#85c19a")
    return im

def setup(n,juego=False):
    im=base("#223147","#997599" if n%2 else "#6c959b")
    d=ImageDraw.Draw(im)
    d.rectangle((0,385,800,540),fill="#594235")
    for i in range(10):
        d.line((0,385+i*16,800,385+i*16),fill="#473324",width=2)
    d.ellipse((86,407,735,519),fill="#211e27")
    d.rounded_rectangle((161,394,489,415),9,fill="#0a111a")
    d.rectangle((302,300,374,408),fill="#111727")
    d.rounded_rectangle((50,39,602,357),13,fill="#11161e",outline="#4a505b",width=4)
    pantalla_real=pantalla(n,True) if juego else sierra(n)
    im.paste(pantalla_real.resize((528,281)),(62,52))
    d.ellipse((576,341,583,348),fill="#54dec0")
    d.rounded_rectangle((629,58,774,413),9,fill="#151622",outline="#484454",width=4)
    for j in range(3):
        x=703
        y=128+j*105
        d.ellipse((x-48,y-48,x+48,y+48),fill="#35304a",outline=("#a374ee","#5bb1e0","#72e3c1")[j],width=7)
        for i in range(6):
            a=pi*i/3
            d.polygon([(x,y),(x+36*cos(a),y+36*sin(a)),(x+26*cos(a+.8),y+26*sin(a+.8))],fill="#121627")
    d.rectangle((121,425,534,498),fill="#111520")
    for j in range(5):
        for i in range(19):
            x=127+i*21
            y=429+j*14
            d.rounded_rectangle((x,y,x+18,y+11),2,fill="#34384e",outline=mezclar("#855aff","#30ccc9",i/19))
    d.ellipse((591,427,638,488),fill="#989bac",outline="#1c2539",width=3)
    d.line((613,430,616,390,623,374,632,374),fill="#0f1825",width=3)
    return im

def papel(n,privada=False):
    im=base("#91765c","#413432")
    d=ImageDraw.Draw(im)
    d.rectangle((158,28,655,514),fill="#4e3d34")
    d.rectangle((150,20,647,506),fill="#fffcec")
    d.text((184,64),"INFORME MÉDICO" if privada else "APUNTES",fill="#202c39",font=fuente(29,True))
    d.text((185,123),"PACIENTE FICTICIO" if privada else "Geometría en el aula",fill="#323744",font=fuente(21))
    d.line((185,161,610,161),fill="#1b4e79",width=3)
    if privada:
        d.text((185,201),"HOSPITAL    RECETA",fill="#31373b",font=fuente(23))
        d.text((185,239),"Datos de ensayo",fill="#31373b",font=fuente(18))
    else:
        d.polygon([(215,273),(308,186),(384,274)],outline="#c46147",width=3)
        d.ellipse((456,183,545,272),outline="#519ccf",width=3)
    for i in range(8):
        d.line((185,315+i*18,609-int(i%3)*47,315+i*18),fill="#8799a6",width=2)
    d.text((533,468),str(n+1),font=fuente(18),fill="#7697a7")
    return im.rotate((n%7-3)*2.1,Image.Resampling.BICUBIC,fillcolor="#6f5344")
def plato(n):
    im=base("#c18f62","#7e4637")
    d=ImageDraw.Draw(im)
    d.ellipse((168,37,652,524),fill="#5e3a32")
    esfera(d,400,270,237,237,"#c6c7cb","#faf9f2")
    d.ellipse((189,59,611,481),outline="#9aaca7",width=3)
    esfera(d,400,270,181,181,"#e39846","#eece74")
    d.ellipse((230,100,570,440),fill="#b93322")
    d.ellipse((239,109,561,431),fill="#f8c575")
    r=random.Random(n)
    for i in range(26):
        a=r.random()*6.28
        k=math.sqrt(r.random())*131
        x=400+cos(a)*k
        y=270+sin(a)*k
        if n%2:
            d.ellipse((x-24,y-24,x+24,y+24),fill="#b52d1f",outline="#ba4733",width=3)
        else:
            d.ellipse((x-23,y-23,x+23,y+23),fill="#f8edd3")
            d.ellipse((x-14,y-14,x+17,y+14),fill="#bb3832",outline="#df7563",width=4)
        d.ellipse((x-3,y-3,x+4,y+9),fill="#36621d")
    for a in range(4):
        b=a*pi/4+.2
        d.line((400-175*cos(b),270-175*sin(b),400+175*cos(b),270+175*sin(b)),fill="#ac602a",width=4)
    return im
def escena(tipo,n):
    if tipo=="paisaje": return sierra(n)
    if tipo=="loro": return ave(n)
    if tipo=="ave": return ave(n,True)
    if tipo=="perro": return can(n,True)
    if tipo=="mascota": return can(n)
    if tipo=="familia": return can(n,False,True)
    if tipo=="pantalla": return pantalla(n)
    if tipo=="setup": return setup(n)
    if tipo=="partida": return pantalla(n,True)
    if tipo=="monitor": return setup(n,True)
    if tipo=="apuntes": return papel(n)
    if tipo=="privada": return papel(n,True)
    if tipo=="comida": return plato(n)
    if tipo=="meme":
        im=can(n,True)
        d=ImageDraw.Draw(im)
        for y,t in [(12,"CUANDO ES VIERNES"),(451,"Y HAY PASEO")]:
            d.text((400,y),t,font=fuente(57,True),anchor="ma",fill="white",stroke_width=5,stroke_fill="#111215")
        return im
    if tipo=="persona":
        im=base("#7aa8aa","#eddd8d")
        humano(ImageDraw.Draw(im),403,227,1.19,n)
        return im
    raise ValueError(tipo)

TEMAS=("paisaje","loro","ave","perro","mascota","persona","familia","pantalla",
        "setup","partida","monitor","apuntes","privada","comida","meme")

def jpeg_sintetico(tipo,n):
    im=escena(tipo,n)
    out=io.BytesIO()
    im.save(out,"JPEG",quality=95)
    return out.getvalue()

def mosaico():
    im=Image.new("RGB",(1200,1220),"#15312e")
    for i,nombre in enumerate(TEMAS):
        img=escena(nombre,7+i).resize((390,240),Image.Resampling.LANCZOS)
        im.paste(img,(i%3*400+5,i//3*244+2))
    im.save("build/muestras.png")
if __name__=="__main__":
    mosaico()
