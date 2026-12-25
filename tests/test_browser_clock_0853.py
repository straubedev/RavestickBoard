"""v0.8.5.3: Uhr-Seite nach dem Hardwaretest 0.8.5.2: Vorschau als eigene, schrumpfende Box ohne durchscheinenden Inhalt,
Umschalter 24 h / 12 h, kurze Texte, Knoepfe „Stunde“/„Minute“ mit list-clock, „Design speichern“ gelb, weiches Scrollen zur Pille,
Pille ohne Abbrechen-Hinweis, Laufzeit an den ESP32 (Tafel aus am Ende), Markierung endet mit der Uhr, Diagnose bleibt im Rahmen.
Aufruf: python tests/test_browser_clock_0853.py [Screenshot-Ordner]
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
if SHOTS: SHOTS.mkdir(parents=True, exist_ok=True)

MOCK = r"""()=>{const m=window.__mock;m.clockData='';m.requests=[];const base=window.fetch;
 window.fetch=async function(path,opt={}){const p=String(path).split('?')[0],arg=new URLSearchParams(opt.body||'');
  const reply=(obj,status=200)=>{const s=JSON.stringify(obj);return {ok:status<400,status,json:async()=>JSON.parse(s),text:async()=>s};};
  if(p==='/api/clock'){return reply({ok:true,data:m.clockData});}
  if(p==='/api/clock/save'){m.requests.push({path:p,data:arg.get('data')});m.clockData=arg.get('data');return reply({ok:true,message:'ok'});}
  return base(path,opt);};}"""

GAP = """()=>{const h=document.querySelector('.app-header').getBoundingClientRect(),p=document.querySelector('.clk-sticky .panel').getBoundingClientRect(),
 fixed=getComputedStyle(document.querySelector('.app-header')).position==='fixed',y0=fixed?1:Math.ceil(h.bottom),bad=[];
 for(let y=y0;y<p.top+6;y++)for(let x=p.left+1;x<p.right;x+=6){const e=document.elementFromPoint(x,y);if(e&&!e.closest('.clk-sticky')&&!e.closest('.app-header')&&e.closest('#clkPanel'))bad.push([Math.round(x),y,e.id||e.className]);}
 return {bad:bad.slice(0,4),n:bad.length,gap:Math.round(p.top-y0)}}"""
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'], **({'executable_path': CHROME} if CHROME else {}))
    for label, w, h in (('iPhone', 390, 844), ('SE', 375, 667), ('Laptop', 1440, 900)):
        ctx, page, errs = boot(browser, w, h, touch=w < 500); page.evaluate(MOCK)
        page.evaluate("navigate('clock')"); page.wait_for_timeout(400)
        full = page.evaluate("document.getElementById('clkCanvas').getBoundingClientRect().width")
        check(page.evaluate("document.querySelector('.clk-sticky .panel').contains(document.getElementById('clkCanvas'))&&!document.getElementById('clkPanel').contains(document.getElementById('clkCanvas'))"), f'{label}: Vorschau hat eine eigene Box')
        if SHOTS: page.screenshot(path=str(SHOTS / f'uhr3_{label}_oben.png'))
        for y in (30, 200, 330, 470, 620):
            page.evaluate(f"window.scrollTo(0,{y})"); page.wait_for_timeout(300)
            g = page.evaluate(GAP); check(g['n'] == 0, f'{label}: bei {y} px scheint nichts ueber der Vorschau durch: {g}')
        small = page.evaluate("document.getElementById('clkCanvas').getBoundingClientRect().width")
        check(0.55 < small / full < 0.7, f'{label}: Vorschau schrumpft beim Scrollen: {full:.0f} -> {small:.0f}')
        check(page.evaluate("getComputedStyle(document.querySelector('.clk-sticky h2')).display") == 'none', f'{label}: Ueberschrift weicht beim Schrumpfen')
        if SHOTS: page.screenshot(path=str(SHOTS / f'uhr3_{label}_klein.png'))
        page.evaluate("window.scrollTo(0,0)"); page.wait_for_timeout(400)
        check(abs(page.evaluate("document.getElementById('clkCanvas').getBoundingClientRect().width") - full) < 2, f'{label}: oben wieder gross')
        # Diagnose
        page.evaluate("navigate('diagnostics')"); page.wait_for_timeout(300)
        page.evaluate("document.getElementById('diagLog').textContent=Array.from({length:60},(_,i)=>i+' ms | Beispiel').join('\\n')")
        r = page.evaluate("()=>{const p=document.querySelector('#view-diagnostics .panel').getBoundingClientRect(),l=document.getElementById('diagLog').getBoundingClientRect(),d=document.getElementById('diagnostics').getBoundingClientRect();return {panel:Math.round(p.bottom),log:Math.round(l.bottom),all:Math.round(d.bottom)}}")
        check(r['log'] < r['panel'] and r['all'] <= r['panel'], f'{label}: Diagnose-Log bleibt im Rahmen: {r}')
        if SHOTS: page.screenshot(path=str(SHOTS / f'diag3_{label}.png'), full_page=True)
        ctx.close()

    ctx, page, errs = boot(browser, 390, 844, touch=True); page.evaluate(MOCK)
    page.evaluate("navigate('clock')"); page.wait_for_timeout(400)
    # Umschalter
    check(page.locator('[data-clk-fmt]').all_inner_texts() == ['24 h', '12 h'] and page.locator('[data-clk-fmt] svg').count() == 0, 'Umschalter 24 h / 12 h nur mit Text')
    page.click('[data-clk-fmt="12"]')
    r = page.evaluate("()=>{const d=clkDesign();return {f:d.f,s:clkSubst('{h}:{m}',new Date(2026,11,23,16,33),d),on:document.querySelector('[data-clk-fmt].active').dataset.clkFmt}}")
    check(r == {'f': 12, 's': '04:33', 'on': '12'}, f'12 h gewaehlt: {r}')
    page.evaluate("clkApply(Object.assign(clkDesign(),{f:24}))")
    r = page.evaluate("()=>{const d=clkDesign();return {f:d.f,s:clkSubst('{h}:{m}',new Date(2026,11,23,16,33),d),on:document.querySelector('[data-clk-fmt].active').dataset.clkFmt,al:document.querySelectorAll('[data-clk-align].active').length}}")
    check(r == {'f': 24, 's': '16:33', 'on': '24', 'al': 1}, f'Design mit 24 h geladen: {r}')
    # Knoepfe und Texte
    r = page.evaluate("[...document.querySelectorAll('#clkHolders button')].map(b=>[b.textContent.trim(),b.dataset.rbIcon,b.querySelectorAll('svg path,svg circle').length])")
    check(r == [['Stunde', 'list-clock', 5], ['Minute', 'list-clock', 5]], f'Platzhalterknoepfe: {r}')
    page.fill('#clkLine1', ''); page.click('#clkHolders button >> nth=0'); check(page.input_value('#clkLine1') == '{h}', 'Knopf „Stunde“ fuegt weiter {h} ein')
    page.fill('#clkLine1', '{h}:{m}')
    check(page.locator('#clkLead option').all_inner_texts() == ['mit führender Null', 'ohne führende Null'], 'fuehrende Null ohne Klammern')
    info = page.inner_text('#clkInfo'); check('Start zur nächsten erreichbaren vollen Minute' in info and 'Danach schaltet sich die Tafel aus.' in page.inner_text('#clkPanel') and len(info) < 180, f'kurzer Laufzeittext: {info}')
    page.fill('#clkMinutes', '79'); check('38' in page.inner_text('#clkInfo'), 'Text folgt der Laufzeit'); page.fill('#clkMinutes', '5')
    page.click('[data-clk-align="0"]'); check('Zentriert' not in page.inner_text('#clkInfo'), 'Hinweis zum Springen nur bei zentriert')
    page.fill('#clkName', 'Test')
    c = page.evaluate("[getComputedStyle(document.getElementById('clkSave')).backgroundColor,getComputedStyle(document.querySelector('[data-clk-fmt].active')).backgroundColor]")
    check(c[0] == c[1], f'„Design speichern“ im eingestellten Gelbton: {c}')
    # Vorschau zur vollen Minute
    page.evaluate("()=>{window.__n=0;const o=clkRender;clkRender=()=>{window.__n++;o();};const D=Date.now;window.__D=D;Date.now=()=>D()+60000;}"); page.wait_for_timeout(700)
    check(page.evaluate("window.__n") == 1, 'Vorschau wechselt sofort mit der Minute, sonst kein Neuzeichnen'); page.evaluate("Date.now=window.__D")
    # Senden: weich zur Pille, Laufzeit an den ESP32
    page.evaluate("()=>{window.__api=[];window.__up=0;const o=api;api=async(p,a)=>{if(p==='/api/anim/send'){window.__api.push(a);return {message:'ok'};}return o(p,a);};animUploadPayload=async()=>{window.__up++;};}")
    page.evaluate("document.getElementById('clkSend').scrollIntoView({block:'center'})"); page.wait_for_timeout(300)
    VIS = "()=>{const r=document.querySelector('.rb-tx-pill span').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight}"
    before = page.evaluate(VIS); page.click('#clkSend'); page.wait_for_timeout(1500)
    check(not before and page.evaluate(VIS), 'nach „Uhr senden“ ist die Pille zu sehen (vorher nicht)')
    txt = page.inner_text('.rb-tx-pill'); check('Wartezeit' in txt and 'bbrech' not in txt, f'Pille: {txt!r}')
    if SHOTS: page.screenshot(path=str(SHOTS / 'uhr3_pille.png'))
    y = page.evaluate('scrollY'); page.evaluate("RB_CLK.cancel=true"); page.wait_for_timeout(700)
    check(abs(page.evaluate('scrollY') - y) < 3, 'kein Zurueckscrollen nach dem Abbrechen')
    page.evaluate("()=>{window.__so=0;const e=document.getElementById('rbDock');e.scrollIntoView=()=>{window.__so++;};clkShowPill();}"); check(page.evaluate('window.__so') == 0, 'kein Scrollen, wenn die Pille schon sichtbar ist')
    page.evaluate("()=>{Date.now=()=>window.__D()+(window.__off||0);window.__off=0;const st=window.setTimeout;window.setTimeout=(f,ms,...a)=>{if(ms<=250)window.__off+=ms;return st(f,ms<=250?0:ms,...a);};}")
    page.evaluate("clkRun(Object.assign(clkDesign(),{id:3}),true)"); page.wait_for_timeout(4000)
    a = page.evaluate('window.__api'); check(len(a) == 1 and a[0].get('off') == '300' and a[0].get('temp') == '1', f'5 Minuten = 300 s an den ESP32: {a}')
    check(page.evaluate('window.__so') == 0, 'per Kurzwahl wird nicht gescrollt')
    check(page.evaluate('rbOn.kind') == 5, 'Uhr-Kachel ist markiert')
    page.evaluate("rbOnFromStatus({onKind:0,onId:0})"); check(page.evaluate('rbOn.kind') == 5, 'Markierung bleibt waehrend der Laufzeit')
    page.evaluate("window.__off+=320000;rbOnFromStatus({onKind:0,onId:0})"); check(page.evaluate('rbOn.kind') == 0, 'Markierung endet, wenn die Tafel aus ist')
    # Kurzwahl: beim Vorbereiten gesperrt wie alle anderen, rot und bedienbar erst in der Wartezeit
    page.evaluate("Date.now=window.__D;navigate('home')"); page.wait_for_timeout(300)
    page.evaluate("()=>{RB_CLK.designs=[Object.assign(clkDesign(),{id:2,n:'Uhr A'})];RB_CLK.loaded=true;v42Shortcuts[0]={type:5,id:2,label:''};libShortcutsDraw();window.__api=[];animUploadPayload=()=>new Promise(r=>{window.__upDone=r;});}")
    ST = "()=>{const b=document.querySelector('.shortcut[data-shortcut=\"1\"]');return {red:b.classList.contains('rb-clk-cancel'),locked:rbTxBlocked(b),cancel:!!RB_CLK.cancel,pill:document.querySelector('.rb-tx-pill').innerText,btn:!clkEl('Send').classList.contains('rb-stop')||clkEl('Send').disabled}}"
    page.evaluate("()=>{clkRunDesignId(2);}"); page.wait_for_timeout(400); r = page.evaluate(ST)
    check(not r['red'] and r['locked'] and r['btn'] and 'vorbereitet' in r['pill'], f'Vorbereiten: Kachel inaktiv wie die anderen, Abbrechen gesperrt: {r}')
    page.evaluate("()=>{clkRunDesignId(2);}"); check(not page.evaluate('RB_CLK.cancel'), 'Antippen beim Vorbereiten bricht nichts ab')
    page.evaluate("window.__upDone()"); page.wait_for_timeout(400); r = page.evaluate(ST)
    check(r['red'] and not r['locked'] and not r['btn'] and 'Wartezeit' in r['pill'], f'Wartezeit: Kachel rot und bedienbar: {r}')
    page.click('.shortcut[data-shortcut="1"]'); page.wait_for_timeout(700); r = page.evaluate(ST)
    check(not r['red'] and not page.evaluate('RB_CLK.busy') and page.evaluate('window.__api.length') == 0, f'Antippen bricht die Wartezeit ab, nichts gesendet: {r}')
    check(not [e for e in errs if 'favicon' not in e], f'keine Konsolenfehler: {errs}')
    browser.close()
print('FAILS:', len(fails))
if fails: sys.exit(1)
print('PASS Uhrzeit 0.8.5.3 (Vorschau-Box, Umschalter, Texte, Scrollen zur Pille, Tafel aus am Ende, Diagnose im Rahmen).')
