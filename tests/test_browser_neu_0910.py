"""v0.9.1 im echten Chrome mit simulierter API: Vorschau wechselt beim Scrollen hoechstens einmal die Groesse, Drehen-Knoepfe,
frei einstellbare Abstaende beim Schriftimport, Farben aus einer Quelle.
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
    page.click('[data-sub-open=sign]'); page.click('[data-flip="1"]'); page.wait_for_timeout(200)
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
    adv = lambda: page.evaluate("[65,72,32].map(c=>feGet(c).adv)")
    check(adv() == [8, 8, 8] and page.is_hidden('#feSpaceOwn'), f'Voreinstellung: Abstaende wie in der Datei {adv()}')
    page.evaluate("$('feMore').open=true"); page.click('[data-space=own]')
    for want in (16, 0):
        for _ in range(20):
            page.click('#feGapMore' if want else '#feGapLess')
        check(page.inner_text('#feGap') == str(want) and adv()[:2] == [4 + want] * 2, f'Abstand frei bis {want}: {page.inner_text("#feGap")} {adv()}')
    for _ in range(3): page.click('#feGapMore')
    for _ in range(34): page.click('#feWordMore')
    check(page.inner_text('#feWord') == '32' and adv() == [7, 7, 29], f'Wortabstand getrennt: {adv()}')
    page.click('[data-space=file]'); check(adv() == [8, 8, 8], 'Zurueck zu den Originalabstaenden')
    check(not errs, f'Fehler in der Konsole: {errs[:2]}'); ctx.close()
    b.close()
if not fails: print('PASS Browser 0.9.1: Vorschau ruhig, Drehen, Farben, Abstaende')
sys.exit(bool(fails))
