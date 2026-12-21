"""v0.8.5: Uhrzeit-Seite der Weboberflaeche in echtem (headless) Chrome mit simulierter API.
Prueft: Menuepunkt, Vorschau aus der gemeinsamen Zeichenfunktion, Platzhalter, 12/24 Stunden, fuehrende Null, Frames (eine
Minute je Bild, 60 s), Breitenpruefung, Sendeablauf mit Wartezeit (Hochladen, Warten, Senden), Abbruch, Designs speichern,
laden, loeschen, Kurzwahl-Quelle Uhr.
Aufruf: python tests/test_browser_clock_085.py [Screenshot-Ordner]
Nicht geprueft: echtes iPhone/Safari, echte Tafel."""
import re, sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
_src = (ROOT / 'tests/test_browser_ui_0804.py').read_text(encoding='utf8')
_ns = {'__file__': str(ROOT / 'tests/test_browser_ui_0804.py'), 'sys': sys, 're': re, 'json': json, 'Path': Path}
exec(_src[:_src.index('with sync_playwright() as pw:')].replace('SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None', 'SHOTS = None'), _ns)
boot, check, fails = _ns['boot'], _ns['check'], _ns['fails']
CHROME = '/usr/bin/google-chrome' if Path('/usr/bin/google-chrome').exists() else None

CLOCK_MOCK = r"""()=>{
 const m=window.__mock;m.clockData='';m.requests=[];
 const base=window.fetch;
 window.fetch=async function(path,opt={}){
  const p=String(path).split('?')[0],arg=new URLSearchParams(opt.body||'');
  const reply=(obj,status=200)=>{const s=JSON.stringify(obj);return {ok:status<400,status,json:async()=>JSON.parse(s),text:async()=>s};};
  if(p==='/api/clock'){m.requests.push({path:p,t:Date.now()});return reply({ok:true,data:m.clockData});}
  if(p==='/api/clock/save'){m.requests.push({path:p,t:Date.now(),data:arg.get('data')});m.clockData=arg.get('data');return reply({ok:true,message:'Uhr-Designs gespeichert.'});}
  if(p==='/api/anim/put'){m.requests.push({path:p,t:Date.now(),data:Object.fromEntries(arg.entries())});return reply({ok:true,id:9001});}
  if(p==='/api/anim/send'){m.requests.push({path:p,t:Date.now(),data:Object.fromEntries(arg.entries())});return reply({ok:true,message:'Animation gesendet.'},200);}
  return base(path,opt);
 };}"""

def reqs(page, path): return [r for r in page.evaluate('__mock.requests') if r['path'] == path]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'], **({'executable_path': CHROME} if CHROME else {}))
    ctx, page, errs = boot(browser, 844, 390, touch=False)
    page.evaluate(CLOCK_MOCK)
    page.evaluate("navigate('clock')"); page.wait_for_timeout(400)
    check(page.locator('#mainMenu [data-nav="clock"]').count() == 1, 'Menuepunkt Uhrzeit vorhanden')
    check(page.evaluate("document.body.dataset.rbView") == 'clock', 'Ansicht Uhrzeit offen')
    check(page.evaluate("document.querySelector('#mainMenu [data-nav=\"clock\"] svg')!==null"), 'Menuepunkt hat ein Symbol')
    # --- Platzhalter und Formate (feste Zeit ueber die Hilfsfunktion)
    r = page.evaluate("""()=>{const d={a:'{h}:{m}',b:'',l:3,g:1,c:7,d:7,f:24,z:1,m:30},t=new Date(2026,11,20,7,5,0);
      const o={};o.z24=clkSubst('{h}:{m}',t,d);o.z24n=clkSubst('{h}:{m}',t,Object.assign({},d,{z:0}));
      const p=new Date(2026,11,20,15,9,0);o.p12=clkSubst('{h}:{m} {ap}',p,Object.assign({},d,{f:12}));
      o.mid=clkSubst('{h}:{m} {ap}',new Date(2026,11,20,0,0,0),Object.assign({},d,{f:12}));
      o.noon=clkSubst('{h}:{m} {ap}',new Date(2026,11,20,12,30,0),Object.assign({},d,{f:12}));
      o.ap24=clkSubst('{h}:{m} {ap}',p,d);o.mixed=clkSubst('ES IST {H}:{M}',p,d);return o;}""")
    check(r['z24'] == '07:05', f'24 h mit fuehrender Null: {r["z24"]}')
    check(r['z24n'] == '7:05', f'24 h ohne fuehrende Null: {r["z24n"]}')
    check(r['p12'] == '03:09 PM', f'12 h nachmittags: {r["p12"]}')
    check(r['mid'] == '12:00 AM' and r['noon'] == '12:30 PM', f'12 h Mitternacht/Mittag: {r["mid"]} / {r["noon"]}')
    check(r['ap24'] == '15:09', f'{{ap}} bei 24 h leer: {r["ap24"]!r}')
    check(r['mixed'] == 'ES IST 15:09', f'Platzhalter gross und Freitext: {r["mixed"]}')
    # --- Rasterung = Zeichenfunktion der Blocktext-Seiten
    r = page.evaluate("""()=>{const d={a:'12:34',b:'',l:3,g:1,c:6,d:7,f:24,z:1,m:30},pg=clkPage(d,new Date(2026,11,20,12,34,0));
      const px=clkRaster(pg);let n=0,col=new Set();for(const v of px){if(v){n++;col.add(v);}}
      // Gegenprobe: dieselbe Seite auf einer echten Zeichenflaeche, Pixel an den Leuchtpunkten gezaehlt
      const c=document.createElement('canvas');c.width=64*4;c.height=16*4;const x=c.getContext('2d');drawPage(x,pg,4);
      const id=x.getImageData(0,0,c.width,c.height).data;let m=0;for(let y=0;y<16;y++)for(let xx=0;xx<64;xx++){const o=((y*4+2)*c.width+(xx*4+2))*4;if(id[o]>200&&id[o+1]>200&&id[o+2]<120)m++;}
      return {n,m,col:[...col]};}""")
    check(r['n'] > 20 and r['col'] == [6], f'Raster hat Pixel in der gewaehlten Farbe: {r}')
    check(r['n'] == r['m'], f'Raster = Zeichenflaeche (gleiche Pixelzahl): {r["n"]} / {r["m"]}')
    # --- Vorschau zeichnet
    page.evaluate("clkRender()")
    lit = page.evaluate("""()=>{const c=clkEl('Canvas'),x=c.getContext('2d'),d=x.getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i]>200&&d[i+1]>200&&d[i+2]>200)n++;return n;}""")
    check(lit > 300, f'Vorschau zeigt Ziffern (weisse Punkte {lit})')
    # --- Zu breit
    page.evaluate("clkEl('Line1').value='{h}:{m} UHR UHR UHR';clkRender()")
    check(page.locator('#clkWarn').is_visible() and 'breit' in page.locator('#clkWarn').text_content(), 'Zu breiter Text: Warnung')
    page.evaluate("clkEl('Line1').value='{h}:{m}';clkRender()")
    check(not page.locator('#clkWarn').is_visible(), 'Passender Text: keine Warnung')
    # --- Zweizeilig nur bei Mini - Zweizeilig
    check(not page.locator('#clkRow2').is_visible(), 'Zeile 2 bei Einzeilig verborgen')
    page.select_option('#clkLayout', '1'); page.wait_for_timeout(100)
    check(page.locator('#clkRow2').is_visible() and page.locator('#clkColorRow2').is_visible(), 'Zeile 2 und Farbe bei Zweizeilig sichtbar')
    page.fill('#clkLine1', 'ES IST'); page.fill('#clkLine2', '{h}:{m}'); page.wait_for_timeout(100)
    two = page.evaluate("""()=>{const d=clkDesign(),px=clkRaster(clkPage(d,new Date(2026,11,20,7,5,0)));let top=0,bot=0;for(let y=0;y<16;y++)for(let x=0;x<64;x++)if(px[y*64+x]){if(y<8)top++;else bot++;}return {top,bot};}""")
    check(two['top'] > 10 and two['bot'] > 10, f'Zweizeilig: beide Zeilen gezeichnet {two}')
    page.select_option('#clkLayout', '3'); page.fill('#clkLine1', '{h}:{m}'); page.wait_for_timeout(100)
    # --- Platzhalter-Knoepfe
    page.fill('#clkLine1', ''); page.click('#clkLine1')
    page.click('#clkHolders [data-ph="{h}"]'); page.click('#clkHolders [data-ph="{m}"]')
    check(page.input_value('#clkLine1') == '{h}{m}', f'Platzhalter-Knoepfe fuegen ein: {page.input_value("#clkLine1")}')
    page.fill('#clkLine1', '{h}:{m}')
    # --- Frames: n Stueck, je eine Minute weiter, Nutzlast mit 60.000 ms
    r = page.evaluate("""()=>{const d=Object.assign(clkDesign(),{m:5}),start=new Date(2026,11,20,7,58,0),fr=[];
      for(let i=0;i<d.m;i++)fr.push(clkRaster(clkPage(d,new Date(start.getTime()+i*60000))));
      const pl=RbAnim.buildPayload(fr,RB_CLK_MS),u=RbAnim.unpackPayload(pl);
      const same=[];for(let i=1;i<fr.length;i++)same.push(fr[i].every((v,k)=>v===fr[i-1][k]));
      return {n:u.frames.length,ms:u.ms,len:pl.length,same,roundtrip:u.frames.every((f,i)=>f.every((v,k)=>v===fr[i][k]))};}""")
    check(r['n'] == 5 and r['ms'] == 60000 and r['len'] == 27 + 5 * 384, f'Nutzlast: 5 Bilder, 60000 ms, {r["len"]} Byte')
    check(not any(r['same']) and r['roundtrip'], 'Jedes Bild zeigt eine andere Minute, Hin- und Rueckweg verlustfrei')
    # --- Sendeablauf: Zeiten vorverlegen (Uhr beschleunigen), damit der Test kurz bleibt
    page.evaluate("""()=>{clkEl('Minutes').value=3;clkRender();window.__t0=Date.now();}""")
    est = page.evaluate("[clkEst(3),clkEst(30),clkEst(79),clkUpEst(30)]")
    check(est[0] == 4 and 20 <= est[1] <= 25 and 52 <= est[2] <= 56, f'Schaetzung der Uebertragung: {est}')
    page.evaluate("""()=>{window.__sleepFast=true;const orig=window.setTimeout;}""")
    # Wartezeit durch eine verschobene Uhr verkuerzen: Date.now() so setzen, dass die naechste volle Minute in ~3 s liegt
    page.evaluate("""()=>{const real=Date.now.bind(Date),RealDate=Date;
      const off=(Math.ceil(real()/60000)*60000-4000-est0())-real();function est0(){return 0;}
      window.__off=off;const N=()=>real()+window.__off;
      Date.now=N;}""")
    page.click('#clkSend'); page.wait_for_timeout(300)
    check(page.evaluate("document.documentElement.classList.contains('rb-tx')"), 'Pille/Sperre waehrend der Wartezeit aktiv')
    txt = page.evaluate("document.querySelector('.rb-tx-pill .rb-tx-text').textContent")
    check('Wartezeit' in txt, f'Pillentext nennt die Wartezeit: {txt}')
    check(page.locator('#clkCancel').is_enabled(), 'Abbrechen waehrend der Wartezeit moeglich')
    page.wait_for_function("__mock.requests.some(r=>r.path==='/api/anim/send')", timeout=90000)
    puts = reqs(page, '/api/anim/put'); sends = reqs(page, '/api/anim/send')
    check(len(puts) >= 1 and puts[0]['data'].get('ms') == '60000' and puts[0]['data'].get('frames') == '3' and puts[0]['data'].get('temp') == '1', f'Upload: 3 Bilder, 60000 ms, nur senden: {puts[0]["data"] if puts else None}')
    check(len(sends) == 1 and sends[0]['data'].get('temp') == '1', 'Senden als temporaer (nichts wird gespeichert)')
    check(puts[0]['t'] < sends[0]['t'], 'Erst hochladen, dann senden')
    # Zeitpunkt: gesendet wird um (volle Minute - Schaetzung); das erste Bild zeigt genau diese volle Minute
    est3 = 4
    rest = (sends[0]['t'] + est3 * 1000) % 60000
    check(0 <= rest <= 1500, f'Senden startet {est3} s vor der vollen Minute (Abweichung {rest} ms)')
    ok = page.evaluate("""([b64,t,est])=>{const target=Math.round((t+est*1000)/60000)*60000,u=RbAnim.unpackPayload(RbAnim.b64uDec(b64)),d=clkDesign();
      const want=clkRaster(clkPage(d,new Date(target))),want2=clkRaster(clkPage(d,new Date(target+60000)));
      return {first:u.frames[0].every((v,k)=>v===want[k]),second:u.frames[1].every((v,k)=>v===want2[k]),ms:u.ms,n:u.frames.length};}""", [puts[0]['data']['data'], sends[0]['t'], est3])
    check(ok['first'] and ok['second'] and ok['ms'] == 60000 and ok['n'] == 3, f'Erstes Bild = Zeit der vollen Minute, zweites = eine Minute spaeter: {ok}')
    page.wait_for_timeout(300)
    check(not page.evaluate("RB_CLK.busy") and not page.evaluate("document.documentElement.classList.contains('rb-tx')"), 'Nach dem Senden frei und Pille weg')
    # --- Abbruch
    page.evaluate("__mock.requests=[]")
    page.evaluate("""()=>{const real=Date.now;window.__off=((Math.ceil((real()-window.__off)/60000)*60000)+60000-(real()-window.__off))-0+window.__off;}""")
    page.click('#clkSend'); page.wait_for_timeout(500)
    page.click('#clkCancel'); page.wait_for_timeout(600)
    check(not reqs(page, '/api/anim/send'), 'Nach Abbruch wird nichts gesendet')
    check(not page.evaluate("RB_CLK.busy"), 'Nach Abbruch nicht mehr beschaeftigt')
    # --- Designs
    page.evaluate("Date.now=Date.now"); page.fill('#clkName', 'Test 24'); page.click('#clkSave'); page.wait_for_timeout(300)
    saved = reqs(page, '/api/clock/save')
    check(len(saved) == 1, 'Design speichern ruft die Route')
    j = json.loads(saved[0]['data']) if saved else {'d': []}
    check(len(j['d']) == 1 and j['d'][0]['n'] == 'Test 24' and j['d'][0]['id'] == 1 and j['d'][0]['a'] == '{h}:{m}', f'Gespeichert: {j["d"]}')
    page.fill('#clkName', 'Test 12'); page.select_option('#clkFmt', '12'); page.fill('#clkLine1', '{h}:{m} {ap}'); page.click('#clkSave'); page.wait_for_timeout(300)
    j = json.loads(reqs(page, '/api/clock/save')[-1]['data'])
    check([d['id'] for d in j['d']] == [1, 2] and j['d'][1]['f'] == 12, f'Zweites Design bekommt Nummer 2: {[d["id"] for d in j["d"]]}')
    page.fill('#clkName', 'Test 24'); page.select_option('#clkFmt', '24'); page.fill('#clkLine1', '{h}.{m}'); page.click('#clkSave'); page.wait_for_timeout(300)
    j = json.loads(reqs(page, '/api/clock/save')[-1]['data'])
    check(len(j['d']) == 2 and j['d'][0]['a'] == '{h}.{m}', 'Gleicher Name ersetzt das Design (gleiche Nummer)')
    page.select_option('#clkDesigns', '2'); page.click('#clkLoadBtn'); page.wait_for_timeout(200)
    check(page.input_value('#clkFmt') == '12' and page.input_value('#clkLine1') == '{h}:{m} {ap}', 'Laden stellt das Design wieder her')
    # --- Kurzwahl-Quelle Uhr
    page.evaluate("__mock.requests=[]")
    page.evaluate("RB_CLK.loaded=false")
    page.evaluate("navigate('home')"); page.wait_for_timeout(150)
    page.evaluate("v42OpenShortcut(1)"); page.wait_for_timeout(300)
    check(page.locator('#v42Sources [data-src="5"]').count() == 1, 'Kurzwahl-Dialog hat die Quelle Uhr')
    page.locator('#v42Sources [data-src="5"]').click(); page.wait_for_timeout(500)
    opts = page.evaluate("[...document.querySelectorAll('#v42ShortcutTarget option')].map(o=>o.textContent)")
    check('Test 24' in opts and 'Test 12' in opts, f'Designs als Inhalt waehlbar: {opts}')
    page.select_option('#v42ShortcutTarget', '2'); page.click('#v42ShortcutSave'); page.wait_for_timeout(300)
    sc = reqs(page, '/api/shortcuts/set')
    check(len(sc) == 1 and sc[0]['data'].get('type') == '5' and sc[0]['data'].get('id') == '2', f'Kurzwahl speichert Typ 5 mit Design-Nummer: {sc[0]["data"] if sc else None}')
    if SHOTS:
        SHOTS.mkdir(parents=True, exist_ok=True)
        page.evaluate("navigate('clock')"); page.wait_for_timeout(300); page.screenshot(path=str(SHOTS / 'uhr_laptop.png'), full_page=True)
    check(not [e for e in errs if 'favicon' not in e], f'keine Konsolenfehler: {errs}')
    browser.close()
print('FAILS:', len(fails))
if fails: sys.exit(1)
print('PASS Uhrzeit-Seite (Weboberflaeche in echtem Chrome, simulierte API).')
