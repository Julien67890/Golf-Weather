import numpy as np,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
OUT='/home/claude/golf-weather/store/'
logo=Image.open('/home/claude/golf-weather/store/logo-golf-weather.png').convert('RGBA')
CREAM=(255,243,207);GOLD=(243,207,98)
def grad(w,h,c0,c1,glow=None):
    t=np.linspace(0,1,h)[:,None,None];a=np.array(c0)*(1-t)+np.array(c1)*t;a=np.repeat(a,w,1)
    if glow:
        yy,xx=np.mgrid[0:h,0:w];d=np.hypot((xx-glow[0])/glow[2],(yy-glow[1])/glow[2]);a=a+np.clip(1-d,0,1)[...,None]**2*np.array(glow[3])
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')
def wrap(d,txt,f,mw):
    out=[];cur=''
    for w in txt.split():
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)<=mw:cur=t
        else:out.append(cur);cur=w
    return out+[cur]
def shadow_text(im,xy,txt,f,fill,sh=6,alpha=150):
    l=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(l).text((xy[0],xy[1]+sh),txt,font=f,fill=(0,0,0,alpha));l=l.filter(ImageFilter.GaussianBlur(sh));im.alpha_composite(l)
    ImageDraw.Draw(im).text(xy,txt,font=f,fill=fill)
def dropshadow(im,layer,pos,blur=30,off=18,a=170):
    m=Image.new('RGBA',im.size,(0,0,0,0));al=layer.getchannel('A').point(lambda v:int(v*a/255));m.paste((0,0,0,255),(pos[0],pos[1]+off),al);im.alpha_composite(m.filter(ImageFilter.GaussianBlur(blur)))
def feature(lang,title,tag):
    W,H=1024,500;im=grad(W,H,(12,70,112),(7,62,34),(780,230,420,(40,70,30)))
    d=ImageDraw.Draw(im)
    for k,(y0,col) in enumerate(((345,(14,86,46)),(400,(40,128,64)),(448,(110,190,60)))):
        pts=[(0,H)]+[(x,y0+22*np.sin(x/190+k*1.7)+10*np.sin(x/77+k)) for x in range(0,W+1,16)]+[(W,H)];d.polygon(pts,fill=col+(255,))
    s=420;lg=logo.resize((s,s),Image.LANCZOS);pos=(W-s-34,(H-s)//2-8);dropshadow(im,lg,pos,22,12);im.alpha_composite(lg,pos)
    f1=ImageFont.truetype(F%'Bold',96);f2=ImageFont.truetype(F%'Medium',32)
    shadow_text(im,(58,128),'Golf',f1,CREAM,5);shadow_text(im,(58,222),'Weather',f1,CREAM,5)
    y=336
    for ln in tag.split('\n'):
        shadow_text(im,(62,y),ln,f2,GOLD,3);y+=44
    os.makedirs(OUT+lang,exist_ok=True);im.convert('RGB').save(OUT+lang+'/feature-graphic-1024x500.png',optimize=False)
def shot(loc,rl,n,head,sub):
    W,H=1080,1920;im=grad(W,H,(10,52,86),(7,60,33),(540,1000,900,(18,40,18)))
    d=ImageDraw.Draw(im);f1=ImageFont.truetype(F%'Bold',70);f2=ImageFont.truetype(F%'Medium',38)
    y=64
    for ln in wrap(d,head,f1,W-120):
        w=d.textlength(ln,font=f1);shadow_text(im,((W-w)/2,y),ln,f1,CREAM,5);y+=86
    for ln in wrap(d,sub,f2,W-160):
        w=d.textlength(ln,font=f2);d.text(((W-w)/2,y+8),ln,font=f2,fill=GOLD);y+=50
    raw=Image.open(f'raw_{rl}_{n}.png').convert('RGB');pw=800;ph=int(pw*raw.height/raw.width);raw=raw.resize((pw,ph),Image.LANCZOS)
    top=max(y+40,320);bw=10
    fr=Image.new('RGBA',(pw+2*bw,ph+2*bw),(230,190,80,255));ImageDraw.Draw(fr).rounded_rectangle((3,3,fr.width-4,fr.height-4),radius=67,fill=(8,24,14,255))
    mk=Image.new('L',(pw,ph),0);ImageDraw.Draw(mk).rounded_rectangle((0,0,pw-1,ph-1),radius=60,fill=255);fr.paste(raw,(bw,bw),mk)
    al=Image.new('L',fr.size,0);ImageDraw.Draw(al).rounded_rectangle((0,0,fr.width-1,fr.height-1),radius=70,fill=255);fr.putalpha(al)
    pos=((W-fr.width)//2,top);dropshadow(im,fr,pos,34,20);im.alpha_composite(fr,pos)
    os.makedirs(OUT+loc,exist_ok=True);im.convert('RGB').save(OUT+loc+f'/screenshot-{n}.png')
TXT={'en-US':('en','Golf Weather','Wind · Rain · 15-day forecast',[("Wind, rain and sun, hour by hour","Know before you tee off"),("Spot the rain before it hits","Rain, gusts and wind direction, hour by hour"),("15 days at a glance","Tap a day to jump straight to it"),("Make it yours","mph or km/h, °C or °F, choose what to show")]),
 'fr-FR':('fr','Golf Weather','Vent · Pluie\nPrévisions à 15 jours',[("Vent, pluie et soleil, heure par heure","À savoir avant de partir sur le parcours"),("Repérez la pluie avant qu'elle arrive","Pluie, rafales et direction du vent, heure par heure"),("15 jours d'un coup d'œil","Touchez un jour pour y aller directement"),("Personnalisez l'écran","mph ou km/h, °C ou °F, choisissez ce qui s'affiche")])}
for loc,(rl,t,tag,ss) in TXT.items():
    feature(loc,t,tag)
    for n,(h,sb) in enumerate(ss,1):shot(loc,rl,n,h,sb)
    Image.open('/home/claude/golf-weather/store/icon-512.png').save(OUT+loc+'/icon-512.png')
