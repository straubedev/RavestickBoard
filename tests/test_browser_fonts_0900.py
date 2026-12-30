"""Eigene Schriften: BDF-Import, Abstände, Übersicht, Zeichen-Editor, Zusatzzeichen, Löschen, Backup, altes und neues
Dateiformat und Pixelgleichheit mit dem Firmware-Code.
Die Testschriften werden hier erzeugt. Weitere BDF-Dateien lassen sich über RB_BDF=<Pfad>[:<Pfad>…] zusätzlich prüfen.
Aufruf: python tests/test_browser_fonts_0900.py [Ordner für Bildschirmfotos]"""
import base64, json, os, random, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]; HOST=ROOT/'tests/host'
SHOTS=Path(sys.argv[1]) if len(sys.argv)>1 else None
tmp=Path(tempfile.mkdtemp()); fonts=tmp/'fonts'; fonts.mkdir()
subprocess.run([sys.executable,str(HOST/'build.py'),str(ROOT),str(tmp/'gen.cpp')],check=True)
subprocess.run(['g++','-std=c++17','-O1','-w','-I',str(HOST),'-o',str(tmp/'host'),str(tmp/'gen.cpp')],check=True)
html=(ROOT/'web/index.html').read_text(encoding='utf8')
ino=next((ROOT/'firmware').glob('RavestickBoard_v0_9_2_1/*.ino')).read_text(encoding='utf8')
blk=ino[ino.index('static const Glyph FONT[] = {'):]; blk=blk[:blk.index('};')]
base={}
for m in re.finditer(r"\{\s*(?:'(\\?.)'|(0x[0-9A-Fa-f]+|\d+))\s*,\s*\{([^}]*)\}\s*\}",blk):
    ch,num,rows=m.groups(); base[ord(ch[-1]) if ch else int(num,0)]=[int(x) for x in rows.split(',')]

def bdf(name,asc,desc,cap,cps,wide=5,x0=0,tall=0,default=None,fixed=False):
    """Zufällige, aber feste Muster: Großbuchstaben cap hoch, Umlaute zusätzlich tall höher, Kleinbuchstaben mit Unterlänge."""
    rnd=random.Random(name); out=['STARTFONT 2.1',f'FONT -test-{name}-Medium-R-Normal--{asc+desc}-0-75-75-P-0-ISO10646-1',f'SIZE {asc+desc} 75 75',
      f'FONTBOUNDINGBOX {wide} {asc+desc} 0 {-desc}','STARTPROPERTIES 5',f'FONT_ASCENT {asc}',f'FONT_DESCENT {desc}','CHARSET_REGISTRY "ISO10646"','CHARSET_ENCODING "1"']
    if default is not None: out.append(f'DEFAULT_CHAR {default}')
    out+=['ENDPROPERTIES',f'CHARS {len(cps)}']
    for cp in cps:
        c=chr(cp); w=wide+rnd.randint(-1,1); low=-desc if c.islower() else 0; top=cap+(tall if ord(c)>191 else 0); h=top-low
        rows=[]
        for y in range(h):
            v=rnd.getrandbits(w)|(1<<(w-1)) if (y in (0,h-1) or rnd.random()<.8) else 0
            if cp==32: v=0
            rows.append(f'{v<<((8-w%8)%8):0{(w+7)//8*2}X}')
        out+=[f'STARTCHAR U+{cp:04X}',f'ENCODING {cp}','SWIDTH 500 0',f'DWIDTH {wide+2 if fixed else w+1} 0',f'BBX {w} {h} {x0} {low}','BITMAP',*rows,'ENDCHAR']
    return '\n'.join(out+['ENDFONT',''])
ASCII=list(range(32,127)); UML=[ord(c) for c in 'ÄÖÜäöüß€']; CYR=list(range(0x410,0x450))+[0x401,0x451]
FILES={'klein.bdf':bdf('klein',6,1,5,ASCII+UML[:3]),'mittel.bdf':bdf('mittel',9,2,7,ASCII+UML,6,0,2),
       'gross.bdf':bdf('gross',13,3,12,ASCII+UML,9,-1,2),'kyrillisch.bdf':bdf('kyrillisch',8,2,7,ASCII+CYR,6,0,0,63),
       'riesig.bdf':bdf('riesig',9,2,7,ASCII+UML+list(range(0x100,0x180))+CYR+list(range(0x4E00,0x5300))+[0x1F600,0x1F601],6),'fest.bdf':bdf('fest',7,1,7,ASCII+UML,6,0,0,None,True)}
MAIN=[n for n in FILES if n not in ('riesig.bdf','fest.bdf')]
for p in filter(None,os.environ.get('RB_BDF','').split(':')): FILES[Path(p).name]=Path(p).read_text(encoding='latin-1')

MOCK=r'''<script>(()=>{const keep=JSON.parse(sessionStorage.getItem('x-fonts')||'null');sessionStorage.removeItem('x-fonts');const S=window.__S={fonts:new Map(keep?keep[1].map(([i,b])=>[i,Uint8Array.from(b)]):[]),next:keep?keep[0]:1,up:null,lib:[],nextLib:1,calls:[],fail:null,clock:localStorage.getItem('x-clock')||''};
const dec=t=>{t=t.replace(/-/g,'+').replace(/_/g,'/');while(t.length%4)t+='=';return Uint8Array.from(atob(t),c=>c.charCodeAt(0));};
const J=(o,st=200)=>({ok:st<400,status:st,json:async()=>o,text:async()=>JSON.stringify(o),arrayBuffer:async()=>new ArrayBuffer(0)});
const info=(id,b)=>{const v=new DataView(b.buffer);return {id,name:new TextDecoder().decode(b.subarray(14,14+b[12])),count:v.getUint16(4,true),two:b[6]&1,rev:(RbAnim.crc32(b.subarray(0,64))>>>0).toString(16).padStart(8,'0')};};
const used=(t,l)=>{const s=new Set();if(l>20&&l<100)s.add(l-20);if(l>100)s.add(l-100);if(!(l===1||l>100))for(const c of t||'')if(c>='\ue401'&&c<='\ue44f')s.add(c.charCodeAt(0)-0xE400);return s;};
window.fetch=async(url,opt={})=>{const [p,q]=String(url).split('?'),a=new URLSearchParams(opt.body||q||'');S.calls.push([p,Object.fromEntries(a)]);
 if(p==='/api/font')return J(%FONT%);
 if(p==='/api/fonts')return J({ok:true,ready:true,max:10,free:900000,items:[...S.fonts].sort((x,y)=>x[0]-y[0]).map(([i,b])=>info(i,b))});
 if(p==='/api/font/get'){const b=S.fonts.get(Number(a.get('id')));return b?{ok:true,status:200,arrayBuffer:async()=>b.slice().buffer}:J({ok:false},404);}
 if(p==='/api/font/delete'){S.fonts.delete(Number(a.get('id')));return J({ok:true});}
 if(p==='/api/font/put'){if(a.get('abort')){S.up=null;return J({ok:true});}const d=dec(a.get('data')),off=Number(a.get('off'));if(S.fail){const m=S.fail;S.fail=null;return J({ok:false,message:m},500);}
  if(!off)S.up={id:Number(a.get('id')),total:Number(a.get('total')),b:[]};S.up.b.push(...d);if(S.up.b.length<S.up.total)return J({ok:true,id:0});
  const id=S.up.id||S.next++;S.fonts.set(id,Uint8Array.from(S.up.b));return J({ok:true,id});}
 if(p==='/api/library')return J({ok:true,ready:true,items:S.lib.map(r=>({id:r.id,name:r.name,kind:'text',mode:2,layout:r.layout,fonts:[...new Set([...used(r.text,r.layout),...used(r.line2,r.layout)])]})),shortcuts:[],used:0,total:1500000});
 if(p==='/api/library/get')return J({ok:true,kind:'text',...S.lib.find(r=>r.id===Number(a.get('id')))});
 if(p==='/api/library/save'){const r=Object.fromEntries(a);r.layout=Number(r.layout);r.color1=Number(r.color1);r.color2=Number(r.color2);r.mode=Number(r.mode);r.id=S.nextLib++;S.lib.push(r);return J({ok:true,id:r.id});}
 if(p==='/api/program')return J({ok:true,pages:[{line1:'Hi',line2:'',layout:3,align:1,color1:6,color2:7,duration:7}],current:0});
 if(p==='/api/collections'||p==='/api/shortcuts')return J({ok:true,items:[]});
 if(p==='/api/anim/list')return J({ok:true,items:[],limit:40});
 if(p==='/api/clock')return J({ok:true,data:S.clock});
 if(p==='/api/clock/save'){S.clock=a.get('data');localStorage.setItem('x-clock',S.clock);return J({ok:true});}
 if(p==='/api/status')return J({ok:true,state:'idle',message:'Bereit'});
 return J({ok:true});};})();</script>'''.replace('%FONT%',json.dumps(base))
READ='''g=>{const hexes=Object.fromEntries(COLORS.map(c=>[c[2].toLowerCase(),c[1]])),rows=[];for(let y=0;y<H;y++){let r='';for(let x=0;x<W;x++){const d=g.getImageData(Math.round((x+.5)*10),Math.round((y+.5)*10),1,1).data,h='#'+[d[0],d[1],d[2]].map(v=>v.toString(16).padStart(2,'0')).join('');r+=hexes[h]!==undefined?String(hexes[h]):'.';}rows.push(r);}return rows;}'''
JS_TEXT='''([layout,c1,c2,a,bt])=>{const read='''+READ+''';const mk=(t,c)=>rbPageLineTokens(t,c,layout),cv=document.createElement('canvas');cv.width=640;cv.height=160;const g=cv.getContext('2d',{willReadFrequently:true});drawDots(g,10);
 const ta=mk(a,c1),w=rbTokenX(ta).width,two=rbTwo(layout);rbDrawTokens(g,ta,layout,two?0:rbTop(layout),two?0:(w<W?Math.floor((W-w)/2):0),10);if(two)rbDrawTokens(g,mk(bt,c2),layout,rbTop2(layout),0,10);
 return {rows:read(g),w:two?Math.max(w,rbTokenX(mk(bt,c2)).width):w};}'''
JS_PAGE='''([layout,align,c1,c2,a,b])=>{const read='''+READ+''';const cv=document.createElement('canvas');cv.width=640;cv.height=160;const g=cv.getContext('2d',{willReadFrequently:true});drawPage(g,{layout,align,color1:c1,color2:c2,line1:a,line2:b},10);return {rows:read(g),w:[rbPageLinePx(a,layout),rbTwo(layout)?rbPageLinePx(b,layout):0]};}'''
def host(*args,env=None):
    r=subprocess.run([str(tmp/'host'),*args],capture_output=True,text=True,env={**os.environ,'RB_FONTS':str(fonts),**(env or {})})
    assert r.returncode==0,(args[:3],r.stdout[:300],r.stderr[:300]); return r.stdout.strip().split('\n')
hx=lambda t:t.encode('utf8').hex()
F=lambda i:chr(0xE400+i); M=lambda n:chr(0x90+n)

with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True); page=ctx.new_page(); errs=[]; said=[]
    page.on('pageerror',lambda e:errs.append(str(e))); page.on('dialog',lambda d:(said.append(d.message),d.accept()))
    page.route('http://rb.test/**',lambda r:r.fulfill(status=200,body=html.replace('<script>',MOCK+'<script>',1),content_type='text/html; charset=utf-8'))
    def start():
        page.goto('http://rb.test/',wait_until='domcontentloaded'); page.wait_for_function('!document.documentElement.classList.contains("rb-booting")',timeout=15000)
    def shot(n):
        if SHOTS: SHOTS.mkdir(parents=True,exist_ok=True); page.wait_for_timeout(250); page.screenshot(path=str(SHOTS/f'{n}.png'))
    def imp(name,save=True):
        page.set_input_files('#rbFontFile',{'name':name,'mimeType':'application/octet-stream','buffer':FILES[name].encode('latin-1')})
        page.wait_for_selector('#fontDlg:not(.hidden)')
        if save:
            page.click('#feSave'); page.wait_for_function("document.getElementById('fontDlg').classList.contains('hidden')&&!FE.saving",timeout=20000)
            page.wait_for_function('RBF.items.length===RBF.data.size-RBF.extra.length')
            return page.evaluate('RBF.items.at(-1).id')
    start(); page.evaluate("navigate('fonts')")
    assert page.locator('#scrollLayout optgroup').count()==0
    # --- Import: alle Zeichen, Hinweis nur für gewählte Sprachen ---
    done=lambda name: page.wait_for_function("n=>document.getElementById('fontDlg').classList.contains('hidden')&&RBF.items.some(x=>x.name===n&&RBF.data.has(x.id))",arg=name,timeout=20000)
    miss=lambda: set(page.evaluate("[...document.querySelectorAll('#feMiss .fe-cell')].map(x=>x.textContent).join('')"))
    imp('klein.bdf',save=False)
    assert page.evaluate('FE.two&&FE.shift===7'),'5 px: zweizeilig mit 2 px Abstand'
    assert not miss() and page.is_hidden('#feMissBox'),'ohne Haken kein Hinweis'
    page.click('#feCancel'); assert 'Import abbrechen' in said[-1] and page.evaluate('RBF.items.length')==0 and page.is_hidden('#rbDraft')
    page.evaluate("navigate('settings')"); page.click('[data-sub-open=lang]'); page.check('#rbLangs [data-lang=Deutsch]'); page.wait_for_function("__S.clock.includes('Deutsch')")
    page.evaluate("navigate('fonts')"); imp('klein.bdf',save=False); assert miss()==set('ßäöü€'),miss()
    assert page.inner_text('#feBuild')=='3 Zeichen zusammensetzen'; page.click('#feBuild'); assert miss()==set('ß€') and page.evaluate("[228,246,252].every(c=>FE.set.has(c)&&!feCut(feGet(c),'one'))")
    shot('1_uebersicht'); page.click('#feCancel')
    ids={n:imp(n) for n in FILES if n!='fest.bdf'}
    assert page.evaluate("[...document.querySelectorAll('#scrollLayout optgroup option')].length")>=len(ids)
    kl,mi,gr,ky=(ids[n] for n in ('klein.bdf','mittel.bdf','gross.bdf','kyrillisch.bdf'))
    assert page.evaluate(f'RBF.items.find(x=>x.id==={gr}).two')==0,'12 px hohe Großbuchstaben: nur einzeilig'
    assert page.evaluate(f'RBF.data.get({ky}).glyphs.has(65)&&RBF.data.get({ky}).glyphs.has(0x430)'),'alle Zeichen der Datei kommen mit'
    shot('2_schriften')
    # --- Große Schrift: Gruppen, Teilanzeige, Suche, Löschen schon beim Import, übergangene Zeichen ---
    imp('riesig.bdf',save=False); n=page.evaluate('FE.set.size'); assert n>1400
    assert '2 Emojis und seltene Zeichen' in page.inner_text('#feLeft'),page.inner_text('#feLeft')
    assert page.evaluate("FE.set.has(0x4E00)") and page.locator('.fe-group').count()>=4
    shown=page.locator('#feGrid .fe-cell').count(); assert shown<n; page.click('#feGrid [data-more]'); assert page.locator('#feGrid .fe-cell').count()==n
    page.fill('#feFind','a'); assert set(page.evaluate("[...document.querySelectorAll('#feGrid .fe-cell')].map(x=>String.fromCodePoint(x.dataset.cp))"))>=set('aAäÄāĂ'); page.fill('#feFind','4E05'); assert page.locator('#feGrid .fe-cell').count()==1; page.fill('#feFind','')
    k=len(said); page.click('#feMark'); page.click('#feGrid .fe-cell[data-cp="19968"]'); page.locator('#feGrid .fe-group .chip').nth(3).click(); gone=page.evaluate('FE.marks.size'); page.click('#feMarkDel')
    assert len(said)==k and page.evaluate("!FE.set.has(0x4E00)&&FE.set.has(65)") and page.evaluate('FE.set.size')==n-gone,'Löschen beim Import ohne Rückfrage'
    page.fill('#feAdd','一'); page.click('#feAddBtn'); assert page.evaluate("FE.set.has(0x4E00)&&!FE.edit.has(0x4E00)"),'gelöschtes Zeichen aus der Datei zurückholen'
    page.click('#feCancel'); imp('riesig.bdf',save=False)
    page.fill('#feName','Alles'); page.click('#feSave'); done('Alles')
    big=page.evaluate('RBF.items.at(-1).id'); assert page.evaluate(f'RBF.data.get({big}).glyphs.size')==n+2 and page.evaluate(f'__S.fonts.get({big}).length')<40000
    # --- Abstände: feste Breite wie in der Datei, dann selbst festgelegt; ganze Schrift verschieben ---
    imp('fest.bdf',save=False); assert page.is_visible('#feSpaceHint') and page.evaluate("new Set(feCps().map(c=>feGet(c).adv)).size")==1
    page.click('[data-space=own]'); page.click('#feGapMore')
    q=page.evaluate("feCps().filter(c=>c<48||c>57).map(c=>{const g=feGet(c),a=feSpan(g);return a?[a[0],g.adv-1-a[1]]:null}).filter(Boolean)"); assert all(x==[0,2] for x in q),q[:5]
    assert page.evaluate("new Set([48,49,50,51,52,53,54,55,56,57].map(c=>feGet(c).adv)).size")==1,'Ziffern gleich breit'
    assert page.evaluate("feGet(32).adv+FE.space.gap===FE.space.word"),'Wortabstand'
    y0=page.evaluate("feBounds(feGet(65).one)"); page.click('#feLiftUp'); page.click('#feLiftUp'); y1=page.evaluate("feBounds(feGet(65).one)"); assert y1['t']==y0['t']-2 and page.inner_text('#feLift')=='+2'
    assert page.evaluate("feBounds(feGet(65).two).b")==6,'zweizeilige Fassung bleibt stehen'; page.click('#feLiftDown'); page.click('#feLiftDown')
    page.click('#feSave'); done('fest'); fe=page.evaluate('RBF.items.at(-1).id')
    # Abstände einer gespeicherten Schrift ändern: letzte Werte stehen da, „Unverändert“ ändert nichts
    page.evaluate(f'feEdit({fe})'); assert page.is_disabled('#feSave') and page.evaluate("!FE.space.own&&FE.space.gap===2"); page.click('#feMore summary'); assert page.inner_text('#feKeep')=='Unverändert'
    w=page.evaluate('feGet(65).adv'); page.click('[data-space=own]'); assert page.evaluate('feGet(65).adv')==w; page.click('#feGapLess'); assert page.evaluate('feGet(65).adv')==w-1; page.click('#feSave'); page.wait_for_function(f"document.getElementById('fontDlg').classList.contains('hidden')&&RBF.data.get({fe}).space.gap===1")
    ids['Alles']=big; ids['fest.bdf']=fe
    # --- Altes Dateiformat bleibt lesbar: dieselben Punkte wie im neuen ---
    old=page.evaluate("""id=>{const f=RBF.data.get(id),cps=[...f.glyphs.keys()].sort((a,b)=>a-b),n=cps.length,step=38+(f.two?16:0),out=new Uint8Array(64+n*(2+step)),dv=new DataView(out.buffer);
     out.set([82,66,70,49]);dv.setUint16(4,n,true);out[6]=f.two?1:0;out[7]=f.shift;out[8]=f.cap;out[9]=f.asc;out[10]=f.desc;out[12]=3;out.set([65,108,116],14);
     cps.forEach((cp,i)=>{const g=f.glyphs.get(cp),o=64+n*2+i*step;dv.setUint16(64+i*2,cp,true);out[o]=g.adv;dv.setInt8(o+1,g.x);for(let y=0;y<16;y++)dv.setUint16(o+6+y*2,g.one[y],true);if(f.two)for(let y=0;y<8;y++)dv.setUint16(o+38+y*2,g.two[y],true);});
     dv.setUint32(60,RbAnim.crc32(out.subarray(64))>>>0,true);__S.fonts.set(70,out);const a=rbfParse(out,70);return cps.every(c=>JSON.stringify({...a.glyphs.get(c),flags:0})===JSON.stringify({...f.glyphs.get(c),flags:0}));}""",mi); assert old,'RBF1 und RBF2 gleich'
    page.evaluate('rbFontsLoad()'); page.wait_for_function('RBF.data.has(70)')
    # --- Aufbau der Übersicht, Filter, lange Namen, breite Zeichen, Kurzwahl-Quellen ---
    for w in (320,375,390,1280):
        page.set_viewport_size({'width':w,'height':844}); imp('gross.bdf',save=False)
        assert page.evaluate("['feAdd','feInfo','feGrid'].map(i=>$(i).getBoundingClientRect().top).every((v,i,a)=>!i||a[i-1]<=v)"),'Hinzufügen und Anzahl vor dem Raster'
        page.evaluate("FE.edit.set(66,{adv:6,one:new Set(['0,-1','1,3']),two:new Set()});FE.cuts=null;fePaint()"); n=page.locator('.fe-cell.cut').count(); assert n>0 and page.inner_text('#feOnly')==f'Abgeschnittene ({n})'
        page.click('#feOnly'); assert page.locator('#feGrid .fe-cell').count()==n and page.inner_text('#feOnly')=='Alle anzeigen'; page.click('#feOnly')
        page.evaluate("FE.edit.set(87,{...feGet(87),adv:32});fePaint()"); page.click('.fe-cell[data-cp="87"]')
        for k in range(2):
            assert page.evaluate("(()=>{const b=document.querySelector('.fe-canvas'),s=getComputedStyle(b);return $('feCanvas').offsetWidth<=b.clientWidth-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight)+.5&&b.getBoundingClientRect().right<=innerWidth-13})()"),('Zeichenfeld zu breit',w)
            page.evaluate("FE.g.one.add('20,5');FE.win=null;feGlyphPaint()")
        assert page.evaluate("getComputedStyle($('feFootGlyph')).borderTopWidth")=='1px'
        page.click('#feDrop'); page.click('#feCancel')
        page.evaluate("RBF.items[0].name0=RBF.items[0].name;RBF.items[0].name='Ein ziemlich langer Schriftname 16 Pixel';rbFontListPaint()")
        assert page.evaluate("(()=>{const n=document.querySelector('#rbFontList strong');return n.scrollWidth<=n.clientWidth})()"),'langer Name bricht um'
        page.evaluate("RBF.items[0].name=RBF.items[0].name0;rbFontListPaint();v42OpenShortcut(1)"); page.wait_for_selector('#v42ShortcutDialog:not(.hidden)')
        q=page.evaluate("[...document.querySelectorAll('#v42Sources button')].map(b=>{const r=b.getBoundingClientRect();return [Math.round(r.top),Math.round(r.right),b.scrollWidth>b.clientWidth]})")
        rows=[sum(1 for x in q if x[0]==t) for t in sorted({x[0] for x in q})]; assert rows==([5] if w==1280 else [3,2]) and not any(x[2] for x in q),(w,q)
        z=page.evaluate("[...document.querySelectorAll('#v42Sources button')].map(b=>{const r=b.getBoundingClientRect();return [r.left,r.right,r.width]})")
        assert max(x[2] for x in z)-min(x[2] for x in z)<1,('alle Quellen gleich groß',w,z)
        if w<1280: assert abs((z[3][0]+z[4][1])-(z[0][0]+z[2][1]))<1 and abs((z[4][0]-z[3][1])-(z[1][0]-z[0][1]))<1,('zweite Reihe mittig, gleicher Abstand',w,z)
        page.evaluate("$('v42ShortcutDialog').classList.add('hidden')")
    page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate("$('v42SettingsBackup').textContent.includes('Alle Inhalte als JSON')&&$('v42SettingsBackup').contains($('v42BackupFooter'))"),'Backup-Knöpfe stehen im Abschnitt'
    # --- Zeichen bearbeiten: fehlendes Ä aus A, abgeschnittenes Ö zweizeilig ---
    page.evaluate(f'feEdit({mi})'); page.click('#feView [data-view=two]')
    cut=page.evaluate("[...document.querySelectorAll('.fe-cell.cut')].map(x=>String.fromCodePoint(x.dataset.cp)).join('')")
    page.click('#feCancel'); page.wait_for_function("document.getElementById('fontDlg').classList.contains('hidden')")
    imp('mittel.bdf',save=False); page.click('#feView [data-view=two]')
    cut=page.evaluate("[...document.querySelectorAll('.fe-cell.cut')].map(x=>String.fromCodePoint(x.dataset.cp)).join('')")
    assert set('ÄÖÜ')<=set(cut) and 'A' not in cut,cut
    page.click('.fe-cell[data-cp="196"]'); shot('3_zeichen')
    n0=page.evaluate('FE.g.two.size'); page.click('#feTools [data-fe-move="0,1"]'); assert page.evaluate('FE.undo.length')==1
    page.click('#feUndo'); assert page.evaluate('FE.g.two.size')==n0
    page.click('#feTools [data-fe-tool=eraser]')
    box=page.locator('#feCanvas').bounding_box(); cell=page.evaluate('FE.cell')
    for i in range(int(box['width']/cell)):
        for j in range(int(page.evaluate('-FE.b.y0'))):
            if page.evaluate('FE.b.y0')<0: page.mouse.click(box['x']+(i+.5)*cell,page.locator('#feCanvas').bounding_box()['y']+.5*cell)
    assert not page.evaluate('feCut(FE.g,"two")'),'nach dem Radieren passt es'
    one=page.evaluate('[...FE.g.one].sort().join()==[...FE.start.one].sort().join()'); assert one,'einzeilige Fassung bleibt unverändert'
    page.click('#feTake'); assert page.locator('.fe-cell.cut[data-cp="196"]').count()==0 and page.evaluate("FE.orig.has(196)&&!feSame(feOrig(196),feGet(196))")
    # Zeichen hinzufügen: ¥ neu zeichnen, vorhandenes aus der Datei
    page.fill('#feAdd','¥'); page.click('#feAddBtn'); assert page.evaluate('FE.cp')==0xA5
    page.click('#feTake'); assert page.evaluate("!FE.set.has(0xA5)"),'leer wird nicht übernommen'
    box=page.locator('#feCanvas').bounding_box(); cell=page.evaluate('FE.cell')
    x0=page.evaluate('FE.b.x0'); page.mouse.move(box['x']+(1.5-x0)*cell,box['y']+1.5*cell); page.mouse.down(); page.mouse.move(box['x']+(1.5-x0)*cell,box['y']+4.5*cell,steps=8); page.mouse.up()
    assert page.evaluate('FE.g.two.size')==4,page.evaluate('FE.g.two.size')
    page.click('#feTake'); assert page.evaluate("feGet(0xA5).one.size===4&&feGet(0xA5).two.size===4"),'andere Darstellung abgeleitet'
    # Vorlage aus derselben Schrift, Spiegeln, voriges und nächstes Zeichen
    page.fill('#feAdd','₤'); page.click('#feAddBtn'); page.fill('#feModel','C'); page.click('#feModelBtn'); assert page.evaluate("feSame(FE.g,feGet(67))&&FE.g!==feGet(67)"),'C als Vorlage'
    page.click('[data-fe-flip=x]'); assert page.evaluate("(()=>{const a=feBounds(FE.g.two),c=[...feGet(67).two].map(feXY);return c.every(([x,y])=>FE.g.two.has(feKey(a.l+a.r-x,y)))})()"),'gespiegelt'
    page.fill('#feModel','中'); page.click('#feModelBtn'); assert 'nicht in dieser Schrift' in page.inner_text('#status')
    page.click('#fePrev'); assert page.evaluate("FE.set.has(0x20A4)&&FE.cp<0x20A4"),'Blättern übernimmt die Änderung'; page.click('#feNext'); assert page.evaluate('FE.cp')==0x20A4; page.click('#feNext'); at=page.evaluate('FE.cp'); assert at>0x20A4
    page.click('#feDrop')
    # Entwurf übersteht ein Neuladen, auch das gerade offene Zeichen
    page.fill('#feName','Eigene Mischung'); page.click('.fe-cell[data-cp="90"]'); page.click('#feTools [data-fe-move="1,0"]'); page.evaluate("dispatchEvent(new Event('pagehide'));sessionStorage.setItem('x-fonts',JSON.stringify([__S.next,[...__S.fonts].map(([i,b])=>[i,[...b]])]))"); start(); page.wait_for_function('RBF.loaded'); page.evaluate("navigate('fonts')")
    assert 'Eigene Mischung' in page.inner_text('#rbDraftName'); page.click('#rbDraftOpen')
    assert page.evaluate("FE.mode==='import'&&FE.name==='Eigene Mischung'&&FE.set.has(0x20A4)&&FE.orig.has(196)&&FE.orig.has(90)"),'Entwurf vollständig'
    page.evaluate("window.__S.fail='Speicher voll'"); page.click('#feSave'); page.wait_for_function('!FE.saving')
    assert page.locator('#fontDlg:not(.hidden)').count()==1,'nach Fehler bleibt der Entwurf offen'
    page.click('#feSave'); page.wait_for_function("document.getElementById('fontDlg').classList.contains('hidden')"); page.wait_for_function("RBF.data.has(RBF.items.find(x=>x.name==='Eigene Mischung')?.id)")
    me=page.evaluate("RBF.items.find(x=>x.name==='Eigene Mischung').id")
    page.evaluate(f'feEdit({me})'); assert page.evaluate('feGet(0xA5).one.size')==4
    # Original auch nach dem Speichern; unveränderte Zeichen bieten nichts an
    page.click('.fe-cell[data-cp="90"]'); assert page.is_enabled('#feReset'); page.click('#feReset'); page.click('#feTake'); page.click('.fe-cell[data-cp="65"]'); assert page.is_disabled('#feReset'); page.click('#feDrop')
    page.click('#feSave'); done('Eigene Mischung'); assert page.evaluate(f"(()=>{{const f=RBF.data.get({me}),g=RBF.data.get({mi});return !f.origs.has(90)&&f.glyphs.get(90).one.join()===g.glyphs.get(90).one.join()&&f.glyphs.get(90).x===g.glyphs.get(90).x}})()"),'Original wiederhergestellt'
    page.evaluate(f'feEdit({me})')
    # BDF sichern und wieder einlesen: dieselben Zeichen
    with page.expect_download() as dl: page.click('#feExport')
    FILES['zurueck.bdf']=Path(dl.value.path()).read_text(encoding='utf8'); assert dl.value.suggested_filename=='Eigene Mischung.bdf'
    a=page.evaluate("feCps().concat(32).map(c=>[c,feGet(c).adv,[...feGet(c).one].filter(k=>feXY(k)[1]>=0&&feXY(k)[1]<16).sort().join(' ')])"); page.click('#feCancel'); imp('zurueck.bdf',save=False)
    assert page.evaluate("feCps().concat(32).map(c=>[c,feGet(c).adv,[...feGet(c).one].sort().join(' ')])")==a,'Export und Import ohne Verlust'; page.click('#feCancel')
    # --- Zusatzzeichen für eingebaute Schriften ---
    for i,key,ch in ((101,'normal','¥'),(102,'bold','ñ'),(103,'eng','¥')):
        page.evaluate(f'feExtra("{key}")'); n0=page.locator('.fe-cell.locked').count(); assert n0>60; page.click('.fe-cell.locked'); assert page.locator('#feGlyph.hidden').count()==1,'eingebaute Zeichen sind gesperrt'
        page.fill('#feAdd','A'); page.click('#feAddBtn'); assert page.evaluate('FE.set.size')==0,'vorhandene Zeichen bleiben gesperrt'
        page.fill('#feAdd',ch); page.click('#feAddBtn'); assert page.evaluate('FE.cp')==ord(ch)
        box=page.locator('#feCanvas').bounding_box(); cell=page.evaluate('FE.cell'); x0,ky=page.evaluate('[FE.b.x0,feTall()]'); assert ky==(2 if key=='eng' else 1)
        for x,y in ((0,1),(1,2),(4,0),(2,5)): page.mouse.click(box['x']+(x-x0+.5)*cell,box['y']+(y+.5)*cell*ky)
        if i==101: shot('4_zusatzzeichen')
        page.click('#feTake'); page.click('#feSave'); page.wait_for_function("document.getElementById('fontDlg').classList.contains('hidden')"); page.wait_for_function(f'RBF.data.has({i})')
    assert page.evaluate("!!originalFonts.normal[0xA5]&&!!originalFonts.bold[0xF1]&&!!font[0xA5]")
    page.evaluate("feExtra('mini')"); assert page.locator('.fe-cell[data-cp="97"]').count()==0 and page.locator('.fe-cell.own[data-cp="165"]').count()==1,'Mini zeigt Großbuchstaben und dieselben eigenen Zeichen'; page.click('#feCancel')
    # --- Dateien für den Firmware-Code ---
    for i,d in page.evaluate('[...__S.fonts].map(([i,b])=>[i,btoa(String.fromCharCode(...b))])'): (fonts/f'f{i}.rbf').write_bytes(base64.b64decode(d))
    assert page.evaluate(f"rbfShown('g',{100+kl})==='g'&&rbfShown('ß',{100+kl})==='ß'"),'zweizeilig bleiben Kleinbuchstaben klein'
    names={i:n for n,i in ids.items()}
    texts=[]
    texts+=[(20+big,'一丁 倀 Žluťoučký Ж 4E',''),(20+fe,'Klein GROSS ß 12:41 i','')]
    for i in [*ids.values(),me,70]:
        one,two=20+i,100+i; can=page.evaluate(f'RBF.items.find(x=>x.id==={i}).two')
        ex='Привет Мир ёЁ' if i==ky else 'Größe Ägypten yp'
        texts+=[(one,ex,''),(one,'Fehlt: \u4e2d ¥ “x” ‘y’ a–b',''),(one,'Ab❤️c 🌹d '+M(3)+'Rot'+M(0)+' '+chr(0x99)+'Fett'+chr(0x9c)+' Q',''),(one,'Ein langer Text, der weit über die Tafel hinausläuft und gestreamt wird, damit jedes Stück geprüft ist. '*3+ex,'')]
        if can: texts+=[(two,ex,'zweite Zeile ß'),(two,M(5)+'äöüß'+M(0)+'ÄÖÜ ¥',F(kl)+'QJ,; '+M(2)+'çñ')]
    texts+=[(3,'Mix '+F(kl)+'Klein '+F(gr)+'Groß'+chr(0x9c)+' ¥ ok',''),(4,'señor ¥ ñ',''),(0,'100¥ '+F(mi)+'yen',''),(2,'100¥ mini',''),(1,'5¥ '+F(kl)+'ab','¥¥'),(20+gr,'jÄf'+F(ky)+'Жук'+chr(0x9c)+'W','')]
    bad=0
    for l,a,t in texts:
        web=page.evaluate(JS_TEXT,[l,4,6,a,t]); fw=host('render',str(l),'4','6',hx(a),hx(t))
        if fw[1:]!=web['rows'] or int(fw[0][2:])!=max(64,web['w']):
            bad+=1; print('ABWEICHUNG',l,names.get((l-20) if l<100 else l-100),repr(a[:30]),fw[0],web['w'])
            for y in range(16): print(fw[1+y],web['rows'][y])
    np=0
    for i in [*ids.values(),me,70]:
        for al in (0,1,2):
            for l in ([20+i,100+i] if page.evaluate(f'RBF.items.find(x=>x.id==={i}).two') else [20+i]):
                a,t=('Жук','мир') if i==ky else ('Äy'+M(3)+'b','Üß')
                web=page.evaluate(JS_PAGE,[l,al,4,6,a,t]); fw=host('page',str(l),str(al),'4','6',hx(a),hx(t)); np+=1
                if fw[1:]!=web['rows'] or fw[0]!=f"W={web['w'][0]},{web['w'][1]}": bad+=1; print('SEITE',l,al,fw[0],web['w'])
    assert not bad,f'{bad} Abweichungen'
    # wenig Heap: Schriften werden verdrängt, das Bild bleibt gleich
    mix='a'+F(kl)+'b'+F(mi)+'c'+F(gr)+'d'+F(kl)+'e'
    assert host('render','3','4','6',hx(mix),'')==host('render','3','4','6',hx(mix),'',env={'RB_HEAP':'9000'})
    r=page.evaluate('async()=>{const n=RBF.items.length,b=await v42Backup(null),r=await rbFontRestore(b.fonts);return [r.added,r.reused-n,RBF.items.length-n,__S.fonts.get(70)[3]]}'); assert r==[0,0,0,49],f'gleiche Schriften nicht doppelt, auch nicht im alten Format: {r}'
    page.evaluate('__S.fonts.delete(70);rbFontsLoad()'); page.wait_for_function('!RBF.data.has(70)')
    # --- Text mit eigener Schrift: Editor hin und zurück, Bibliothek, Löschen ---
    page.evaluate("navigate('editor');setTab('scroll')")
    page.fill('#scrollText','Hallo Welt'); page.select_option('#scrollLayout',str(20+gr))
    page.click('#rbzOpen'); page.click('#rbzAll'); page.click('#rbzOwn'); page.click(f'#rbzOwnList [data-font="{20+kl}"]')
    assert page.evaluate("document.getElementById('rbzOwn').textContent").startswith('klein')
    page.click('#rbzOwn'); shot('5_gestalten'); page.click('#rbzOwn'); page.click('#rbzDone')
    enc=page.evaluate("rbEncode('a')"); assert enc==F(kl)+'Hallo Welt',repr(enc)
    dec=page.evaluate("([t,l])=>rbDecode(t,l)",[enc,20+gr]); assert dec['text']=='Hallo Welt' and set(dec['f'])=={20+kl}
    page.evaluate("api('/api/library/save',{...libraryReadEditor(),name:'Mit Schrift'}).then(()=>refreshLibrary())"); page.wait_for_function('libraryItems.length===1&&libraryItems[0].fonts.length===2')
    backup=page.evaluate('v42Backup(null)'); assert backup['schema']==4 and len(backup['fonts'])==len(ids)+1+3
    only=page.evaluate("v42Backup(null,{library:true})"); assert sorted(x['id'] for x in only['fonts'])==sorted([kl,gr]),'nur gebrauchte Schriften'
    # --- Einzelne Zeichen löschen: warnt, wo sie gebraucht werden ---
    page.evaluate("navigate('fonts')"); page.evaluate(f'feEdit({kl})'); page.click('#feMark'); assert page.is_disabled('#feSave')
    page.click('.fe-cell[data-cp="72"]'); page.click('.fe-cell[data-cp="90"]'); assert page.inner_text('#feInfo')=='2 markiert'; page.click('#feMarkDel'); page.wait_for_function('!FE.marks')
    assert 'Mit Schrift' in said[-1] and 'Kästchen' in said[-1] and page.evaluate('!FE.set.has(72)&&!FE.set.has(90)')
    page.click('#feCancel'); assert page.evaluate(f'RBF.data.get({kl}).glyphs.has(72)'),'ohne Speichern bleibt alles'
    page.evaluate(f'feEdit({kl})'); assert page.is_visible('#feDelete')
    page.evaluate(f"$('feDelete').click()"); page.wait_for_function(f"!RBF.items.some(x=>x.id==={kl})")
    assert 'Mit Schrift' in said[-1] and page.evaluate('rbItemGone(libraryItems[0])')
    page.evaluate("navigate('library');librarySelected=libraryItems[0].id;renderLibrary()")
    assert page.is_disabled('#libSend') and 'Schrift fehlt' in page.inner_text('#libList'); shot('6_defekt')
    # gelöschte Grundschrift: die Auswahl bleibt sichtbar als „Schrift fehlt“
    page.evaluate(f"rbSetLayout($('scrollLayout'),{20+kl})"); assert page.evaluate("$('scrollLayout').selectedOptions[0].textContent")=='Schrift fehlt'
    # --- Backup in einen leeren ESP32: neue Nummern, Texte umgesetzt ---
    page.evaluate("localStorage.clear()"); start(); page.evaluate("__S.next=40")
    f=tmp/'b.json'; f.write_text(json.dumps(backup)); page.set_input_files('#libImport',str(f)); page.wait_for_function('__S.lib.length===1&&RBF.data.size>=5&&!document.querySelector("label[for=libImport]").classList.contains("rb-working")',timeout=30000)
    rec=page.evaluate('__S.lib[0]'); by={x['name']:x['id'] for x in page.evaluate('RBF.items')}
    assert rec['layout']==20+by['gross'] and rec['text']==F(by['klein'])+'Hallo Welt',rec
    assert page.evaluate('RBF.data.has(101)&&RBF.data.has(103)')
    n=len(by); page.set_input_files('#libImport',str(f)); page.wait_for_timeout(1500); assert page.evaluate('RBF.items.length')==n and page.evaluate('__S.lib.length')==1,'zweiter Import erkennt alles wieder'
    # --- Ablehnungen ---
    for body,word in ((bdf('hoch',14,4,12,ASCII),'18 Pixel hoch'),('kein bdf','keine BDF')):
        page.set_input_files('#rbFontFile',{'name':'x.bdf','mimeType':'text/plain','buffer':body.encode()}); page.wait_for_function("w=>document.getElementById('status').textContent.includes(w)",arg=word); assert page.locator('#fontDlg:not(.hidden)').count()==0
    # Seite passt in die Breite (kein seitliches Scrollen)
    page.evaluate("navigate('fonts')"); imp('gross.bdf',save=False); assert page.evaluate("$('feBody').scrollWidth<=$('feBody').clientWidth"); page.click('#feCancel')
    # --- Hochformat-Hinweis: quer gehaltenes Handy ja, Frame-Editor, Hochformat mit Tastatur, Tablet und Laptop nein ---
    turn=lambda: page.evaluate("getComputedStyle($('rbTurn')).display")!='none'
    for (w,hh),want in (((844,390),True),((932,430),True),((667,375),True),((390,844),False),((390,330),False),((1180,820),False),((820,1180),False)):
        page.set_viewport_size({'width':w,'height':hh}); assert turn()==want,(w,hh)
    page.set_viewport_size({'width':844,'height':390}); page.evaluate("$('animDraw').classList.remove('hidden')"); assert not turn(); page.evaluate("$('animDraw').classList.add('hidden')"); assert turn()
    desk=b.new_context(viewport={'width':844,'height':390}).new_page(); desk.set_content(html); assert desk.evaluate("getComputedStyle(document.getElementById('rbTurn')).display")=='none','schmales Laptopfenster'
    assert not errs,errs
    b.close(); shutil.rmtree(tmp,ignore_errors=True)
print(f'PASS Schriften: {len(ids)-1} Dateien importiert, {len(texts)} Texte und {np} Seiten pixelgleich mit dem Firmware-Code, Editor, Zusatzzeichen, Löschen und Backup geprüft.')
