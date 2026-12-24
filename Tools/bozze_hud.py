"""Bozze della HUD sopra gli scatti del gioco, per provarla senza Unity: Docs/Salento/hud/bozza_1..4.jpg.

  python3 Tools/bozze_hud.py            Serve: pip install numpy pillow opencv-python-headless

Le misure sono in pixel a 1920x1080 e sono quelle da riportare in MissionHUD.cs e SalentoMinimap.cs (u = altezza / 1080).
"""
import json,math,os
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',''); SAL=R+'Assets/Salento/Resources/Salento/'; H_=SAL+'Hud/'; F=R+'Tools/sorgenti/hud/caratteri/'
META=json.load(open(H_+'scritte.json')); AT=Image.open(H_+'scritte.png').convert('RGBA'); LET={chr(l['c']):l for l in META['lettere']}; CP={c['c']:c['v'] for c in META['coppie']}
TUFO=(255,219,146); PANNA=(250,240,218); ROSSO=(240,92,70); VERDE=(150,214,110); AZZ=(120,190,255)
def tinta(im,c):
    a=np.asarray(im,np.float32); a=a.copy(); a[...,:3]*=np.array(c)/255; return Image.fromarray(a.astype(np.uint8))
def tufo(im,t,x,y,cap,col=TUFO,al=0,alfa=1,passo=0):
    """y = piede delle lettere; al 0 sinistra .5 centro 1 destra"""
    em=cap/META['alto']; pen=0; pos=[]
    for i,c in enumerate(t):
        l=LET.get(c); 
        if not l: continue
        if i: pen+=CP.get(t[i-1]+c,0)*em
        pos.append((l,pen)); pen+=l['a']*em+passo
    x0=x-al*pen; k=em/META['corpo']
    for giro in (0,1):
        for l,p in pos:
            if 'w' not in l: continue
            oy=0 if giro==0 else META['alta']
            g=AT.crop((l['x'],l['y']+oy,l['x']+l['w'],l['y']+oy+l['h']))
            g=tinta(g,(14,9,6) if giro==0 else col)
            w,h=max(1,round(l['w']*k)),max(1,round(l['h']*k)); g=g.convert('RGBa').resize((w,h),Image.LANCZOS).convert('RGBA')
            if alfa<1: g.putalpha(g.getchannel('A').point(lambda v:int(v*alfa)))
            im.alpha_composite(g,(max(0,round(x0+p+l['sx']*em)),max(0,round(y-l['sy']*em))))
    return pen
def testo(im,parti,x,y,al=0,b=3):
    """parti = [(testo,file,corpo,colore)] su una riga; y = riga di base"""
    d=ImageDraw.Draw(im); fs=[(t,ImageFont.truetype(F+f,s),c) for t,f,s,c in parti]; w=sum(f.getlength(t) for t,f,c in fs); px=x-al*w
    for t,f,c in fs: d.text((px,y+1),t,font=f,fill=(12,8,6,255),stroke_width=b,stroke_fill=(12,8,6,255),anchor='ls'); px+=f.getlength(t)
    px=x-al*w
    for t,f,c in fs: d.text((px,y),t,font=f,fill=c+(255,),anchor='ls'); px+=f.getlength(t)
    return w
B='BarlowSemiCondensed-Bold.ttf'; SB='BarlowSemiCondensed-SemiBold.ttf'; IT='BarlowSemiCondensed-MediumItalic.ttf'; SC='OleoScript-Bold.ttf'
def sopra(im,disegna,box,s=4):
    x,y,w,h=[int(v) for v in box]; l=Image.new('RGBA',(w*s,h*s)); disegna(ImageDraw.Draw(l),s); im.alpha_composite(l.convert('RGBa').resize((w,h),Image.LANCZOS).convert('RGBA'),(x,y))
def radar(im,mx,mz,gradi,vista,cx,cy,dia,paese='galatina',segni=(),via=(),luce=None):
    info=json.load(open(SAL+'Minimappa/minimappa.json')); p=[q for q in info['paesi'] if q['id']==paese][0]
    t=Image.open(SAL+f'Minimappa/paese_{paese}.png').convert('RGB'); k=t.width/p['size']; r=dia/2*.735; s=4; n=int(r*2*s)
    px=(mx-p['minX'])*k; py=(p['minZ']+p['size']-mz)*k; m=vista/2/r*k/s   # pixel mappa per pixel uscita
    a=math.radians(gradi); 
    f=lambda ux,uy:(px+(ux*math.cos(a)-uy*math.sin(a))*m, py+(ux*math.sin(a)+uy*math.cos(a))*m)
    M=(m*math.cos(a),-m*math.sin(a),px-(n/2)*m*math.cos(a)+(n/2)*m*math.sin(a),m*math.sin(a),m*math.cos(a),py-(n/2)*m*math.sin(a)-(n/2)*m*math.cos(a))
    q=t.transform((n,n),Image.AFFINE,M,Image.BICUBIC).convert('RGBA')
    def sch(X,Z):
        dx,dy=(X-mx),-(Z-mz); c,sn=math.cos(-a),math.sin(-a); return ((dx*c-dy*sn)*(2*r/vista),(dx*sn+dy*c)*(2*r/vista))
    d=ImageDraw.Draw(q)
    if via:
        pt=[((sch(*v)[0]+r)*s,(sch(*v)[1]+r)*s) for v in via]
        for w,c in((9*s,(60,20,90,255)),(6*s,(176,74,235,255))):
            d.line(pt,fill=c,width=w,joint='curve')
    # velo scuro ai bordi, come la pelle del tamburo in ombra sotto il legno
    yy,xx=np.mgrid[0:n,0:n]; rr=np.hypot(xx-n/2,yy-n/2)/(n/2); arr=np.asarray(q,np.float32).copy(); arr[...,:3]*=(1-.42*np.clip((rr-.80)/.2,0,1)**1.5)[...,None]; arr[...,3]=np.clip((1-rr)*n/2,0,1)*255
    q=Image.fromarray(arr.astype(np.uint8)).resize((round(r*2),)*2,Image.LANCZOS); im.alpha_composite(q,(round(cx-r),round(cy-r)))
    T=Image.open(H_+'tamburello.png').resize((dia,dia),Image.LANCZOS); im.alpha_composite(T,(round(cx-dia/2),round(cy-dia/2)))
    ic=json.load(open(SAL+'Mappa/icone.json')); fo=Image.open(SAL+'Mappa/icone.png').convert('RGBA')
    for nome,col,X,Z,lato in segni:
        ex,ey=sch(X,Z); dd=math.hypot(ex,ey); lim=r*.90
        if dd>lim: ex*=lim/dd; ey*=lim/dd
        i=ic['nomi'].index(nome); g=fo.crop((i%8*64,i//8*64,i%8*64+64,i//8*64+64)).resize((int(lato*.72),)*2,Image.LANCZOS)
        def cer(D,s,lato=lato,col=col): D.ellipse((0,0,(lato+6)*s-1,(lato+6)*s-1),fill=(12,8,6,255)); D.ellipse((2.2*s,2.2*s,(lato+3.8)*s,(lato+3.8)*s),fill=(255,255,255,255)); D.ellipse((4*s,4*s,(lato+2)*s,(lato+2)*s),fill=col+(255,))
        sopra(im,cer,(cx+ex-lato/2-3,cy+ey-lato/2-3,lato+6,lato+6)); im.alpha_composite(g,(round(cx+ex-lato*.36),round(cy+ey-lato*.36)))
    def fr(D,s):
        for g,c in((0,(12,8,6,255)),(3.2,(255,255,255,255))): D.polygon([(17*s,(0+g*1.6)*s),((33-g*1.05)*s,(38-g)*s),(17*s,(30-g*.9)*s),((1+g*1.05)*s,(38-g)*s)],fill=c)
    sopra(im,fr,(cx-17,cy-20,34,40))
    # il nord gira sul legno
    nx,ny=math.sin(-a),-math.cos(-a); rn=dia/2*.80; tufo(im,'N',cx+nx*rn,cy+ny*rn+11,22,PANNA,.5)
def stato(im,W,arma,ora,vita,soldi,stelle=0,fuga=False,u=1.,scia=0,delta=None):
    x1=W-40*u; bw=268*u; x0=x1-bw; y=34*u
    ic=Image.open(H_+f'arma_{arma}.png'); l=round(168*u); ic=ic.convert('RGBa').resize((l,l),Image.LANCZOS).convert('RGBA'); im.alpha_composite(ic,(round(x0-l-16*u),round(y-14*u)))
    tufo(im,ora,x1,y+38*u,38*u,PANNA,1)
    yb=y+54*u; hb=24*u
    def barra(D,s):
        w,h=bw,hb; D.rounded_rectangle((0,0,w*s-1,h*s-1),7*u*s,fill=(14,9,6,255)); b=4*u
        D.rounded_rectangle((b*s,b*s,(w-b)*s,(h-b)*s),4*u*s,fill=(74,18,14,255)); iw=w-2*b
        if scia: D.rounded_rectangle((b*s,b*s,(b+iw*(vita+scia))*s,(h-b)*s),4*u*s,fill=(255,214,150,255))
        D.rounded_rectangle((b*s,b*s,(b+iw*vita)*s,(h-b)*s),4*u*s,fill=(196,40,30,255))
        D.rounded_rectangle((b*s,b*s,(b+iw*vita)*s,(b+(h-2*b)*.42)*s),3*u*s,fill=(232,86,64,255))
    sopra(im,barra,(x0,yb,bw,hb))
    ys=yb+hb+14*u+46*u; tufo(im,'€'+f'{soldi:,}'.replace(',','.'),x1,ys,46*u,TUFO,1)
    if delta: tufo(im,delta,x1,ys+44*u,30*u,VERDE if delta[0]=='+' else ROSSO,1)
    if stelle:
        for i in range(5): tufo(im,'★',x1-(4-i)*50*u,ys+58*u,45*u,(TUFO if i<stelle else (70,62,56)),1,1 if i<stelle else .75)
def tasto(im,k,x,yc,h=38):
    f=ImageFont.truetype(F+B,int(h*.74)); w=max(h,int(f.getlength(k)+h*.5))
    def D_(D,s):
        D.rounded_rectangle((0,0,w*s-1,(h+5)*s-1),9*s,fill=(14,9,6,255)); D.rounded_rectangle((3*s,3*s,(w-3)*s,(h+2)*s),7*s,fill=(176,146,100,255)); D.rounded_rectangle((3*s,3*s,(w-3)*s,(h-3)*s),7*s,fill=(250,238,210,255))
    sopra(im,D_,(x,yc-h/2,w,h+5)); ImageDraw.Draw(im).text((x+w/2,yc),k,font=f,fill=(40,24,14,255),anchor='mm'); return w
def invito(im,k,t,cx,yc,corpo=33):
    f=ImageFont.truetype(F+B,corpo); g=ImageFont.truetype(F+B,28); w=max(38,g.getlength(k)+19)+14+f.getlength(t); x=cx-w/2; a=tasto(im,k,int(x),yc); testo(im,[(t,B,corpo,(255,255,255))],x+a+14,yc+corpo*.36)
def quadrante(im,cx,cy,r,kmh,mas=220,stato_=1.):
    n=int(r*2+12)
    def D_(D,s):
        c=n/2*s; q=lambda rr,f:D.ellipse((c-rr*s,c-rr*s,c+rr*s,c+rr*s),fill=f)
        q(r+4,(14,9,6,255)); q(r,(214,206,190,255)); q(r-3.5,(150,140,124,255)); q(r-7,(14,9,6,255)); q(r-9,(38,27,20,238))
        for v in range(0,mas+1,10):
            a=math.radians(135+270*v/mas); g=v%40==0; r1=r-15; r2=r1-(15 if g else 8 if v%20==0 else 5)
            D.line([(c+math.cos(a)*r1*s,c+math.sin(a)*r1*s),(c+math.cos(a)*r2*s,c+math.sin(a)*r2*s)],fill=(236,86,64,255) if v>=180 else (250,238,210,255),width=int((3.4 if g else 2)*s))
    sopra(im,D_,(cx-n/2,cy-n/2,n,n))
    for v in range(0,mas+1,40):
        a=math.radians(135+270*v/mas); tufo(im,str(v),cx+math.cos(a)*(r-45),cy+math.sin(a)*(r-43)+7,14,PANNA,.5)
    a=math.radians(135+270*min(kmh,mas)/mas)
    def L(D,s):
        c=n/2*s; ca,sa=math.cos(a),math.sin(a); p=lambda l,o:(c+(ca*l-sa*o)*s,c+(sa*l+ca*o)*s)
        D.polygon([p(-20,-6),p(r-16,-2.4),p(r-13,0),p(r-16,2.4),p(-20,6)],fill=(14,9,6,255)); D.polygon([p(-17,-3.4),p(r-18,-.9),p(r-18,.9),p(-17,3.4)],fill=(232,66,46,255))
        D.ellipse((c-13*s,c-13*s,c+13*s,c+13*s),fill=(14,9,6,255)); D.ellipse((c-9*s,c-9*s,c+9*s,c+9*s),fill=(200,190,172,255))
    sopra(im,L,(cx-n/2,cy-n/2,n,n))
    tufo(im,str(kmh),cx,cy+r*.63,34,PANNA,.5); testo(im,[('km/h',B,17,(214,196,160))],cx,cy+r*.63+20,.5,2)
def sfondo(f,vecchi):
    a=cv2.imread(R+'Docs/Salento/'+f); k=1920/a.shape[1]
    for x,y,w,h,(sx,sy) in vecchi: a[y:y+h,x:x+w]=a[sy:sy+h,sx:sx+w]
    if k!=1: a=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_CUBIC)
    return Image.fromarray(a[...,::-1]).convert('RGBA')


def uno():
    im=sfondo('foto_officina_fuori.jpg',[(0,515,180,185,(190,515)),(530,612,215,28,(760,612)),(455,682,370,16,(455,660)),(0,703,640,17,(180,686))])
    a=np.asarray(im.convert('RGB'))[...,::-1].copy(); m=np.zeros(a.shape[:2],np.uint8); m[12:145,1520:1900]=0
    b=cv2.imread(R+'Docs/Salento/foto_officina_fuori.jpg'); mm=np.zeros(b.shape[:2],np.uint8); mm[8:94,1020:1262]=255; b2=cv2.inpaint(b,mm,5,cv2.INPAINT_TELEA)
    a[0:150,1500:1900]=cv2.resize(b2,(1920,1080),interpolation=cv2.INTER_CUBIC)[0:150,1500:1900]
    im=Image.fromarray(a[...,::-1]).convert('RGBA')
    X,Z=-322,366
    radar(im,X,Z,38,250,196,884,336,segni=[('officina',(142,68,190),X+14,Z+22,30),('mangiare',(142,68,190),X-40,Z+70,30),('missione',(240,184,20),X+170,Z+60,34)],via=[(X,Z),(X+12,Z-8),(X+60,Z-30),(X+85,Z+18),(X+140,Z+45),(X+200,Z+70)])
    stato(im,1920,0,'10:51',.82,12450)
    testo(im,[('Chiosco della villa: un vassoio e due stecche',B,34,(255,255,255))],960,62,.5)
    tufo(im,'▲',912,104,22,AZZ,.5); testo(im,[('1,2 km',B,28,(170,214,255))],930,104,0)
    invito(im,'F','Sali su Alfa Remo Giulietto',960,915)
    tufo(im,'Galatina',1872,1030,74,TUFO,1); 
    im.convert('RGB').save(R+'Docs/Salento/hud/bozza_1.jpg',quality=88)


def due():
    b=cv2.imread(R+'Docs/Salento/pr_p3_p4/04_notte_lunare.png'); m=np.zeros(b.shape[:2],np.uint8)
    for x,y,w,h in((1720,10,190,60),(1715,828,175,44),(1590,1000,320,54),(5,770,260,280),(5,1055,780,24)): m[y:y+h,x:x+w]=255
    q=cv2.resize(b,(960,540)); q=cv2.inpaint(q,cv2.resize(m,(960,540),interpolation=cv2.INTER_NEAREST),4,cv2.INPAINT_TELEA); q=cv2.resize(q,(1920,1080),interpolation=cv2.INTER_CUBIC); b[m>0]=q[m>0]
    im=Image.fromarray(b[...,::-1]).convert('RGBA')
    X,Z=-60,40
    radar(im,X,Z,-15,560,196,884,336,segni=[('mangiare',(142,68,190),X-90,Z+70,30),('pattuglia',(40,92,220),X-60,Z-170,32),('pattuglia',(224,44,38),X+120,Z-210,32),('obiettivo',(20,142,222),X+300,Z+300,34)],via=[(X,Z),(X+10,Z+60),(X+70,Z+75),(X+95,Z+190),(X+190,Z+210),(X+330,Z+330)])
    stato(im,1920,346,'02:30',.46,3180,3,scia=.10)
    testo(im,[('Porta i pasticciotti a ',B,34,(255,255,255)),('Soleto',B,34,(255,219,146)),(' prima che si freddino',B,34,(255,255,255))],960,62,.5)
    tufo(im,'▲',878,104,22,AZZ,.5); testo(im,[('3,4 km',B,28,(170,214,255))],896,104,0); tufo(im,'1:24',1066,105,27,ROSSO,.5)
    testo(im,[('Carabinieri alle calcagna',B,24,(255,150,130))],1880,316,1); testo(im,[("Sparisci dalla vista o cambia auto",SB,21,(238,230,214))],1880,344,1,2)
    quadrante(im,1748,908,132,87)
    testo(im,[('Alfa Remo 157',SC,40,(240,84,64))],1600,1000,1,4)
    testo(im,[('Radio Grecìa',SC,34,(255,219,146))],60,640,0,3); testo(im,[('Notizie con Ninetta',SB,23,(238,230,214))],60,670,0,2)
    im.convert('RGB').save(R+'Docs/Salento/hud/bozza_2.jpg',quality=88)


def tre():
    b=cv2.imread(R+'Docs/Salento/pr_p3_p4/05_temporale_salento.png'); m=np.zeros(b.shape[:2],np.uint8)
    for x,y,w,h in((1720,10,190,60),(1590,1000,320,54),(5,770,260,280),(5,1055,780,24)): m[y:y+h,x:x+w]=255
    q=cv2.inpaint(cv2.resize(b,(960,540)),cv2.resize(m,(960,540),interpolation=cv2.INTER_NEAREST),4,cv2.INPAINT_TELEA); q=cv2.resize(q,(1920,1080),interpolation=cv2.INTER_CUBIC); b[m>0]=q[m>0]
    im=Image.fromarray(b[...,::-1]).convert('RGBA')
    # fascia scura morbida dietro il titolo
    yy=np.arange(1080)[:,None]; f=np.exp(-((yy-430)/120.)**4)*.55*255; g=np.zeros((1080,1920,4),np.uint8); g[...,3]=np.repeat(f,1920,1); im.alpha_composite(Image.fromarray(g))
    X,Z=-60,40
    radar(im,X,Z,-15,300,196,884,336,segni=[('mangiare',(142,68,190),X-90,Z+70,30),('missione',(240,184,20),X+100,Z+90,34)])
    stato(im,1920,0,'06:48',.74,3380,0,delta='+€200')
    testo(im,[('Pasticciotti e bionde',SC,58,(240,84,64))],960,356,.5,5)
    tufo(im,'Missione compiuta',960,470,96,TUFO,.5)
    tufo(im,'+€200',960,540,48,VERDE,.5)
    testo(im,[('Zio Cosimo  ',B,30,(255,219,146)),('Iu indu pasticciotti. Le bionde li fàcenu cumpagnia.',B,36,(255,255,255))],960,968,.5)
    testo(im,[('Io vendo pasticciotti. Le bionde gli fanno compagnia.',IT,28,(226,216,198))],960,1010,.5)
    im.convert('RGB').save(R+'Docs/Salento/hud/bozza_3.jpg',quality=88)


def foglio():
    im=Image.new('RGBA',(1920,1300),(44,58,68,255))
    testo(im,[('Il nostro carattere: Salento Tufo',SC,54,(240,84,64))],70,90,0,4)
    tufo(im,'ABCDEFGHIJKLM',70,235,100); tufo(im,'NOPQRSTUVWXYZ',70,375,100)
    tufo(im,'0123456789 €12.450',70,505,84); tufo(im,'10:51  ★★★',1240,505,84,PANNA)
    tufo(im,'Galatina  Nardò  Santa Maria di Leuca',70,625,68); tufo(im,'Missione compiuta!  «Fòcu a l’ulivetu»',70,730,58,ROSSO)
    testo(im,[('Le armi',SC,54,(240,84,64))],70,850,0,4)
    for i,a in enumerate((0,336,346,350,352,357)): g=Image.open(H_+f'arma_{a}.png').convert('RGBa').resize((270,270),Image.LANCZOS).convert('RGBA'); im.alpha_composite(g,(70+i*300,900))
    testo(im,[('Per frasi e sottotitoli, lettere più semplici da leggere al volo: ',B,34,(255,255,255)),('Tre bar, prima cu rrìanu li vigili.',IT,34,(255,219,146))],70,1240)
    im.convert('RGB').save(R+'Docs/Salento/hud/bozza_4.jpg',quality=88)


if __name__=='__main__':
    for f in (uno,due,tre,foglio): f()
