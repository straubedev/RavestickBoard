"""v0.8.5.1: Uhrzeit-Seite: Bedienfeld am Seitenende (kein Ueberdecken), Pillentext in Zeilen, Zeitformat „Wie dieses Geraet“,
Zeichen gestalten und Symbole in der Uhr (Platzhalter als Einheit), beide Zeilen faerbbar, Verlauf, Speichern/Laden.
Aufruf: python tests/test_browser_clock_0851.py [Screenshot-Ordner]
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
        info:r(document.getElementById('clkInfo')),fmt:r(document.getElementById('clkFmt')),col2:r(document.getElementById('clkColorRow2')),
        docH:document.documentElement.scrollHeight,vis:getComputedStyle(document.getElementById('clkColorRow2')).display}}""")

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'], **({'executable_path': CHROME} if CHROME else {}))
    for (w, h, touch, label) in [(390, 844, True, 'iPhone'), (375, 667, True, 'SE'), (1440, 900, False, 'Laptop')]:
        ctx, page, errs = boot(browser, w, h, touch=touch)
        page.evaluate(MOCK)
        page.evaluate("navigate('clock')"); page.wait_for_timeout(400)
        page.select_option('#clkLayout', '1'); page.wait_for_timeout(200)   # zweizeilig: laengstes Formular
        g = rects(page)
        check(g['dock']['t'] >= g['last']['b'] - 1, f'{label}: Bedienfeld liegt unter dem Formular, ueberdeckt nichts (Dock oben {g["dock"]["t"]}, Formular unten {g["last"]["b"]})')
        check(g['dock']['t'] >= g['panel']['b'] - 1, f'{label}: Bedienfeld steht hinter dem Kasten (Kasten unten {g["panel"]["b"]})')
        check(g['vis'] != 'none' and g['col2']['b'] <= g['dock']['t'], f'{label}: „Farbe · Zeile 2“ ist sichtbar und nicht verdeckt')
        pal = page.evaluate("()=>{const a=document.querySelector('#clkColors1 .swatch:last-of-type'),s=[...document.querySelectorAll('#clkColors1 .swatch')].pop(),b=document.querySelector('#clkColors1 .swatch-more');const ra=s.getBoundingClientRect(),rb=b.getBoundingClientRect();return {sw:Math.round(ra.top),pal:Math.round(rb.top),w:Math.round(rb.width)}}")
        check(abs(pal['sw'] - pal['pal']) <= 3 and pal['w'] > 20, f'{label}: Palettenknopf steht in derselben Zeile wie die Farben: {pal}')
        if SHOTS:
            page.evaluate("window.scrollTo(0,0)"); page.screenshot(path=str(SHOTS / f'uhr_{label}_oben.png'))
            page.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); page.screenshot(path=str(SHOTS / f'uhr_{label}_unten.png'))
        check(not errs, f'{label}: keine Konsolenfehler {errs[:2]}')
        ctx.close()

    # ---------------------------------------------------------------- Pille (iPhone)
    ctx, page, errs = boot(browser, 390, 844, touch=True); page.evaluate(MOCK)
    page.evaluate("navigate('clock')"); page.wait_for_timeout(300)
    page.evaluate("clkWait('Übertragung mit Wartezeit\\nStart in 5\\u00a0s · die Uhr zeigt ab\\u00a008:19')"); page.wait_for_timeout(500)
    pill = page.evaluate("""()=>{const t=document.querySelector('.rb-tx-pill .rb-tx-text'),s=document.querySelector('.rb-tx-pill>span'),spans=[...t.children],
      d=document.getElementById('rbDock').getBoundingClientRect(),b=s.getBoundingClientRect();
      return {n:spans.length,t:spans.map(x=>x.textContent),inside:b.top>=d.top-1&&b.bottom<=d.bottom+1&&b.left>=d.left-1&&b.right<=d.right+1,
        lines:spans.map(x=>Math.round(x.getBoundingClientRect().height/parseFloat(getComputedStyle(x).lineHeight)))}}""")
    check(pill['n'] == 2 and pill['t'][1].startswith('Start in 5\u00a0s'), f'Pille: zwei Zeilen, „5 s“ zusammenhaengend: {pill["t"]}')
    check(pill['inside'], f'Pille liegt innerhalb des Bedienfelds {pill}')
    check(all(x == 1 for x in pill['lines']), f'Pille: jede Zeile bricht nicht weiter um {pill["lines"]}')
    if SHOTS: page.screenshot(path=str(SHOTS / 'pille_iPhone.png'))
    page.evaluate("clkWait('')"); page.wait_for_timeout(500)
    page.evaluate("clkWait('Übertragung mit Wartezeit\\nStart in 12\\u00a0s · die Uhr zeigt ab\\u00a008:19\\nzum Abbrechen die Kurzwahl erneut antippen')"); page.wait_for_timeout(500)
    pill = page.evaluate("""()=>{const s=document.querySelector('.rb-tx-pill>span'),d=document.getElementById('rbDock').getBoundingClientRect(),b=s.getBoundingClientRect();return {inside:b.top>=d.top-1&&b.bottom<=d.bottom+1,h:Math.round(b.height),dh:Math.round(d.height)}}""")
    check(pill['inside'], f'Pille mit Kurzwahl-Hinweis (drei Zeilen) passt ins Bedienfeld {pill}')
    page.evaluate("clkWait('')")
    ctx.close()

    # ---------------------------------------------------------------- Zeitformat, Stile, Symbole, Dialog
    ctx, page, errs = boot(browser, 390, 844, touch=True); page.evaluate(MOCK)
    page.evaluate("navigate('clock')"); page.wait_for_timeout(300)
    check(page.input_value('#clkFmt') == '0' and 'Wie dieses' in page.evaluate("clkEl('Fmt').selectedOptions[0].textContent"), 'Zeitformat steht auf „Wie dieses Geraet“')
    for h12, want in [(True, 12), (False, 24)]:
        page.evaluate(f"""()=>{{const o=Intl.DateTimeFormat.prototype.resolvedOptions;if(!window.__ro)window.__ro=o;Intl.DateTimeFormat.prototype.resolvedOptions=function(){{const r=window.__ro.call(this);r.hour12={str(h12).lower()};return r;}};}}""")
        page.evaluate("clkRender()")
        r = page.evaluate("""()=>{const d=clkDesign(),t=new Date(2026,11,21,13,5,0);return {eff:clkFmtOf(d),f:d.f,s:clkSubst('{h}:{m} {ap}',t,d),hint:clkEl('FmtHint').textContent}}""")
        want_s = '01:05 PM' if want == 12 else '13:05'
        check(r['f'] == 0 and r['eff'] == want and r['s'] == want_s, f'Wie dieses Geraet ({want} h): {r}')
        check('Dein Gerät' in r['hint'] and ('AM oder PM' in r['hint'] if want == 12 else 'nichts an' in r['hint']), f'Hinweis erklaert {{ap}}: {r["hint"]}')
    page.select_option('#clkFmt', '24'); r = page.evaluate("clkSubst('{h}:{m} {ap}',new Date(2026,11,21,13,5,0),clkDesign())")
    check(r == '13:05', f'fest 24 Stunden unabhaengig vom Geraet: {r}')
    page.select_option('#clkFmt', '12'); r = page.evaluate("clkSubst('{h}:{m} {ap}',new Date(2026,11,21,13,5,0),clkDesign())")
    check(r == '01:05 PM', f'fest 12 Stunden: {r}')
    page.select_option('#clkFmt', '24')

    # --- Platzhalter als Einheit farbig, Rest anders
    page.fill('#clkLine1', '{h}:{m}')
    r = page.evaluate("""()=>{rbInClock(()=>{rbSync('a');RBS.a.c[0]=4;});    // nur das erste Zeichen von {h} rot
      const d=clkDesign(),sub=clkSubst(d.a,new Date(2026,11,21,7,9,0),d);
      return {a:d.a,sub,codes:[...d.a].map(c=>c.codePointAt(0).toString(16)),px:[...new Set(clkRaster(clkPage(d,new Date(2026,11,21,7,9,0))))].sort()}}""")
    check('\u0094{h}' in r['a'], f'Platzhalter {{h}} wird als Ganzes rot gesetzt: {r["codes"]}')
    check(re.fullmatch(r'\u0094\{h\}\u0090:\{m\}', r['a']) is not None, f'Stilmarken stehen nur vor und nach dem Platzhalter: {r["codes"]}')
    check(r['sub'] == '\u009407\u0090:09', f'Nach dem Ersetzen: ein Farbwechsel fuer beide Ziffern {[hex(ord(c)) for c in r["sub"]]}')
    check(4 in r['px'] and 7 in r['px'], f'Vorschau zeigt Rot und Weiss: {r["px"]}')
    # Speichern und Laden bringt Stil zurueck
    page.fill('#clkName', 'Rot'); page.click('#clkSave'); page.wait_for_timeout(300)
    saved = json.loads(page.evaluate("__mock.requests.filter(r=>r.path==='/api/clock/save').pop().data"))
    check(saved['d'][0]['a'] == r['a'], 'Design speichert den Text mit Stilmarken')
    page.fill('#clkLine1', 'X'); page.evaluate("rbInClock(()=>rbSync('a'))")
    page.select_option('#clkDesigns', '1'); page.click('#clkLoadBtn'); page.wait_for_timeout(200)
    r2 = page.evaluate("()=>({t:clkEl('Line1').value,c:RBS.a.c.slice(),enc:clkDesign().a})")
    check(r2['t'] == '{h}:{m}' and r2['c'][:3] == [4, 4, 4] and r2['enc'] == r['a'], f'Laden stellt Text und Zeichenfarben her: {r2}')
    # Altes Design ohne Marken bleibt lesbar
    ok = page.evaluate("()=>{const d={id:9,n:'alt',a:'{h}:{m}',b:'',l:3,g:1,c:7,d:7,f:24,z:1,m:30};return clkValid(d)}")
    check(ok, 'Design im alten Format (f=24, ohne Marken) bleibt gueltig')

    # --- Dialog „Zeichen gestalten“ in der Uhr
    page.fill('#clkLine1', '{h}:{m}'); page.evaluate("rbInClock(()=>{rbSync('a');RBS.a.c.fill(0);})")
    page.evaluate("clkRender()")
    check(page.locator('#clkzOpen').count() == 1, 'Palette-Knopf bei den Farben der Uhr')
    page.click('#clkzOpen'); page.wait_for_timeout(300)
    check(page.evaluate("rbz.open") and page.evaluate("!document.getElementById('rbz').classList.contains('hidden')"), 'Dialog Zeichen gestalten oeffnet in der Uhr')
    n = page.evaluate("document.querySelectorAll('#rbzGrids .rbz-tile').length")
    check(n == 7, f'Dialog zeigt {n} Kacheln fuer {{h}}:{{m}}')
    page.locator('#rbzGrids .rbz-tile').nth(0).click(); page.wait_for_timeout(100)
    sel = page.evaluate("[...rbz.sel.a].sort()")
    check(sel == [0, 1, 2], f'Antippen von „{{“ waehlt den ganzen Platzhalter {{h}}: {sel}')
    page.locator('#rbzColors .rbz-sw[data-color="3"]').first.click(); page.wait_for_timeout(200)
    r = page.evaluate("()=>({c:RBS.a.c.slice(),a:clkDesign().a})")
    check(r['c'][:3] == [3, 3, 3] and r['c'][3:] == [0, 0, 0, 0], f'Farbe gilt fuer {{h}} als Ganzes: {r["c"]}')
    page.click('#rbzUndo'); page.wait_for_timeout(200)
    check(page.evaluate("RBS.a.c.slice(0,3)") == [0, 0, 0], 'Rueckgaengig im Dialog stellt die Farbe zurueck')
    page.click('#rbzRedo'); page.wait_for_timeout(200)
    check(page.evaluate("RBS.a.c.slice(0,3)") == [3, 3, 3], 'Wiederherstellen setzt sie wieder')
    if SHOTS: page.screenshot(path=str(SHOTS / 'dialog_uhr.png'))
    page.click('#rbzClose'); page.wait_for_timeout(200)
    check(page.evaluate("!rbz.open"), 'Dialog schliesst')
    # --- Zeilenfarbe loescht einzeln gesetzte Zeichenfarben (wie im Blocktext)
    page.evaluate("clkSwatches()"); page.locator('#clkColors1 .swatch').nth(1).click(); page.wait_for_timeout(100)
    check(page.evaluate("RBS.a.c.every(x=>x===0)") and page.evaluate("RB_CLK.c1") != 7, 'Zeilenfarbe setzt alle Zeichen auf die Zeilenfarbe')
    page.evaluate("RB_CLK.c1=7;clkSwatches();clkRender()")

    # --- Symbol aus dem Symbolfenster
    check(page.locator('[data-symbol-target="clkLine1"]').count() == 1 and page.locator('[data-symbol-target="clkLine2"]').count() == 1, 'Symbolknoepfe an beiden Textfeldern')
    before = page.evaluate("rbPageLinePx(clkDesign().a,3)")
    page.click('[data-symbol-target="clkLine1"]'); page.wait_for_timeout(400)
    check(page.evaluate("!document.getElementById('symbolOverlay').classList.contains('hidden')"), 'Symbolfenster oeffnet')
    page.locator('#symbolOverlay button[data-symbol]').first.click(); page.wait_for_timeout(200)
    page.evaluate("closeSymbolPicker()")
    v = page.input_value('#clkLine1')
    check(len(v) > len('{h}:{m}') and v.endswith(('{h}:{m}',)) is False or len(v) > 7, f'Symbol steht im Textfeld: {v!r}')
    after = page.evaluate("rbPageLinePx(clkDesign().a,3)")
    check(after > before, f'Breitenpruefung zaehlt das Symbol mit ({before} -> {after} Pixel)')
    page.evaluate("clkRender()")
    r = page.evaluate("()=>{const d=clkDesign();return {n:codepoints(clkEl('Line1').value).length,c:RBS.a.chars.length,send:!clkEl('Send').disabled}}")
    check(r['n'] == r['c'], f'Stilfelder bleiben zum Text passend: {r}')

    # --- Zweizeilig: beide Zeilen einzeln faerbbar
    page.fill('#clkLine1', 'ES IST'); page.select_option('#clkLayout', '1'); page.fill('#clkLine2', '{h}:{m}')
    page.evaluate("clkSwatches()"); page.wait_for_timeout(100)
    page.locator('#clkColors1 .swatch').nth(0).click(); page.locator('#clkColors2 .swatch').nth(2).click(); page.wait_for_timeout(100)
    px = page.evaluate("""()=>{const d=clkDesign(),r=clkRaster(clkPage(d,new Date(2026,11,21,7,9,0))),W=RbAnim.W;const top=new Set(),bot=new Set();
      for(let y=0;y<16;y++)for(let x=0;x<W;x++){const v=r[y*W+x];if(v)(y<8?top:bot).add(v);}return {c1:d.c,c2:d.d,top:[...top],bot:[...bot]}}""")
    check(px['c1'] != px['c2'] and px['top'] == [px['c1']] and px['bot'] == [px['c2']], f'Zeile 1 und Zeile 2 in je eigener Farbe in der Vorschau: {px}')
    page.click('#clkzOpen'); page.wait_for_timeout(300)
    check(page.evaluate("document.querySelectorAll('#rbzGrids .rbz-tile').length") == 6 + 7, 'Dialog zeigt bei zweizeilig beide Zeilen')
    page.click('#rbzClose')
    check(not errs, f'keine Konsolenfehler {errs[:3]}')
    ctx.close()
print('FAILS:', len(fails))
for f in fails: print('  -', f)
if fails: sys.exit(1)
print('PASS Uhrzeit 0.8.5.1 (Bedienfeld, Pille, Zeitformat, Zeichen gestalten, Symbole, Zeilenfarben).')
