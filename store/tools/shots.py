import sys,re,threading,http.server,functools
sys.path.insert(0,'/home/claude/w/pl')
import mock
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
h=http.server.ThreadingHTTPServer(('127.0.0.1',8124),functools.partial(Q,directory='/home/claude/golf-weather'));threading.Thread(target=h.serve_forever,daemon=True).start()
CFG={'en':('en-US','America/Los_Angeles',{'name':'Pebble Beach','lat':36.568,'lon':-121.95,'cc':'US'},'2026-12-19T17:00:00Z'),
     'fr':('fr-FR','Europe/Paris',{'name':'Biarritz','lat':43.4832,'lon':-1.5586,'cc':'FR'},'2026-12-19T09:00:00Z')}
import json
with sync_playwright() as p:
    b=p.chromium.launch()
    for lg,(loc,tz,place,t) in CFG.items():
        c=b.new_context(viewport={'width':390,'height':780},device_scale_factor=3,locale=loc,timezone_id=tz,service_workers='block')
        g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:160]))
        g.route(re.compile(r'api\.open-meteo\.com/v1/forecast'),mock.api)
        g.route(re.compile(r'(arcgisonline|opentopomap)'),mock.tile)
        g.route(re.compile(r'(rainviewer|geocoding|nominatim|bigdatacloud|open-meteo\.com/v1/(?!forecast))'),lambda r:r.abort())
        g.clock.set_system_time(t)
        g.add_init_script("localStorage.setItem('lieu',%s)"%json.dumps(json.dumps(place)))
        g.goto('http://127.0.0.1:8124/',wait_until='domcontentloaded')
        g.wait_for_selector('#splash',state='detached',timeout=20000);g.add_style_tag(content='.leaflet-image-layer{display:none!important}');g.wait_for_timeout(2500)
        print(lg,er,g.inner_text('#msg'),g.inner_text('#fcm') if g.query_selector('#fcm') else '')
        g.screenshot(path=f'raw_{lg}_1.png')
        g.evaluate("document.getElementById('col').scrollTo({left:yOf(31),behavior:'instant'})");g.wait_for_timeout(1800);g.screenshot(path=f'raw_{lg}_2.png')
        g.evaluate("document.getElementById('col').scrollTo({left:yOf(0),behavior:'instant'})");g.wait_for_timeout(600)
        g.evaluate("document.querySelectorAll('#days [data-day]')[4].click()");g.wait_for_timeout(2200);g.screenshot(path=f'raw_{lg}_3.png')
        g.evaluate("document.getElementById('col').scrollTo({left:yOf(0),behavior:'instant'})");g.wait_for_timeout(500)
        g.click('#opt');g.wait_for_timeout(600);g.screenshot(path=f'raw_{lg}_4.png')
        c.close()
