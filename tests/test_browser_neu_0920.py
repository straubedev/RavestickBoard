"""v0.9.2 im echten Chrome mit simulierter API: Countdown (Bilder, Balken, Farben, Abspann, Senden, Uhrzeit, Abbruch), Inhalt
danach für Uhr und Countdown, lernende Zeitschätzung, Uhr-Designs im Backup, TTF-Import, Menü-Icons, Farben nur aus Tokens.
Aufruf: python tests/test_browser_neu_0920.py [Ordner für Bildschirmfotos]. Der TTF-Teil braucht das Paket fonttools."""
import io, json, re, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
SHOTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
src = (ROOT / 'tests/test_browser_clock_085.py').read_text(encoding='utf8')
ns = {'__file__': str(ROOT / 'tests/test_browser_clock_085.py'), '__name__': 'x'}
argv = sys.argv; sys.argv = ['x']; exec(src[:src.index('\nwith sync_playwright() as pw:')], ns); sys.argv = argv
fails = []
def check(ok, label):
    if not ok: fails.append(label); print('FAIL', label)
html = (ROOT / 'web/index.html').read_text(encoding='utf8')
# --- Farben: im JavaScript keine festen Farbwerte außer der Tabelle der LED-Farben und Schwarz als Bildinhalt
js = '\n'.join(re.findall(r'<script>(.*?)</script>', html, re.S))
hexes = [(m.group(0), l.strip()[:60]) for l in js.split('\n') if 'const CSS=[' not in l for m in re.finditer(r"['\"]#[0-9a-fA-F]{3,8}['\"]", l)]
rest = [x for x in hexes if x[0] != "'#000'"]
check(len([x for x in hexes if x[0] == "'#000'"]) <= 2 and not rest, f'feste Farben im Code: {rest[:4]}')
css = html[html.index('<style>'):html.index('</style>')]; root = css[css.index(':root{'):css.index('}', css.index(':root{'))]; names = set(re.findall(r'(--rb-[a-z0-9-]+):', css))
used = set(re.findall(r'var\((--rb-[a-z0-9-]+)\)', html)); check(not used - names - set(re.findall(r"'(--rb-[a-z0-9-]+)'", html)), f'unbekannte Tokens: {sorted(used - names)[:5]}')
new = '\n'.join(l for l in css.split('\n') if re.match(r'\s*(\.fe-|#fe|\.cd-|\.rb-seg|\.rb-next|\.rb-draft|#rbLangs|\.rb-font)', l))
check(new.count('{') > 30 and not re.search(r'#[0-9a-fA-F]{3,8}\b', new), f'Stil von Schriften und Countdown nur mit Tokens: {re.findall(r"#[0-9a-fA-F]{3,8}", new)[:4]}')

def ttf(px, upm=1000, overlap=0):
    """Kleine Pixelschrift als TTF: jedes Quadrat ein eigener Umriss."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    art = {'H': ['#...#', '#...#', '#####', '#...#', '#...#'], 'n': ['....', '###.', '#..#', '#..#', '#..#'], 'g': ['.##', '#.#', '.##', '..#', '##.'], 'A': ['.#.', '#.#', '###', '#.#', '#.#'], 'E': ['###', '#..', '##.', '#..', '###'], 'o': ['...', '.#.', '#.#', '#.#', '.#.'], '5': ['###', '#..', '##.', '..#', '##.']}
    u = upm / px; low = {'g': 2}; gl, wd = {'.notdef': TTGlyphPen(None).glyph(), 'space': TTGlyphPen(None).glyph()}, {'.notdef': (500, 0), 'space': (round(3 * u), 0)}
    for c, rows in art.items():
        pen = TTGlyphPen(None)
        for y, r in enumerate(rows):
            for x, v in enumerate(r):
                if v != '#': continue
                a, b, l, t = [round(q) for q in (x * u - overlap, (len(rows) - 1 - y - low.get(c, 0)) * u - overlap, (x + 1) * u + overlap, (len(rows) - y - low.get(c, 0)) * u + overlap)]
                pen.moveTo((a, b)); pen.lineTo((a, t)); pen.lineTo((l, t)); pen.lineTo((l, b)); pen.closePath()
        gl[c] = pen.glyph(); wd[c] = (round((len(rows[0]) + 1) * u), 0)
    f = FontBuilder(upm, isTTF=True); f.setupGlyphOrder(list(gl)); f.setupCharacterMap({32: 'space', **{ord(c): c for c in art}}); f.setupGlyf(gl); f.setupHorizontalMetrics(wd)
    f.setupHorizontalHeader(ascent=upm, descent=-300); f.setupNameTable({'familyName': 'T', 'styleName': 'R'}); f.setupOS2(); f.setupPost(); o = io.BytesIO(); f.save(o); return o.getvalue(), art, low

MORE = r"""()=>{const m=window.__mock,base=window.fetch;m.status={};
 window.fetch=async(path,opt={})=>{const p=String(path).split('?')[0],arg=new URLSearchParams(opt.body||String(path).split('?')[1]||''),J=o=>({ok:true,status:200,json:async()=>o,text:async()=>JSON.stringify(o)});
  if(p==='/api/anim/send'){m.requests.push({path:p,t:Date.now(),data:Object.fromEntries(arg)});return J({ok:true,message:'Animation angenommen.'});}
  if(p==='/api/status'){const r=await base(path,opt),d=await r.json();return J({...d,...m.status});}
  return base(path,opt);};}"""
FRAME = "i=>{const p=cdFrame(i),o=[];for(let y=0;y<16;y++)o.push(Array.from(p.slice(y*64,y*64+64)).join(''));return o}"

with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'], **({'executable_path': ns['CHROME']} if ns['CHROME'] else {}))
    ctx, page, errs = ns['boot'](b, 390, 844, touch=True)
    page.on('dialog', lambda d: d.accept()); page.evaluate(ns['CLOCK_MOCK']); page.evaluate(MORE); sends = lambda: [r['data'] for r in page.evaluate("__mock.requests") if r['path'] == '/api/anim/send']
    def shot(n):
        if SHOTS: SHOTS.mkdir(parents=True, exist_ok=True); page.wait_for_timeout(200); page.screenshot(path=str(SHOTS / f'{n}.png'), full_page=True)
    # --- Menü: jeder Punkt behält sein Symbol
    icons = page.evaluate("Object.fromEntries([...document.querySelectorAll('#mainMenu [data-nav]')].map(b=>[b.dataset.nav,b.dataset.rbIcon]))")
    check(icons == {'home': 'star', 'editor': 'pencil-sparkles', 'library': 'library', 'programs': 'list-video', 'animations': 'image-play', 'clock': 'clock', 'fonts': 'case-sensitive', 'ambience': 'spray-can', 'diagnostics': 'bug', 'settings': 'wrench'}, f'Menü-Icons: {icons}')
    check(page.evaluate("[...document.querySelectorAll('#mainMenu [data-nav]')].every(b=>b.dataset.rbPainted===b.dataset.rbIcon)"), 'alle Icons gezeichnet')
    # --- Umschalter
    page.evaluate("navigate('clock')"); page.wait_for_function('fontReady'); page.wait_for_timeout(200)
    check([page.get_attribute(i, 'data-rb-icon') for i in ('#clkTabClock', '#clkTabCd')] == ['clock', 'clock-fading'] and page.is_visible('#clkPanel') and page.is_hidden('#cdPanel'), 'Umschalter: Uhrzeit zuerst')
    page.click('#clkTabCd'); check(page.is_hidden('#clkPanel') and page.is_visible('#cdPanel') and page.inner_text('#clkHead') == 'Countdown', 'Countdown sichtbar'); shot('countdown')
    # --- Bilder: Dauer, Farben, Balken, Abspann mit Blinken
    page.fill('#cdDur', '20'); page.press('#cdDur', 'Tab')
    check(page.evaluate('cdCount()') == 30, 'ein Bild je Sekunde, Abspann 10 s')
    cols = page.evaluate("Array.from({length:20},(_,i)=>[...new Set(cdFrame(i))].filter(Boolean).join())")
    check(cols == ['2'] * 10 + ['6'] * 6 + ['4'] * 4, f'Farbverlauf: {cols}')
    bars = page.evaluate("Array.from({length:20},(_,i)=>cdFrame(i).slice(15*64).reduce((n,v)=>n+(v?1:0),0))"); check(bars == [-(-(20 - i) * 64 // 20) for i in range(20)], f'Balken: {bars}')
    lit = page.evaluate("Array.from({length:10},(_,i)=>cdFrame(20+i).some(Boolean))"); check(lit == [True, False] * 5, f'Abspann blinkt: {lit}')
    f0 = page.evaluate(FRAME, 0); check(any(c != '0' for c in f0[0]) and set(f0[12]) == {'0'} and '0' not in f0[13], 'Ziffern oben, eine Zeile Luft, Balken unten')
    page.click('[data-cd-fmt="1"]'); page.click('[data-cd-col="one"]'); page.click('#cdColorOne [data-color="5"]'); check(page.evaluate("[cdSub('{s}',59),cdSub('{S}!',5),[...new Set(cdFrame(3))].filter(Boolean).join()]") == ['0:59', '0:05!', '5'], 'Anzeige 0:59 und feste Farbe')
    page.click('[data-cd-fmt="0"]'); page.click('[data-cd-col="flow"]')
    page.select_option('#cdFont', '0'); check(page.is_visible('#cdBarHint') and page.evaluate('cdLayout()') is None, 'Engschrift: kein Platz für den Balken'); page.select_option('#cdFont', '3')
    page.fill('#cdText', 'NOCH LANGE {s}'); check('breit' in page.inner_text('#cdWarn') and page.is_disabled('#cdSend'), 'zu breit: Warnung und gesperrt'); page.fill('#cdText', '{s}')
    # --- Abspann als Seiten, Zeichen einzeln färben, Rückgängig
    page.click('#cdPageAdd'); page.fill('#cdLine1', 'Neues'); page.select_option('#cdLayout', '1'); page.fill('#cdLine2', 'Jahr'); page.fill('#cdSec', '30'); page.press('#cdSec', 'Tab')
    check(page.evaluate('[cdCount(),RB_CD.d.pages.length,RB_CD.d.pages[1].sec]') == [39, 2, 9] and page.is_disabled('#cdPageAdd'), 'Abspann höchstens 19 s')
    check(page.evaluate('RB_CD.i') == 30, 'Vorschau springt auf die bearbeitete Seite')
    page.click('#cdzOpen'); page.wait_for_selector('#rbz:not(.hidden)'); page.evaluate("rbzToggle('a',0)"); page.evaluate("document.querySelector('#rbzColors .rbz-sw[data-color=\"4\"]').click()"); page.click('#rbzDone')
    check(page.evaluate("RB_CD.d.pages[1].line1") == '\x94N\x90eues' and page.evaluate("[...new Set(cdFrame(30))].filter(Boolean).sort().join()") == '4,7', f'Zeichenfarbe im Abspann: {page.evaluate("JSON.stringify(RB_CD.d.pages[1].line1)")}')
    page.click('#cdRail .page-card >> nth=0'); check(page.input_value('#cdLine1') == 'LOS!' and page.input_value('#cdSec') == '10', 'Seite 1 zurück in den Feldern')
    page.evaluate("activeView='clock'"); check(page.evaluate("clkDesign().a") == '{h}:{m}', 'die Uhr bleibt unberührt'); shot('abspann')
    # --- Danach
    page.click('#cdNext [data-next="3"]'); check(page.is_disabled('#cdSend') and 'Danach' in page.inner_text('#cdWarn'), 'ohne Auswahl gesperrt'); page.select_option('#cdNext select', '4')
    check('folgt „Rot“' in page.inner_text('#cdInfo'), page.inner_text('#cdInfo'))
    page.click('#cdSend'); page.wait_for_function("__mock.requests.some(r=>r.path==='/api/anim/send')", timeout=20000); check(sends()[-1] == {'temp': '1', 'off': '39', 'next': '3', 'nextId': '4'}, f'Senden: {sends()}')
    put = page.evaluate("__mock.requests.find(r=>r.path==='/api/anim/put').data"); check(put['frames'] == '41' and put['ms'] == '1000' and put['name'] == 'Countdown', f'{ {k: put[k] for k in put if k != "data"} }')
    # --- Zeitschätzung lernt aus der gemeldeten Dauer; unsinnige Werte zählen nicht
    a = page.evaluate("rbTxFrame"); page.evaluate("__mock.status={state:'ok',animTx:2200+41*450}"); page.wait_for_function('!rbTxLearn', timeout=15000); check(page.evaluate('rbTxFrame') == round((a + 450) / 2) and page.evaluate("localStorage.getItem('rb-tx-frame')") == str(round((a + 450) / 2)), 'Schätzung gelernt')
    page.evaluate("rbTxLearn=39;rbTxLearned({state:'ok',animTx:999999});rbTxLearn=39;rbTxLearned({state:'error',animTx:20000})"); check(page.evaluate('[rbTxFrame,rbTxLearn]') == [round((a + 450) / 2), 0], 'Ausreißer verworfen')
    # --- Null um Uhrzeit: Zeitpunkt, zu knapp, lange Wartezeit ohne Sperre, Abbruch
    page.click('[data-cd-start="at"]')
    at = page.evaluate("()=>{RB_CD.d.time='00:00';const t=new Date(2026,11,31,20,0,0).getTime(),a=cdAt(t);return [new Date(a.zero).toString().slice(4,21),a.zero-a.send]}"); check(at[0] == 'Jan 01 2027 00:00' and at[1] == 20000 + round(page.evaluate('rbAnimEst(41)')), f'Mitternacht: {at}')
    near = page.evaluate("()=>{const t=new Date(Date.now()+59000);t.setSeconds(0,0);return String(t.getHours()).padStart(2,'0')+':'+String(t.getMinutes()).padStart(2,'0')}")
    left = page.evaluate("t=>{RB_CD.d.time=t;return cdAt().send-Date.now()-cdLead()}", near)
    if left < 0: page.evaluate("cdRender()"); check('zu knapp' in page.inner_text('#cdInfo'), 'zu knapp: Hinweis')
    page.evaluate("()=>{const t=new Date(Date.now()+3*3600e3);RB_CD.d.time=String(t.getHours()).padStart(2,'0')+':'+String(t.getMinutes()).padStart(2,'0');cdRender();}"); n = len(sends()); page.click('#cdSend'); page.wait_for_timeout(700)
    check('Abbrechen · Start in 2 h' in page.inner_text('#cdSend') and not page.evaluate("document.documentElement.classList.contains('rb-tx')"), f'lange Wartezeit sperrt nichts: {page.inner_text("#cdSend")}')
    page.click('#cdSend'); page.wait_for_function('!RB_CLK.busy'); check(page.inner_text('#cdSend') == 'Countdown senden' and len(sends()) == n, 'Abbruch sendet nichts')
    # kurzer Weg: Uhrzeit gleich, Browser-Uhr verschoben
    r = page.evaluate("""async()=>{const real=Date.now,z=new Date(real());z.setHours(12,0,0,0);RB_CD.d.time='12:00';const need=cdLead()+rbAnimEst(cdAll())+RB_CD.d.dur*1000+1500,shift=z.getTime()-need-real.call(Date);
      Date.now=()=>real.call(Date)+shift;const from=__mock.requests.length;await cdRun();const s=__mock.requests.slice(from).find(q=>q.path==='/api/anim/send');const out=s?s.t+RB_CD.d.dur*1000+rbAnimEst(cdAll())-z.getTime():null;Date.now=real;return out;}""")
    check(r is not None and abs(r) < 300, f'Null fällt auf die Uhrzeit (Abweichung {r} ms)')
    # --- Einstellungen überstehen das Neuladen
    page.evaluate("cdSave()"); saved = page.evaluate("JSON.parse(localStorage.getItem('rb-countdown'))"); check(page.evaluate("d=>cdValid(d)&&!cdValid({...d,dur:61})&&cdValid({...d,pages:[]})", saved), 'gespeicherte Einstellungen gültig')
    # --- Uhr mit Danach, Design, Backup hin und zurück mit neuen Nummern
    page.click('#clkTabClock'); page.evaluate("libraryItems.length||refreshLibrary()"); page.wait_for_function('libraryItems.length>0'); lib = page.evaluate("libraryItems.find(r=>!r.corrupt).id")
    page.click('#clkNext [data-next="1"]'); check(page.is_disabled('#clkSend'), 'Uhr: ohne Auswahl gesperrt'); page.select_option('#clkNext select', str(lib)); page.fill('#clkName', 'Danach'); page.click('#clkSave'); page.wait_for_function("RB_CLK.designs.length===1")
    check(page.evaluate('RB_CLK.designs[0].x') == [1, lib], 'Design merkt sich den Inhalt'); shot('uhr')
    bk = page.evaluate("v42Backup(null,{clocks:true})"); check(len(bk['clocks']) == 1 and lib in [x['id'] for x in bk['items']], 'Backup: Design samt Inhalt')
    page.evaluate("clkChange(v=>{v.d=[];v.s=['Deutsch'];})"); page.wait_for_function("RB_CLK.designs.length===0")
    bk['clocks'].append({**bk['clocks'][0], 'id': 2, 'n': 'Farbe', 'x': [3, 2]}); bk['clocks'].append({**bk['clocks'][0], 'id': 3, 'n': 'Ohne Ziel', 'x': [2, 77]}); bk['shortcuts'] = [{'type': 5, 'id': 2, 'label': 'Uhr'}]
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / 'b.json'; f.write_text(json.dumps(bk))
        for k in range(2):
            page.set_input_files('#libImport', str(f)); page.wait_for_function("RB_CLK.designs.length===3&&!document.querySelector('label[for=libImport]').classList.contains('rb-working')", timeout=30000)
    d = page.evaluate('RB_CLK.designs'); check([x['n'] for x in d] == ['Danach', 'Farbe', 'Ohne Ziel'] and d[0]['x'] == [1, lib] and d[1]['x'] == [3, 2] and 'x' not in d[2], f'Designs wiederhergestellt, zweiter Import ohne Doppelte: {d}')
    check(json.loads(page.evaluate('__mock.clockData'))['s'] == ['Deutsch'], 'Sprachen bleiben neben den Designs erhalten')
    # --- TTF: Größe von selbst erkannt, auch bei überlappenden Quadraten; Punkte stimmen
    try: import fontTools
    except ImportError: print('SKIP TTF: Paket fonttools fehlt')
    else:
        page.evaluate("navigate('fonts')")
        for px, upm, over in ((8, 1000, 0), (12, 2048, 0), (16, 1000, 5), (9.6, 960, 0)):
            data, art, low = ttf(px, upm, over); page.set_input_files('#rbFontFile', {'name': 'Pixel.ttf', 'mimeType': 'font/ttf', 'buffer': data}); page.wait_for_selector('#fontDlg:not(.hidden)')
            got = page.evaluate("cs=>[FE.src.auto,FE.asc,FE.desc,...cs.map(c=>{const p=FE.src.px(c.codePointAt(0));return [p.adv,p.px.map(q=>q.join()).sort().join(' ')]})]", list(art))
            want = [[len(r[0]) + 1, ' '.join(sorted(f'{x},{len(r) - 1 - y - low.get(c, 0)}' for y, l in enumerate(r) for x, v in enumerate(l) if v == '#'))] for c, r in art.items()]
            check(abs(got[0] - px) < .35 and got[1:3] == [5, 2] and got[3:] == want, f'TTF {px} px: {got[:3]}'); page.click('#feCancel')
        for head, word in ((b'OTTO', 'TrueType-Umrisse'), (b'wOF2', 'WOFF'), (b'\0\0\0\0', 'keine TTF')):
            page.set_input_files('#rbFontFile', {'name': 'x.ttf', 'mimeType': 'font/ttf', 'buffer': head + b'\0' * 60}); page.wait_for_function("w=>document.getElementById('status').textContent.includes(w)", arg=word)
    # --- Breiten
    for w in (320, 390, 1280):
        page.set_viewport_size({'width': w, 'height': 844}); page.evaluate("navigate('clock');clkTab(true)"); page.wait_for_timeout(150); check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'), f'Countdown passt bei {w} px')
        check(page.evaluate("scrollTo(0,0);document.getElementById('clkTabs').getBoundingClientRect().bottom<=document.querySelector('#view-clock .clk-sticky').getBoundingClientRect().top+.5"), f'Vorschau verdeckt den Umschalter nicht bei {w} px')
        shot(f'breite_{w}')
    check(not errs, f'Fehler in der Konsole: {errs[:3]}'); b.close()
print(f'FAILS: {len(fails)}')
if not fails: print('PASS Browser 0.9.2: Countdown, Danach, Zeitschätzung, Uhr-Designs im Backup, TTF, Icons, Tokens')
sys.exit(bool(fails))
