import json,math,re,functools,datetime as D
import numpy as np
from urllib.parse import urlparse,parse_qs
from PIL import Image
import io
NOW_UTC=D.datetime(2026,12,19,17,0)
def zone(lat,tz):
    if tz=='GMT':return 0
    return -28800 if lat<40 and lat>0 and False else None
def off_for(lat,lon,tz):
    if tz=='GMT':return 0
    return int(round(lon/15))*3600 if abs(lon)<30 else -28800
def hodfun(i,mi,kind,seed):
    pass
def mfun(i,mi,var,s,lat):
    hod=i%24;sc=1+max(0,i-96)/96*.35
    mo=(mi-3.5)/3.5
    if var=='temperature_2m':
        base=13.5 if lat<40 else 8.0
        return base+3.6*math.sin(2*math.pi*(hod-9)/24)+1.8*math.sin(i/57+s)+mo*.45*sc
    if var=='wind_speed_10m':
        return max(2,14+7*math.sin(i/11+1+s)+4.5*math.sin(i/4.3+s)+2*(i/200))*(1+mo*.07*sc)
    if var=='wind_gusts_10m':
        return mfun(i,mi,'wind_speed_10m',s,lat)*1.65+3
    if var=='wind_direction_10m':
        return (215+55*math.sin(i/23+s)+mo*10*sc)%360
    if var=='precipitation':
        ev=[(37,45,1.0),(79,87,1.4),(141,149,1.0)]
        sh=(mi%3)-1;amp=(.6,1.2,1,.8,1.3,.7,1.05,.9)[mi]
        p=0
        for a,b,v in ev:
            if a+sh<=i<=b+sh:
                x=(i-a-sh)/max(1,(b-a));p+=v*amp*(.5+math.sin(math.pi*x)) 
        if mi in(5,6) and 55<i<70:p=0
        return round(max(p,0),1)
def code_of(i,p,s,mi):
    if p>=2:return 65
    if p>=.8:return 63
    if p>=.2:return 61
    c=math.sin(i/19+s)+.5*math.sin(i/6.1+mi*.3)
    return 0 if c<-.2 else 1 if c<.5 else 2 if c<1.0 else 3
def one(q,lat,lon,s):
    tz=q.get('timezone',['auto'])[0];off=off_for(lat,lon,tz)
    loc=NOW_UTC+D.timedelta(seconds=off);mid=loc.replace(hour=0,minute=0,second=0)
    ms=[m for m in q.get('models',[''])[0].split(',') if m];o={"timezone":"GMT" if tz=='GMT' else ("America/Los_Angeles" if off<0 else "Europe/Paris"),"utc_offset_seconds":off}
    sfx=lambda m:('_'+m) if m else ''
    ms2=ms or ['']
    if 'hourly' in q:
        N=int(q.get('forecast_days',['8'])[0])*24;b={'time':[(mid+D.timedelta(hours=i)).strftime('%Y-%m-%dT%H:%M') for i in range(N)]}
        for v in q['hourly'][0].split(','):
            for mi,m in enumerate(ms2):
                arr=[]
                for i in range(N):
                    if v=='weather_code':
                        p=mfun(i,mi,'precipitation',s,lat);arr.append(code_of(i,p,s,mi))
                    else:
                        x=mfun(i,mi,v,s,lat);arr.append(round(x,1))
                b[v+sfx(m)]=arr
        o['hourly']=b
    if 'daily' in q:
        N=int(q.get('forecast_days',['15'])[0]);b={'time':[(mid+D.timedelta(days=i)).strftime('%Y-%m-%d') for i in range(N)]}
        for v in q['daily'][0].split(','):
            for mi,m in enumerate(ms2):
                arr=[]
                for d in range(N):
                    if mi>=5 and d>=9:arr.append(None);continue
                    r=range(d*24,d*24+24);T=[mfun(i,mi,'temperature_2m',s,lat) for i in r];W=[mfun(i,mi,'wind_speed_10m',s,lat) for i in r];G=[mfun(i,mi,'wind_gusts_10m',s,lat) for i in r];P=[mfun(i,mi,'precipitation',s,lat) for i in r]
                    if v=='temperature_2m_max':x=max(T)
                    elif v=='temperature_2m_min':x=min(T)
                    elif v=='precipitation_sum':x=sum(P)
                    elif v=='wind_speed_10m_max':x=max(W)
                    elif v=='wind_gusts_10m_max':x=max(G)
                    elif v=='wind_direction_10m_dominant':x=mfun(d*24+12,mi,'wind_direction_10m',s,lat)
                    elif v=='weather_code':
                        ps=sum(P);x=65 if ps>=8 else 63 if ps>=4 else 61 if ps>=2.5 else code_of(d*24+13,0,s,mi)
                    arr.append(round(x,1))
                b[v+sfx(m)]=arr
        o['daily']=b
    return o
def api(rt):
    u=urlparse(rt.request.url);q=parse_qs(u.query)
    lats=[float(x) for x in q['latitude'][0].split(',')];lons=[float(x) for x in q['longitude'][0].split(',')]
    res=[one(q,la,lo,(abs(la*7+lo*3)%6.28)*(0 if len(lats)==1 else 1)*.35) for la,lo in zip(lats,lons)]
    rt.fulfill(content_type='application/json',headers={'access-control-allow-origin':'*'},body=json.dumps(res if len(res)>1 else res[0]))
# ---- fond de carte procédural (aperçu stylisé, pas une vraie image satellite)
def vnoise(x,y,seed):
    xi=np.floor(x).astype(np.int64);yi=np.floor(y).astype(np.int64);xf=x-xi;yf=y-yi
    def h(a,b):
        n=(a*374761393+b*668265263+seed*2147483647)&0xffffffff;n=(n^(n>>13))*1274126177&0xffffffff;return ((n^(n>>16))&0xffff)/65535.
    u=xf*xf*(3-2*xf);v=yf*yf*(3-2*yf)
    return (h(xi,yi)*(1-u)+h(xi+1,yi)*u)*(1-v)+(h(xi,yi+1)*(1-u)+h(xi+1,yi+1)*u)*v
def tile(rt):
    m=re.search(r'/(\d+)/(\d+)/(\d+)(?:\.png)?(?:\?|$)',rt.request.url)
    z,a,b=map(int,m.groups())
    if 'opentopomap' in rt.request.url:z,x,y=z,a,b
    else:z,y,x=z,a,b   # arcgis : z/y/x
    u,v=np.meshgrid(np.arange(256),np.arange(256));px=(x*256+u).astype(np.float64);py=(y*256+v).astype(np.float64)
    f=sum(vnoise(px/s,py/s,i+1)*w for i,(s,w) in enumerate(((260,.5),(110,.28),(46,.14),(17,.08))))
    d=vnoise(px/9,py/9,9)
    c=np.zeros((256,256,3))
    pal=[(.0,(22,52,66)),(.36,(30,70,92)),(.40,(150,138,96)),(.43,(78,104,52)),(.52,(58,92,44)),(.62,(88,118,56)),(.72,(40,72,38)),(.85,(26,56,34)),(1,(20,44,28))]
    for ch in range(3):c[...,ch]=np.interp(f,[p[0] for p in pal],[p[1][ch] for p in pal])
    c*=(.9+.2*d[...,None])
    # fairways : bandes claires
    fw=np.clip(1-abs(vnoise(px/70,py/70,5)-.5)*14,0,1)*(f>.43)*(f<.8);c[...,0]+=fw*26;c[...,1]+=fw*30;c[...,2]+=fw*10
    im=Image.fromarray(np.clip(c,0,255).astype(np.uint8));bio=io.BytesIO();im.save(bio,'PNG')
    rt.fulfill(content_type='image/png',body=bio.getvalue(),headers={'access-control-allow-origin':'*'})
