import math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
S=4;N=512*S;C=N//2
src=Image.open('/tmp/claude-0/s/473658714297/scratchpad/repos/SwingUp-Telemetre/android/store_icon.png').convert('RGBA').resize((N,N),Image.LANCZOS)
yy,xx=np.mgrid[0:N,0:N];rr=np.hypot(xx-C,yy-C)/S
rng=np.random.default_rng(3)
def noise(a,s=1.0):return a+rng.normal(0,s,a.shape)
arr=np.array(src).astype(float)
# 1) band repaint r 177..241
band=(rr>=163)&(rr<=242)
base=np.zeros((N,N,3));base[...]=(6,45,28)
tex=Image.fromarray(np.uint8(np.clip(noise(base,3),0,255))).filter(ImageFilter.GaussianBlur(2.0*S/4))
bandsoft=np.array(tex).astype(float)
# subtle radial shading in band
sh=1+0.10*np.cos(np.arctan2(yy-C,xx-C)-0.8)
bandsoft*=sh[...,None]
arr[band,:3]=bandsoft[band]
# 2) inner disc r<163 repaint
disc=rr<163
cyx=(C,int(C*0.8))
d=np.hypot(xx-cyx[0],yy-cyx[1])/S
t=np.clip(d/170,0,1)
c0=np.array((26,98,60));c1=np.array((7,52,32))
bg=c0[None,None,:]*(1-t[...,None])+c1[None,None,:]*t[...,None]
bg=noise(bg,2.5)
arr[disc,:3]=bg[disc]
img=Image.fromarray(np.uint8(np.clip(arr,0,255)),'RGBA')
def P(*pts):return [(x*S,y*S) for x,y in pts]
def goldgrad(w,h,vertical=True):
    g=np.zeros((h,w,3))
    tt=np.linspace(0,1,h if vertical else w)
    stops=[(0,(250,226,140)),(.35,(224,178,60)),(.65,(188,134,30)),(1,(120,82,18))]
    out=np.zeros((len(tt),3))
    for i,v in enumerate(tt):
        for (a,ca),(b,cb) in zip(stops,stops[1:]):
            if a<=v<=b:
                k=(v-a)/(b-a);out[i]=np.array(ca)*(1-k)+np.array(cb)*k;break
    if vertical:g[:]=out[:,None,:]
    else:g[:]=out[None,:,:]
    return Image.fromarray(np.uint8(g),'RGB')
def with_mask(layer,maskimg,fill):
    layer.paste(fill,(0,0),maskimg)
# scene layer
sc=Image.new('RGBA',(N,N),(0,0,0,0))
def shadow(maskimg,off=(0,10),blur=14,alpha=110):
    sh=Image.new('RGBA',(N,N),(0,0,0,0))
    a=maskimg.filter(ImageFilter.GaussianBlur(blur*S/4)).point(lambda v:int(v*alpha/255))
    sh.paste((2,20,12,255),(off[0]*S//1,off[1]*S//1),a)
    return sh
def mk():return Image.new('L',(N,N),0)
discmask=Image.fromarray(np.uint8((rr<162)*255),'L').filter(ImageFilter.GaussianBlur(S*0.6))
# hill
hm=mk();hd=ImageDraw.Draw(hm)
hd.polygon(P((60,332),(110,318),(180,308),(256,306),(340,310),(410,322),(460,336),(460,470),(60,470)),fill=255)
hm=hm.filter(ImageFilter.GaussianBlur(S*2))
hill=Image.new('RGB',(N,N));ha=np.zeros((N,N,3))
tt=np.clip((yy-300*S)/(170*S),0,1)
ha=np.array((46,128,70))[None,None,:]*(1-tt[...,None])+np.array((14,76,44))[None,None,:]*tt[...,None]
hill=Image.fromarray(np.uint8(noise(ha,2.5).clip(0,255)))
# hill rim highlight (gold thin line along top)
sc.paste(hill,(0,0),hm)
rim=mk();rd=ImageDraw.Draw(rim)
pts=[(60,332),(110,318),(180,308),(256,306),(340,310),(410,322),(460,336)]
rd.line(P(*pts),fill=255,width=3*S,joint='curve')
sc.paste(goldgrad(N,N,False),(0,0),rim.filter(ImageFilter.GaussianBlur(S*0.5)))
# hole
hole=mk();hd2=ImageDraw.Draw(hole);hd2.ellipse(P((296,336),(350,350)),fill=255)
sc.paste((4,26,16),(0,0),hole.filter(ImageFilter.GaussianBlur(S*0.6)))
ring=mk();hd3=ImageDraw.Draw(ring);hd3.ellipse(P((294,334),(352,352)),outline=255,width=S*2)
sc.paste(goldgrad(N,N,True),(0,0),ring)
# pole
pole=mk();pd=ImageDraw.Draw(pole);pd.rounded_rectangle(P((321,142),(329,343)),radius=S*3,fill=255)
sc.alpha_composite(shadow(pole,(5,6),6,120))
sc.paste(goldgrad(N,N,False),(0,0),pole)
ball=mk();bd=ImageDraw.Draw(ball);bd.ellipse(P((317,136),(333,152)),fill=255)
sc.paste(goldgrad(N,N,True),(0,0),ball)
# flag
fl=mk();fd=ImageDraw.Draw(fl)
import math as _m
top_e=[(329+i*3.3, 150+3*_m.sin(i/19*_m.pi*2)+i*0.7) for i in range(20)]
bot_e=[(329+i*3.3, 196-i*1.0-4*_m.sin(i/19*_m.pi*2)-i*0.8) for i in range(19,-1,-1)]
poly=top_e+bot_e
fd.polygon(P(*poly),fill=255)
fl=fl.filter(ImageFilter.GaussianBlur(S*0.5))
sc.alpha_composite(shadow(fl,(4,6),6,120))
fa=np.zeros((N,N,3));ft=np.clip((yy-148*S)/(50*S),0,1)
fa=np.array((200,36,48))[None,None,:]*(1-ft[...,None])+np.array((120,14,28))[None,None,:]*ft[...,None]
sc.paste(Image.fromarray(np.uint8(fa)),(0,0),fl)
# sun rays
rays=mk();rdr=ImageDraw.Draw(rays)
sx,sy,sr=206,196,38
for k in range(8):
    a=math.radians(k*45-90)
    x1=sx+(sr+10)*math.cos(a);y1=sy+(sr+10)*math.sin(a);x2=sx+(sr+26)*math.cos(a);y2=sy+(sr+26)*math.sin(a)
    rdr.line(P((x1,y1),(x2,y2)),fill=255,width=7*S)
    for (x,y) in ((x1,y1),(x2,y2)):rdr.ellipse(P((x-3.5,y-3.5),(x+3.5,y+3.5)),fill=255)
sc.alpha_composite(shadow(rays,(2,4),5,100))
sc.paste(goldgrad(N,N,True),(0,0),rays)
sun=mk();sd=ImageDraw.Draw(sun);sd.ellipse(P((sx-sr,sy-sr),(sx+sr,sy+sr)),fill=255)
sun=sun.filter(ImageFilter.GaussianBlur(S*0.4))
sc.alpha_composite(shadow(sun,(3,6),8,120))
sa=np.hypot(xx-(sx-10)*S,yy-(sy-12)*S)/(sr*S*1.7);sa=np.clip(sa,0,1)
sunc=np.array((255,230,130))[None,None,:]*(1-sa[...,None])+np.array((214,148,24))[None,None,:]*sa[...,None]
sc.paste(Image.fromarray(np.uint8(sunc)),(0,0),sun)
# cloud
cl=mk();cd=ImageDraw.Draw(cl)
for (x,y,r) in ((158,262,26),(196,244,38),(238,262,28),(206,270,30)):
    cd.ellipse(P((x-r,y-r),(x+r,y+r)),fill=255)
cd.rounded_rectangle(P((130,258),(266,296)),radius=19*S,fill=255)
cl=cl.filter(ImageFilter.GaussianBlur(S*0.4))
sc.alpha_composite(shadow(cl,(4,9),10,140))
ca=np.zeros((N,N,3));ct=np.clip((yy-225*S)/(72*S),0,1)
ca=np.array((255,250,238))[None,None,:]*(1-ct[...,None])+np.array((214,206,186))[None,None,:]*ct[...,None]
sc.paste(Image.fromarray(np.uint8(ca)),(0,0),cl)
# wind lines
wl=mk();wd=ImageDraw.Draw(wl)
wd.line(P((132,318),(228,318)),fill=255,width=8*S);wd.line(P((158,338),(262,338)),fill=255,width=8*S)
for (x,y) in ((132,318),(228,318),(158,338),(262,338)):wd.ellipse(P((x-4,y-4),(x+4,y+4)),fill=255)
sc.alpha_composite(shadow(wl,(2,4),4,100))
sc.paste(goldgrad(N,N,False),(0,0),wl)
# clip scene to disc
sc.putalpha(ImageChops.multiply(sc.getchannel('A'),discmask))
img.alpha_composite(sc)
# inner gold ring
ringm=Image.fromarray(np.uint8(((rr>=164)&(rr<=172))*255),'L').filter(ImageFilter.GaussianBlur(S*0.5))
img.paste(goldgrad(N,N,True),(0,0),ringm)
# text
font=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',int(40*S))
def arc_text(txt,radius,top=True,track=2.5,size=46):
    font=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',int(size*S))
    lens=[font.getlength(c)/S for c in txt]
    total=sum(lens)+track*(len(txt)-1)
    ang0=-(total/radius)/2  # radians around center, measured along the arc
    pos=0
    for c,l in zip(txt,lens):
        mid=pos+l/2;pos+=l+track
        th=ang0+(mid/radius)  # clockwise from top (top) 
        if c==' ':continue
        tile=Image.new('L',(int(60*S),int(60*S)),0);td=ImageDraw.Draw(tile)
        td.text((30*S,30*S),c,font=font,fill=255,anchor='mm')
        if top:
            rot=-math.degrees(th);x=C+radius*S*math.sin(th);y=C-radius*S*math.cos(th)
        else:
            x=C+radius*S*math.sin(th);y=C+radius*S*math.cos(th)
            rot=math.degrees(th)
        t2=tile.rotate(rot,resample=Image.BICUBIC)
        box=(int(x-30*S),int(y-30*S))
        full=mk();full.paste(t2,box)
        gm=Image.new('RGBA',(N,N),(0,0,0,0))
        gm.alpha_composite(shadow(full,(2,4),3,200))
        img.alpha_composite(gm)
        # gold fill vertical gradient local to the letter
        g=goldgrad(N,N,True)
        img.paste(g,(0,0),full.filter(ImageFilter.GaussianBlur(S*0.3)))
        # light edge
        edge=ImageChops.subtract(full,full.filter(ImageFilter.MinFilter(S*2+1)))
arc_text("GOLF WEATHER",209,True,6,46)
arc_text("WIND · RAIN · SUN",212,False,4,38)
# small dots left/right
dm=mk();dd=ImageDraw.Draw(dm)
for x in (60,452):dd.ellipse(P((x-5,256-5+0),(x+5,256+5)),fill=255)
img.paste(goldgrad(N,N,True),(0,0),dm)
out=img.resize((512,512),Image.LANCZOS)
out.save('medaillon-512.png')
