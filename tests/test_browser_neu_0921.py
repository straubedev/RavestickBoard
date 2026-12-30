"""v0.9.2.1 im echten Chrome mit simulierter API: verpasster Uhrstart, Änderungen zweier Geräte an der Uhr-Datei, umbenannte Schrift,
fehlender Inhalt danach, Tag der Zielzeit, Countdown ohne Abspann mit dunklem Ende, Entwurfshinweis, Einstellungen mit Unterseiten.
Aufruf: python tests/test_browser_neu_0921.py [Ordner für Bildschirmfotos]"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
def load(name):   # Aufbau (simulierte API) eines anderen Tests übernehmen, ohne ihn auszuführen
    p = ROOT / 'tests' / name; s = p.read_text(encoding='utf8'); g = {'__file__': str(p), '__name__': 'x'}; argv = sys.argv; sys.argv = ['x']
    exec(s[:s.index('\nwith sync_playwright() as pw:')], g); sys.argv = argv; return g
n20 = load('test_browser_neu_0920.py'); clock = n20['ns']; fonts = load('test_browser_fonts_0900.py'); fails = []
def check(ok, label):
    if not ok: fails.append(label); print('FAIL', label)
def shot(page, name):
    if SHOTS: SHOTS.mkdir(parents=True, exist_ok=True); page.wait_for_timeout(200); page.screenshot(path=str(SHOTS / f'{name}.png'), full_page=True)
SERVER = "()=>JSON.parse(__mock.clockData||'{}')"
OTHER = "d=>window.fetch('/api/clock/save',{method:'POST',body:new URLSearchParams({data:JSON.stringify(d)}).toString()})"   # ein zweites Gerät speichert
with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'], **({'executable_path': clock['CHROME']} if clock['CHROME'] else {}))
    ctx, page, errs = clock['boot'](b, 390, 844, touch=True); page.on('dialog', lambda d: d.accept()); page.evaluate(clock['CLOCK_MOCK']); page.evaluate(n20['MORE'])
    sends = lambda: [r['data'] for r in page.evaluate("__mock.requests") if r['path'] == '/api/anim/send']; msg = lambda: page.inner_text('#status')
    # --- Einstellungen: Übersicht, Unterseiten, Kurzfassung, Rückweg mit Fokus
    page.evaluate("navigate('settings')"); page.wait_for_function("RB_CLK.loaded&&!document.getElementById('setSum-lang').textContent.includes('Wird')"); page.wait_for_timeout(300)
    check(page.is_visible('#setMain') and page.locator('.rb-sub:visible').count() == 0, 'Übersicht zuerst'); shot(page, 'einstellungen')
    for k, inside in (('sign', '#rbSignScan'), ('wifi', '#rbWifiPw'), ('lang', '#rbLangs'), ('backup', '#libExport')):
        page.click(f'[data-sub-open={k}]'); check(page.locator('.rb-sub:visible').count() == 1 and page.is_visible(inside) and page.is_hidden('#setMain'), f'Unterseite {k}')
        check(page.evaluate("document.activeElement.hasAttribute('data-sub-back')&&!!document.activeElement.querySelector('svg')&&scrollY===0"), f'{k}: Fokus auf Zurück'); shot(page, 'einstellungen_' + k)
        page.click('.rb-sub:not(.hidden) [data-sub-back]'); check(page.evaluate("document.activeElement.dataset.subOpen") == k and page.is_visible('#setMain'), f'{k}: zurück zur Zeile')
    check(page.inner_text('#setSum-lang') == 'Keine Sprache ausgewählt' and page.inner_text('#setSum-wifi') in ('Standardpasswort aktiv', 'Eigenes Passwort', 'Nicht lesbar'), 'Kurzfassungen aus dem echten Stand')
    page.evaluate("()=>{rbSign={kind:1,mine:{set:true,name:'CoolLEDX',tail:'7e:c3'},active:{name:'CoolLEDX',tail:'7e:c3'}};rbSignNowRender();rbWifiShowState(true)}"); check([page.inner_text('#setSum-sign'), page.inner_text('#setSum-wifi')] == ['Meine Tafel · CoolLEDX', 'Eigenes Passwort'], 'Tafel und WLAN in der Übersicht')
    page.click('[data-sub-open=wifi]'); page.evaluate("navigate('home')"); page.evaluate("navigate('settings')"); check(page.is_visible('#setMain'), 'Menü führt immer zur Übersicht')
    page.evaluate("navigate('diagnostics')"); check(page.locator('#view-diagnostics #rbAnimTestSection').count() == 1 and page.is_hidden('#rbAnimTestSection'), 'Animationstest zugeklappt in der Diagnose')
    # --- Zwei Geräte: jede Änderung setzt auf dem frischen Stand auf
    D = {'id': 1, 'n': 'Gerät 2', 'a': '{h}:{m}', 'b': '', 'l': 3, 'g': 1, 'c': 7, 'd': 7, 'f': 24, 'z': 1, 'm': 30}
    page.evaluate(OTHER, {'d': [D], 's': []}); page.evaluate("navigate('settings')"); page.click('[data-sub-open=lang]'); page.check('#rbLangs [data-lang=Deutsch]'); page.check('#rbLangs [data-lang=Polnisch]')
    page.wait_for_function("RB_CLK.langs.length===2"); s = page.evaluate(SERVER); check([x['n'] for x in s['d']] == ['Gerät 2'] and s['s'] == ['Deutsch', 'Polnisch'], f'Sprache löscht kein fremdes Design: {s}')
    check(page.inner_text('#setSum-lang') == '' or page.evaluate("document.getElementById('setSum-lang').textContent") == 'Deutsch, Polnisch', 'Übersicht nennt die Sprachen')
    page.evaluate(OTHER, {'d': [D, {**D, 'id': 2, 'n': 'Noch eins'}], 's': ['Ungarisch']}); page.evaluate("navigate('clock');clkTab(false)"); page.wait_for_function('fontReady'); page.fill('#clkName', 'Meins'); page.click('#clkSave'); page.wait_for_function("RB_CLK.designs.some(d=>d.n==='Meins')")
    s = page.evaluate(SERVER); check([(x['id'], x['n']) for x in s['d']] == [(1, 'Gerät 2'), (2, 'Noch eins'), (3, 'Meins')] and s['s'] == ['Ungarisch'], f'Design speichern erhält fremde Änderungen: {s}')
    page.evaluate(OTHER, {'d': [{**D, 'id': 3, 'n': 'Neu auf 3'}], 's': []}); page.select_option('#clkDesigns', '3'); page.click('#clkDelete'); page.wait_for_function("RB_CLK.designs.length===1"); check(page.evaluate(SERVER)['d'][0]['n'] == 'Neu auf 3', 'Löschen trifft kein anderes Design mit derselben Nummer')
    page.evaluate("()=>{window.__f=window.fetch;window.fetch=async(p,o)=>String(p)==='/api/clock'?{ok:false,status:500,json:async()=>({ok:false,message:'aus'}),text:async()=>'{}'}:__f(p,o)}"); n = page.evaluate("__mock.requests.filter(r=>r.path==='/api/clock/save').length")
    err = page.evaluate("clkChange(v=>{v.d=[]}).then(()=>'',e=>e.message)"); page.evaluate("window.fetch=__f"); check(err and page.evaluate("__mock.requests.filter(r=>r.path==='/api/clock/save').length") == n and page.evaluate(SERVER)['d'], 'nicht lesbar: nichts überschreiben')
    # --- Uhr: dreimal verpasst heißt nichts senden; einmal verpasst startet neu
    MISS = """async k=>{const real=Date.now.bind(Date),f=window.fetch;let shift=0,n=0;Date.now=()=>real()+shift;window.fetch=async(p,o)=>{if(String(p).startsWith('/api/anim/put')&&new URLSearchParams(o.body).get('off')==='0'){n++;shift+=n<=k?120000:Math.max(0,60000-(real()+shift)%60000-rbAnimEst(2)-1500);}return f(p,o);};
      const from=__mock.requests.length;try{await clkRun({...clkDesign(),m:2,x:undefined},false);}finally{Date.now=real;window.fetch=f;}return [n,__mock.requests.slice(from).filter(r=>r.path==='/api/anim/send').length];}"""
    check(page.evaluate(MISS, 3) == [3, 0] and 'mehrfach verpasst' in msg(), f'dreimal verpasst: {msg()}'); r = page.evaluate(MISS, 1); check(r[1] == 1, f'einmal verpasst: neuer Anlauf {r}')
    # --- Countdown: Felder einer Abspannseite nur auf Antippen, Einfügen je Zeile
    page.click('#clkTabCd'); check(page.is_hidden('#cdEdit') and page.locator('#cdRail .page-card').count() == 1 and page.locator('#cdRail .selected').count() == 0 and page.inner_text('#cdEndHead').lower() == 'abspann', 'Abspann zuerst geschlossen'); shot(page, 'countdown')
    page.click('#cdRail .page-card'); check(page.is_visible('#cdLine1') and page.get_attribute('#cdRail .page-card', 'aria-expanded') == 'true' and page.inner_text('#cdEndHead').lower() == 'abspann · seite 1', 'Antippen öffnet die Felder'); shot(page, 'countdown_seite')
    page.click('#cdRail .page-card'); check(page.is_hidden('#cdEdit'), 'noch einmal antippen schließt')
    page.select_option('#cdFont', '1'); page.fill('#cdText2', 'NOCH '); page.click('[data-cd-hold=cdText2]'); check(page.input_value('#cdText2') == 'NOCH {s}' and page.input_value('#cdText') == '{s}', 'Sekunden in Zeile 2'); page.fill('#cdText2', ''); page.select_option('#cdFont', '3')
    # --- Ende: zwei dunkle Frames, zählen nicht zur Laufzeit; bei 79 Frames kein Platz
    check(page.evaluate("[cdCount(),cdAll(),cdFrame(40).some(Boolean),cdFrame(41).some(Boolean)]") == [40, 42, False, False], 'dunkles Ende'); check(page.evaluate("()=>{const d=RB_CD.d,a=d.dur,s=d.pages[0].sec;d.dur=60;d.pages[0].sec=19;const r=cdAll();d.dur=a;d.pages[0].sec=s;return r}") == 79, 'höchstens 79 Frames')
    # --- ohne Abspann
    page.click('#cdRail .page-card'); page.click('#cdPageDel'); check(page.locator('#cdRail .page-card').count() == 0 and page.is_visible('#cdPageAdd') and page.is_hidden('#cdEdit') and page.inner_text('#cdEndSum') == 'kein Abspann' and 'Bei Null schaltet sich' in page.inner_text('#cdInfo'), 'letzte Seite löschbar'); shot(page, 'countdown_ohne')
    box = page.locator('#cdPageAdd').bounding_box(); check(box['height'] >= 44 and box['width'] >= 44, 'Plus-Kachel groß genug')
    check(page.evaluate("[cdCount(),cdAll(),cdValid(RB_CD.d),cdProblem()]") == [30, 32, True, ''] and page.evaluate("cdFrame(29).some(Boolean)&&!cdFrame(30).some(Boolean)"), 'nach der 1 sofort dunkel')
    page.click('#cdSend'); page.wait_for_function("__mock.requests.filter(r=>r.path==='/api/anim/send').at(-1)?.data.off==='30'", timeout=20000); put = page.evaluate("__mock.requests.filter(r=>r.path==='/api/anim/put'&&r.data.frames).at(-1).data.frames"); check(put == '32', f'32 Frames, Laufzeit 30 s: {put}')
    page.evaluate("cdSave()"); page.wait_for_function('!RB_CLK.busy'); page.click('#cdPageAdd'); check(page.evaluate("RB_CD.d.pages.length") == 1 and page.is_visible('#cdEdit') and page.evaluate("document.activeElement.id") == 'cdLine1', 'Seite neu anlegen')
    # --- Zielzeit nennt den Tag
    T = "m=>{const t=new Date(Date.now()+m*60000);RB_CD.d.time=String(t.getHours()).padStart(2,'0')+':'+String(t.getMinutes()).padStart(2,'0');RB_CD.d.start='at';cdRender();return [new Date(cdAt().zero).getDate()===new Date().getDate(),cdEl('Info').textContent]}"
    for m in (-2, 30, 600, 1200): same, text = page.evaluate(T, m); check(text.startswith('Null um' if same else 'Null morgen um'), f'{m} min: {text}')
    # --- Danach: fehlender Inhalt sperrt erst, wenn die Liste da ist
    page.evaluate("()=>{RB_CD.d.start='now';RB_NEXT.cd.set([1,77]);RB_CD.d.x=[1,77];rbFresh.lib=0;cdRender()}"); check(not page.is_disabled('#cdSend') and page.evaluate("RB_NEXT.cd.problem()") == '', 'Liste lädt noch: keine Sperre')
    page.evaluate("rbFresh.lib=Date.now()"); page.wait_for_function("document.getElementById('cdSend').disabled"); check('gibt es nicht mehr' in page.inner_text('#cdWarn') and 'Inhalt fehlt' in page.locator('#cdNext select').inner_text(), 'fehlt: Hinweis und gesperrt')
    page.click('#cdNext [data-next="0"]'); check(not page.is_disabled('#cdSend'), 'Tafel aus: wieder frei')
    for w in (320, 390, 1280):
        page.set_viewport_size({'width': w, 'height': 844})
        for v in ("navigate('settings')", "rbSubOpen('sign')", "rbSubOpen('wifi')", "rbSubOpen('lang')", "rbSubOpen('backup')", "navigate('clock');clkTab(true)", "navigate('diagnostics');document.getElementById('rbAnimTest').open=true"):
            page.evaluate(v); page.wait_for_timeout(80); check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'), f'{v} passt bei {w} px')
        shot(page, f'diagnose_{w}'); page.evaluate("navigate('settings')"); shot(page, f'einstellungen_{w}'); page.evaluate("navigate('clock');clkTab(true)"); shot(page, f'countdown_{w}')
    check(not errs, f'Fehler in der Konsole: {errs[:3]}'); b.close()
    # --- Schrift nur umbenennen: Liste, Editor und Backup zeigen denselben Namen, auch beim zweiten Mal und aus dem Browserspeicher
    b = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'], **({'executable_path': clock['CHROME']} if clock['CHROME'] else {})); page = b.new_page(viewport={'width': 390, 'height': 844}); bad = []; page.on('pageerror', lambda e: bad.append(str(e))); page.on('dialog', lambda d: d.accept())
    html = (ROOT / 'web/index.html').read_text(encoding='utf8').replace('<script>', fonts['MOCK'] + '<script>', 1); page.route('http://rb.test/**', lambda r: r.fulfill(status=200, body=html, content_type='text/html; charset=utf-8')); page.goto('http://rb.test/', wait_until='domcontentloaded'); page.wait_for_function('!document.documentElement.classList.contains("rb-booting")', timeout=15000)
    bdf = 'STARTFONT 2.1\nFONT t\nSIZE 8 75 75\nFONTBOUNDINGBOX 6 8 0 -1\nSTARTPROPERTIES 2\nFONT_ASCENT 7\nFONT_DESCENT 1\nENDPROPERTIES\nCHARS 2\n' + ''.join(f'STARTCHAR c{c}\nENCODING {c}\nDWIDTH 6 0\nBBX 5 2 0 0\nBITMAP\nF8\n88\nENDCHAR\n' for c in (65, 66)) + 'ENDFONT\n'
    page.evaluate("navigate('fonts')"); page.set_input_files('#rbFontFile', {'name': 'Alt.bdf', 'mimeType': 'text/plain', 'buffer': bdf.encode()}); page.wait_for_selector('#fontDlg:not(.hidden)'); page.click('#feSave'); page.wait_for_function("RBF.items.at(-1)?.name==='Alt'&&document.getElementById('fontDlg').classList.contains('hidden')")
    i = page.evaluate('RBF.items.at(-1).id'); revs = [page.evaluate('RBF.items.at(-1).rev')]
    for name in ('Neu', 'Drei', 'Vier'):
        page.evaluate(f'feEdit({i})'); page.fill('#feName', name); page.click('#feSave'); page.wait_for_function(f"RBF.items.at(-1).name==='{name}'&&document.getElementById('fontDlg').classList.contains('hidden')"); page.evaluate(f'feEdit({i})'); got = page.input_value('#feName'); page.evaluate('feClose()'); revs.append(page.evaluate('RBF.items.at(-1).rev'))
        check(got == name and page.evaluate("async()=>(await v42Backup(null)).fonts.map(f=>f.name)") == [name], f'umbenannt: Editor zeigt {got} statt {name}')
    check(len(set(revs)) == 4, f'Kennung wechselt mit dem Namen: {revs}'); page.evaluate('RBF.data.clear();rbFontsLoad()'); page.wait_for_function(f'RBF.data.has({i})'); check(page.evaluate(f'RBF.data.get({i}).name') == 'Vier', 'aus dem Browserspeicher aktuell')
    # --- Entwurf passt nicht in den Browser: Hinweis statt stiller Verlust
    page.evaluate(f'feEdit({i})'); check(page.is_hidden('#feDraftNote'), 'ohne Grund kein Hinweis'); page.evaluate("()=>{Storage.prototype.__s=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='rb-font-draft')throw Error('voll');return this.__s(k,v)};feTouch();feDraftSave()}"); check(page.is_visible('#feDraftNote'), 'Hinweis bei vollem Browserspeicher')
    page.evaluate("()=>{Storage.prototype.setItem=Storage.prototype.__s;feTouch();feDraftSave()}"); check(page.is_hidden('#feDraftNote') and page.evaluate("!!localStorage.getItem('rb-font-draft')"), 'Hinweis verschwindet wieder')
    check(not bad, f'Fehler in der Konsole: {bad[:3]}'); b.close()
print(f'FAILS: {len(fails)}')
if not fails: print('PASS Browser 0.9.2.1: Uhrstart, zwei Geräte, Schriftname, Inhalt danach, Zieltag, ohne Abspann, Entwurfshinweis, Einstellungen')
sys.exit(bool(fails))
