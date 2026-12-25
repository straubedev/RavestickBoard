"""v0.9.1 im echten Chrome mit simulierter API: Vorschau wechselt beim Scrollen hoechstens einmal die Groesse, Drehen-Knoepfe,
frei einstellbare Abstaende beim Schriftimport, Testseite /test (Senden, Antworten, Messung, Neustart, Protokoll), Farben aus einer Quelle.
Aufruf: python tests/test_browser_neu_0910.py"""
import json, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / 'tests/test_browser_ui_0804.py').read_text(encoding='utf8')
ns = {'__file__': str(ROOT / 'tests/test_browser_ui_0804.py'), 'sys': sys, 're': re, 'json': json, 'Path': Path}
argv = sys.argv; sys.argv = ['x']; exec(src[:src.index('with sync_playwright() as pw:')], ns); sys.argv = argv
fails = []
def check(ok, label):
    if not ok: fails.append(label); print('FAIL', label)
REC = """()=>{const pv=document.querySelector(window.__sel);window.__n=0;let c=pv.classList.contains('rb-compact');new MutationObserver(()=>{const k=pv.classList.contains('rb-compact');if(k!==c){c=k;window.__n++;}}).observe(pv,{attributes:true,attributeFilter:['class']});}"""
th = (ROOT / 'firmware/RavestickBoard_v0_9_1/RavestickBoard_Test.h').read_text(encoding='utf8')
test_page = th[th.index('R"HTML(') + 7:th.index(')HTML"')]
with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, args=['--no-sandbox'], executable_path='/usr/bin/google-chrome')
    # 1) Vorschau: ein Scrollweg, hoechstens ein Wechsel
    for w, h in ((390, 844), (1360, 700)):
        ctx, page, errs = ns['boot'](b, w, h, touch=w < 500)
        for view, sel in (('clock', '#view-clock .clk-sticky'), ('editor', '#view-editor .preview-sticky')):
            page.evaluate(f"navigate('{view}')"); page.wait_for_timeout(300)
            if view == 'editor': page.evaluate("setTab('pages')"); page.wait_for_timeout(200)
            page.evaluate(f"window.__sel='{sel}'"); page.evaluate(REC)
            bad = []
            for y in range(20, 240, 20):
                page.evaluate("scrollTo(0,0)"); page.wait_for_timeout(260); page.evaluate("window.__n=0")
                page.evaluate(f"scrollTo(0,{y})"); page.wait_for_timeout(600)
                if page.evaluate("window.__n") > 1: bad.append(y)
            check(not bad, f'{w}px {view}: Vorschau wackelt bei {bad}')
        check(not errs, f'Fehler in der Konsole: {errs[:2]}')
        ctx.close()
    # 2) Drehen
    ctx, page, errs = ns['boot'](b, 390, 844, touch=True)
    page.evaluate("()=>{const f=window.fetch;window.__rot=[];window.fetch=async(p,o={})=>{if(String(p).startsWith('/api/rotate')){__rot.push(new URLSearchParams(o.body).get('value'));const j={ok:true,message:'Ausrichtung wird gesendet …'};return {ok:true,status:202,json:async()=>j,text:async()=>JSON.stringify(j)};}return f(p,o);};navigate('settings');}")
    page.click('[data-flip="1"]'); page.wait_for_timeout(200)
    page.wait_for_function("!document.documentElement.classList.contains('rb-tx')", timeout=20000)
    page.click('[data-flip="0"]'); page.wait_for_timeout(200)
    check(page.evaluate('__rot') == ['1', '0'], f'Drehen sendet 1 und 0: {page.evaluate("__rot")}')
    # 3) Farben: Vorschau, Animation und Auswahl aus einer Quelle
    check(page.evaluate("RbAnim.CSS.slice(1,8).every((c,i)=>Object.values(COLORS).some(v=>String(v).toLowerCase()===c.toLowerCase()||JSON.stringify(v).toLowerCase().includes(c.toLowerCase())))"), 'Tafelfarben kommen aus einer Quelle')
    # 4) Abstaende beim Import: Original oder frei
    page.evaluate("navigate('fonts')")
    rows = {65: ['60', '90', 'F0', '90'], 72: ['90', 'F0', '90', '90'], 32: ['00'] * 4, 49: ['20', '60', '20', '20']}
    bdf = 'STARTFONT 2.1\nFONT t\nSIZE 8 75 75\nFONTBOUNDINGBOX 8 8 0 0\nSTARTPROPERTIES 2\nFONT_ASCENT 7\nFONT_DESCENT 1\nENDPROPERTIES\nCHARS 4\n' + ''.join(
        f'STARTCHAR c{c}\nENCODING {c}\nSWIDTH 500 0\nDWIDTH 8 0\nBBX 8 4 0 0\nBITMAP\n' + '\n'.join(r) + '\nENDCHAR\n' for c, r in sorted(rows.items())) + 'ENDFONT\n'
    page.set_input_files('#rbFontFile', {'name': 'test.bdf', 'mimeType': 'text/plain', 'buffer': bdf.encode()}); page.wait_for_selector('#fontDlg:not(.hidden)')
    adv = lambda: page.evaluate("[65,72,32].map(c=>FE.glyphs.get(c).adv)")
    check(adv() == [8, 8, 8] and page.is_hidden('#feSpaceOwn'), f'Voreinstellung: Abstaende wie in der Datei {adv()}')
    page.click('[data-space=own]')
    for want in (16, 0):
        for _ in range(20):
            page.click('#feGapMore' if want else '#feGapLess')
        check(page.inner_text('#feGap') == str(want) and adv()[:2] == [4 + want] * 2, f'Abstand frei bis {want}: {page.inner_text("#feGap")} {adv()}')
    for _ in range(3): page.click('#feGapMore')
    for _ in range(34): page.click('#feWordMore')
    check(page.inner_text('#feWord') == '32' and adv() == [7, 7, 29], f'Wortabstand getrennt: {adv()}')
    page.click('[data-space=file]'); check(adv() == [8, 8, 8], 'Zurueck zu den Originalabstaenden')
    check(not errs, f'Fehler in der Konsole: {errs[:2]}'); ctx.close()
    # 5) Testseite
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, accept_downloads=True); page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append(str(e))); page.on('dialog', lambda d: d.accept())
    st = {'boot': '11', 'log': '', 'busy': 0, 'posts': []}
    def api(r):
        u = r.request.url.split('rb.test')[1]; J = 'application/json'
        if u == '/test': return r.fulfill(status=200, body=test_page, content_type='text/html; charset=utf-8')
        if u == '/api/test/log': return r.fulfill(status=200, body=st['boot'] + '\n' + st['log'], content_type='text/plain; charset=utf-8')
        if u == '/api/status':
            st['busy'] = max(0, st['busy'] - 1); return r.fulfill(status=200, body=json.dumps({'state': 'sending' if st['busy'] else 'ok'}), content_type=J)
        st['posts'].append((u, r.request.post_data))
        if u.endswith('countdown'): st['busy'] = 2; st['log'] += '1 s | Countdown\n'
        if u.endswith('mark'): st['log'] += '2 s | LOS! gesehen: +0,4 s\n'; return r.fulfill(status=200, body=json.dumps({'ok': True, 'message': 'LOS! gesehen: +0,4 s'}), content_type=J)
        r.fulfill(status=202, body=json.dumps({'ok': True, 'message': 'x'}), content_type=J)
    page.route('http://rb.test/**', api); page.goto('http://rb.test/test')
    check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'), 'Testseite passt aufs Handy')
    page.click('[data-c="300,1,off"]'); page.wait_for_function("document.getElementById('bar').textContent==='Countdown läuft.'", timeout=8000)
    check(st['posts'][0][0] == '/api/test/countdown' and 'total=300&style=1&end=off' in st['posts'][0][1], f'Countdown senden: {st["posts"]}')
    page.locator('[data-m]').first.click(); page.wait_for_timeout(300)
    check('+0,4 s' in page.inner_text('#bar') and '+0,4 s' in page.inner_text('#log'), 'Messung steht in Leiste und Protokoll')
    page.locator('[data-n="4 LOS steht"] button').first.click()
    long = 'Sehr lange Notiz ' * 60; page.fill('#t', long); page.click('#note')
    st['boot'] = '12'; st['log'] = '1 s | nach Neustart\n'; page.reload(); page.wait_for_timeout(400)
    with page.expect_download() as dl: page.click('#save')
    text = Path(dl.value.path()).read_text(encoding='utf8')
    check(all(x in text for x in ('+0,4 s', 'nach Neustart', 'Start 11', 'Start 12', long.strip(), '4 LOS steht: Etwa 10 Sekunden')), 'Protokoll uebersteht den Neustart vollstaendig')
    if len(sys.argv) > 1: page.screenshot(path=sys.argv[1] + '/testseite.png', full_page=True)
    page.click('#clear'); page.reload(); check('+0,4 s' not in page.inner_text('#log'), 'Protokoll geleert')
    check(not errs, f'Fehler auf der Testseite: {errs[:2]}'); b.close()
if not fails: print('PASS Browser 0.9.1: Vorschau ruhig, Drehen, Farben, Abstaende, Testseite')
sys.exit(bool(fails))
