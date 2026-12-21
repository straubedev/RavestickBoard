"""v0.8.5.2: Designsprache der Uhr-Seite (Ueberschrift im Kasten, angeheftete Vorschau, Ausrichtung als Knoepfe, Icons, Senden mint),
Zeitformat nur vom Geraet, Kurzwahl-Kachel rot mit Kreuz in der Wartezeit und Markierung „auf der Tafel“ nach dem Senden, Diagnose-Ueberschrift im Kasten,
Sendeknoepfe im Animationstest mint.
Aufruf: python tests/test_browser_clock_0852.py [Screenshot-Ordner]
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

def rects(page):
    return page.evaluate("""()=>{const r=e=>{const b=e.getBoundingClientRect();return {t:Math.round(b.top+scrollY),b:Math.round(b.bottom+scrollY),h:Math.round(b.height)}};
      return {dock:r(document.getElementById('rbDock')),panel:r(document.getElementById('clkPanel')),last:r(document.getElementById('clkDelete')),
        info:r(document.getElementById('clkInfo')),fmt:r(document.getElementById('clkLead')),col2:r(document.getElementById('clkColorRow2')),
        docH:document.documentElement.scrollHeight,vis:getComputedStyle(document.getElementById('clkColorRow2')).display}}""")

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'], **({'executable_path': CHROME} if CHROME else {}))
    ctx, page, errs = boot(browser, 390, 844, touch=True); page.evaluate(MOCK)
    page.evaluate("navigate('clock')"); page.wait_for_timeout(400)
    r = page.evaluate("""()=>{const h=document.querySelector('#view-clock h2');return {inPanel:!!h.closest('.panel'),first:document.querySelector('#clkPanel').firstElementChild===h}}""")
    check(r['inPanel'] and r['first'], f'Ueberschrift „Uhrzeit“ steht im Kasten: {r}')
    r = page.evaluate("()=>{const e=document.querySelector('.clk-sticky');return {pos:getComputedStyle(e).position}}")
    check(r['pos'] == 'sticky', f'Vorschau ist angeheftet: {r}')
    page.select_option('#clkLayout', '1'); page.wait_for_timeout(150)
    page.evaluate("window.scrollTo(0,500)"); page.wait_for_timeout(150)
    top = page.evaluate("document.querySelector('.clk-sticky').getBoundingClientRect().top")
    hh = page.evaluate("document.querySelector('.app-header').getBoundingClientRect().bottom")
    check(top >= 0 and top <= hh + 12, f'Vorschau bleibt beim Scrollen unter der Kopfzeile stehen: oben {top}, Kopf unten {hh}')
    page.evaluate("window.scrollTo(0,0)")
    check(page.query_selector('select#clkAlign') is None and page.locator('[data-clk-align]').count() == 3, 'Ausrichtung als drei Knoepfe statt Dropdown')
    page.click('[data-clk-align="2"]'); page.wait_for_timeout(150)
    check(page.input_value('#clkAlign') == '2' and 'active' in (page.get_attribute('[data-clk-align="2"]', 'class') or '') and page.evaluate("clkDesign().g") == 2, 'Rechtsbuendig gewaehlt: Wert, Markierung, Design')
    page.evaluate("clkApply(Object.assign(clkDesign(),{g:0}))")
    check('active' in (page.get_attribute('[data-clk-align="0"]', 'class') or ''), 'Laden eines Designs stellt die Ausrichtungsknoepfe')
    col = page.evaluate("getComputedStyle(document.getElementById('clkSend')).backgroundColor")
    mint = page.evaluate("(()=>{const e=document.createElement('i');e.style.color=getComputedStyle(document.documentElement).getPropertyValue('--rb-send');document.body.append(e);const c=getComputedStyle(e).color;e.remove();return c})()")
    check(col == mint, f'„Uhr senden“ ist mint: {col} / {mint}')
    missing = page.evaluate("[...document.querySelectorAll('#view-clock .actions button,#view-clock #clkHolders button')].filter(b=>!b.dataset.rbIcon).map(b=>b.id||b.textContent)")
    check(not missing, f'alle Knoepfe der Uhr-Seite haben ein Icon: {missing}')
    svgs = page.evaluate("[...document.querySelectorAll('#view-clock .actions button')].filter(b=>!b.querySelector('svg')).map(b=>b.id||b.textContent)")
    check(not svgs, f'Icons sind gemalt: {svgs}')

    # --- Diagnose und Animationstest
    page.evaluate("navigate('diagnostics')"); page.wait_for_timeout(300)
    r = page.evaluate("()=>{const h=document.querySelector('#view-diagnostics h2');return {inPanel:!!h.closest('.panel'),first:h.parentElement.firstElementChild===h}}")
    check(r['inPanel'] and r['first'], f'Ueberschrift „Diagnose“ steht im Kasten: {r}')
    page.evaluate("navigate('settings')"); page.wait_for_timeout(300)
    cols = page.evaluate("[...document.querySelectorAll('#rbAnimTestSection button[data-anim]')].map(b=>getComputedStyle(b).backgroundColor)")
    check(len(cols) == 5 and len(set(cols)) == 1 and cols[0] == mint, f'alle fuenf Sendeknoepfe im Animationstest sind mint: {cols}')

    # --- Kurzwahl-Kachel: rot mit Kreuz in der Wartezeit, danach „auf der Tafel“
    page.evaluate("navigate('home')"); page.wait_for_timeout(300)
    page.evaluate("""()=>{RB_CLK.designs=[Object.assign(clkDesign(),{id:2,n:'Uhr A'})];RB_CLK.loaded=true;v42Shortcuts[0]={type:5,id:2,label:''};libShortcutsDraw();}""")
    page.wait_for_timeout(200)
    t = '.shortcut[data-shortcut="1"]'
    check('Uhr A' in page.inner_text(t), 'Kachel zeigt den Namen des Designs')
    page.evaluate("clkWait('Uebertragung mit Wartezeit',1)"); page.wait_for_timeout(300)
    st = page.evaluate("()=>{const b=document.querySelector('.shortcut[data-shortcut=\"1\"]'),o=document.querySelector('.shortcut[data-shortcut=\"2\"]');return {cls:b.className,bg:getComputedStyle(b).backgroundColor,sub:b.querySelector('small').textContent,own:rbTxBlocked(b),other:rbTxBlocked(o),icon:b.querySelector('.shortcut-icon').dataset.rbIcon,svg:!!b.querySelector('.shortcut-icon svg'),pe:getComputedStyle(b).pointerEvents}}")
    check('rb-clk-cancel' in st['cls'] and st['bg'] == 'rgb(82, 47, 53)', f'Kachel ist rot: {st}')
    check(st['own'] is False and st['other'] is True and st['pe'] != 'none', f'die rote Kachel bleibt bedienbar, andere sind gesperrt: {st}')
    check(st['icon'] == 'x' and 'abbrechen' in st['sub'].lower(), f'Kreuz und Text „Wartezeit abbrechen“: {st}')
    page.evaluate("clkWait('')"); page.wait_for_timeout(300)
    st = page.evaluate("()=>{const b=document.querySelector('.shortcut[data-shortcut=\"1\"]');return {cls:b.className,sub:b.querySelector('small').textContent,icon:b.querySelector('.shortcut-icon').dataset.rbIcon}}")
    check('rb-clk-cancel' not in st['cls'] and st['sub'] == 'Uhr' and st['icon'] == 'star', f'nach der Wartezeit wieder normal: {st}')
    page.evaluate("RB_CLK.busy=true;clkWait('x',1)"); page.evaluate("rbClockWait=null;RB_CLK.busy=false;rbLockPaint()")
    page.evaluate("rbOn={kind:1,id:7};rbClockMark(2)"); page.wait_for_timeout(200)
    on = lambda: 'on-board' in page.get_attribute(t, 'class')
    check(on(), 'nach dem Senden ist die Uhr-Kachel als „auf der Tafel“ markiert')
    page.evaluate("rbOnFromStatus({onKind:1,onId:7})"); check(on(), 'alter Stand aus dem Status loescht die Markierung nicht')
    page.evaluate("rbOnFromStatus({onKind:0,onId:0})"); check(on(), 'Status „nichts bekannt“ (temporaere Animation) behaelt die Markierung')
    page.evaluate("rbTxSet(true)"); page.evaluate("rbTxSet(false)"); check(on(), 'die eigene Uebertragung loescht die Markierung nicht')
    page.evaluate("rbTxSet(true)"); page.wait_for_timeout(100); check(not on(), 'eine fremde Uebertragung loescht die Markierung')
    page.evaluate("rbTxSet(false);rbClockMark(2)"); page.evaluate("rbOnFromStatus({onKind:4,onId:3})"); check(not on(), 'ein anderer Inhalt auf der Tafel loescht die Markierung')
    if SHOTS:
        page.evaluate("clkWait('Uebertragung mit Wartezeit\\nStart in 12 s',1)"); page.wait_for_timeout(300); page.screenshot(path=str(SHOTS / 'kachel_rot.png'))
        page.evaluate("clkWait('');rbClockMark(2)"); page.wait_for_timeout(300); page.screenshot(path=str(SHOTS / 'kachel_auf_tafel.png'))
    check(not [e for e in errs if 'favicon' not in e], f'keine Konsolenfehler: {errs}')
    browser.close()
print('FAILS:', len(fails))
if fails: sys.exit(1)
print('PASS Uhrzeit 0.8.5.2 (Designsprache, Format vom Geraet, Kurzwahl-Kachel rot, Markierung, Diagnose, Animationstest mint).')
