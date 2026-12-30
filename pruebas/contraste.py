"""Panel posterior a la elección de reglas. Dibujos inéditos de laboratorio.

Six distinct interfaces, a crop and a laptop drawing per interface, plus
six unrelated physical controls. Do not select thresholds on this set.
"""
from io import BytesIO
from math import cos, sin, tau
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from arte import fuente, base


def interfaz(n):
    w,h=(392,764) if n<3 else (916,594)
    fg,bg,acento=("#e6f4ff","#191c26","#4b9bf5") if n%2 else ("#2b2b35","#f9f8f3","#e0523d")
    im=Image.new("RGB",(w,h),bg)
    d=ImageDraw.Draw(im)
    def rotulo(x,y,t,k=22,f=fg):
        d.text((x,y),t,font=fuente(k,True),anchor="mm",fill=f)
    if n<3:
        rotulo(46,19,"11:56",14)
        for i in range(4):
            d.rectangle((304+5*i,25-i*4,307+5*i,26),fill=fg)
        d.rounded_rectangle((338,14,367,26),3,outline=fg,width=2)
        d.rectangle((341,17,358,23),fill=fg)
        d.rounded_rectangle((123,h-17,w-123,h-13),2,fill=fg)
    if n==0:
        rotulo(215,151,"4 380,65",45)
        for i,t in enumerate(("C","±","%","÷","7","8","9","×","4","5","6","−","1","2","3","+","0",",","←","=")):
            x,y=54+94*(i%4),261+103*(i//4)
            d.ellipse((x-40,y-40,x+40,y+40),fill=acento if i%4==3 else "#e2e3e7")
            rotulo(x,y,t,29,"white" if i%4==3 else fg)
    elif n==1:
        rotulo(196,98,"Cronómetro",24)
        d.ellipse((27,151,364,488),outline="#393c4a",width=12)
        d.arc((27,151,364,488),-90,153,fill=acento,width=12)
        rotulo(196,321,"08:13.6",48)
        for x,t in ((109,"Vuelta"),(283,"Pausa")):
            d.rounded_rectangle((x-70,536,x+70,594),28,fill="#414859")
            rotulo(x,565,t,20)
        rotulo(197,666,"02       + 01:24.9     06:43.1",19)
        rotulo(197,708,"01       + 05:18.2     05:18.2",19)
    elif n==2:
        for i in range(14):
            x=-300+i*69
            d.line((x,46,x+291,649),fill="#ddd4be",width=19)
        for i in range(9):
            y=103+i*85
            d.line((0,y,392,y-112),fill="#c8d3c5",width=9)
        d.polygon([(0,254),(119,219),(184,370),(0,432)],fill="#95d5ab")
        d.line([(66,519),(176,478),(112,327),(341,245)],fill="#157cd1",width=12)
        for x,y in ((66,519),(341,245)):
            d.ellipse((x-16,y-16,x+16,y+16),fill=acento,outline="white",width=4)
        d.rounded_rectangle((14,63,378,126),24,fill="white")
        rotulo(196,94,"Parque del Sur",21)
        d.rounded_rectangle((0,603,392,780),36,fill="white")
        rotulo(86,663,"18 min",26)
        d.rounded_rectangle((188,648,359,705),22,fill=acento)
        rotulo(273,677,"Comenzar",20,"white")
    else:
        d.rectangle((0,0,w,45),fill="#475b71")
        for i,t in enumerate(("Archivo","Editar","Vista","Opciones","Ventana","Ayuda")):
            rotulo(58+i*103,23,t,16,"white")
        rotulo(w-76,23,"−   □   ×",19,"white")
        if n==3:
            for i,t in enumerate(("Inicio","Formas","Perfil","Datos")):
                y=74+125*i
                d.rectangle((25,y,173,y+97),outline=acento if i==1 else fg,width=2)
                rotulo(98,y+46,t,15)
            d.rectangle((201,77,886,520),fill="#fff7df")
            rotulo(539,188,"Formas básicas",40,"#263343")
            for x in (357,700):
                d.rounded_rectangle((x-74,244,x+74,408),28,fill=acento)
            d.ellipse((431,227,632,430),fill="#e5b832")
            rotulo(778,559,"Diapositiva 2 de 4",18)
        if n==4:
            for i,t in enumerate(("Medidas","Canales","Escala","Frecuencia","Registro")):
                y=97+i*71
                d.rectangle((25,y,49,y+24),fill=acento if i in (0,2) else bg,outline=fg)
                rotulo(134,y+13,t,18)
            for x in range(244,889,40):
                d.line((x,83,x,531),fill="#c1c5cf")
            for y in range(85,540,40):
                d.line((244,y,884,y),fill="#c1c5cf")
            for j,color in enumerate((acento,"#186799")):
                d.line([(x,302+int(149*sin(x/63+j*2)+33*cos(x/14))) for x in range(245,885)],
                       width=5,fill=color)
            rotulo(580,563,"Tiempo transcurrido   (s)",18)
        if n==5:
            for i,t in enumerate(("Exposición","Luces","Sombras","Tonos","Contraste","Claridad","Ruido")):
                y=104+i*68
                rotulo(761,y,t,17)
                d.line((647,y+25,877,y+25),fill="#576271",width=5)
                x=684+(i*39)%146
                d.ellipse((x-9,y+16,x+9,y+34),fill=acento)
            d.rectangle((39,80,608,518),fill="#7db5d7")
            d.ellipse((181,131,305,255),fill="#fffbc9")
            d.polygon([(39,331),(206,267),(376,336),(513,243),(608,297),(608,518),(39,518)],fill="#384757")
            d.rectangle((39,362,608,518),fill="#587998")
            rotulo(323,553,"Ajustar    |    82 %    |    Restablecer",17)
    return im


def portatil(im,n):
    mesa=base("#b3bbb2","#5c4d43")
    d=ImageDraw.Draw(mesa)
    d.rectangle((0,316,800,540),fill="#986c53")
    d.rounded_rectangle((126,52,674,388),20,fill="#212221",outline="#d4cbca",width=6)
    d.ellipse((394,60,404,70),fill="#707573")
    panel=ImageOps.pad(im,(506,282),color="#332e29")
    mesa.paste(panel,(147,78))
    d.polygon([(130,376),(670,376),(751,494),(49,494)],fill="#b1b1b6")
    for j in range(4):
        for i in range(14):
            x,y=140-j*9+(37+j)*i,388+j*16
            d.rectangle((x,y,x+29+j,y+11),fill="#222531")
    d.rectangle((309,453,486,486),outline="#6d6f70",width=2)
    d.ellipse((731,272,795,369),fill="#e8e4de")
    d.ellipse((731,267,795,303),fill="#593522",outline="#fcf5e8",width=5)
    return mesa.rotate((-1)**n*(2+n),resample=Image.Resampling.BICUBIC,
                       fillcolor="#888488").filter(ImageFilter.GaussianBlur(radius=1.1))


def objetos():
    for i in range(6):
        im=base("#e7e2ca","#967753")
        d=ImageDraw.Draw(im)
        if i==0:
            d.ellipse((199,74,601,476),fill="#fffffe",outline="#424649",width=14)
            for k in range(12):
                a=tau*k/12
                d.line((400+164*cos(a),275+164*sin(a),400+180*cos(a),275+180*sin(a)),
                       fill="#212121",width=6)
            d.line([(319,144),(400,275),(482,291)],fill="#231f21",width=9)
        if i==1:
            for j in range(10):
                for k in range(13):
                    x,y=26+58*k-15*j,43+51*j
                    d.polygon([(x,y),(x+58,y),(x+43,y+51),(x-15,y+51)],
                              fill=("#b76d42","#e8e8d2")[(j+k)%2])
        if i==2:
            d.rectangle((120,42,678,476),outline="#883722",width=21)
            for j in range(7):
                y=91+55*j
                d.line((137,y,660,y),fill="#574949",width=6)
                for k in range(8):
                    x=175+51*k+(93 if k>=j else 0)
                    d.ellipse((x-20,y-20,x+20,y+20),fill=("#b82a21","#436ac1","#71ac5b")[j%3])
        if i==3:
            d.rectangle((139,81,663,424),fill="#155c48",outline="white",width=5)
            for y,t in ((149,"Norte"),(253,"Centro"),(358,"Parque")):
                d.text((196,y),t,font=fuente(53),fill="white",anchor="lm")
                d.text((548,y),"→",font=fuente(76,True),fill="white",anchor="mm")
        if i==4:
            for j in range(7):
                for k in range(5):
                    x,y=k*193-94*(j%2),j*81
                    d.rounded_rectangle((x+4,y,x+190,y+78),11,
                                        fill=("#81473b","#a2604b","#b56e64")[(2*j+k)%3])
        if i==5:
            d.rectangle((158,29,643,511),fill="#fffdf3")
            for y in range(102,490,28):
                d.line((174,y,625,y),fill="#97b3cd",width=2)
                d.ellipse((172,y-5,182,y+5),fill="#4b392e")
            d.line((218,29,218,509),fill="#b35555",width=2)
            d.text((244,66),"Ideas",fill="#33333a",font=fuente(28))
        yield im


def contraste():
    for i in range(6):
        im=interfaz(i)
        yield "captura",im
        w,h=im.size
        b=BytesIO()
        recorte=im.crop((w//8,h//6,w-w//8,h-h//7))
        recorte.thumbnail((411,411),Image.Resampling.LANCZOS)
        recorte.save(b,"JPEG",quality=65)
        with Image.open(BytesIO(b.getvalue())) as jpeg:
            yield "recorte",jpeg.convert("RGB")
        yield "monitor",portatil(im,i)
    for im in objetos():
        yield "otra",im
