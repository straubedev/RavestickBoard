// RavestickBoard – Testseite http://192.168.4.1/test, nur im Entwicklungsbuild (RB_TEST_HANG).
// Versuch: Countdown als Animation. Einmal laden, danach zählt die Tafel ohne Verbindung herunter. Geprüft werden
// Lesbarkeit, Genauigkeit und das Ende (die Tafel beginnt sonst wieder beim ersten Frame).
// Die Seite führt das Protokoll im Browser weiter; der ESP32 hält nur die Zeilen seit dem letzten Start.
#pragma once

static char rbTestLogText[1800] = "";
static uint16_t rbTestTotal = 0, rbTestStep = 1;   // Dauer und Schritt in Sekunden
static uint8_t rbTestStyle = 0;                    // 0 = nur Ziffern, 1 = Ziffern mit Balken, 2 = Text mit Balken
static bool rbTestRunning = false;                 // Countdown liegt auf der Tafel, der Aus-Befehl steht noch aus
static uint16_t rbTestPlanes[3][SIGN_WIDTH];       // zuletzt gezeichnetes Frame
static int16_t rbTestFrame = -1;

static void rbTestLog(const char *text) {
  char line[200];
  const int n = snprintf(line, sizeof(line), "%6lu s | %s\n", (unsigned long)(millis() / 1000UL), text);
  const size_t add = n < 0 ? 0 : min((size_t)n, sizeof(line) - 1);
  size_t used = strlen(rbTestLogText);
  while (used && used + add >= sizeof(rbTestLogText)) {
    const char *next = strchr(rbTestLogText, '\n');
    if (!next) { rbTestLogText[0] = 0; used = 0; break; }
    memmove(rbTestLogText, next + 1, strlen(next + 1) + 1);
    used = strlen(rbTestLogText);
  }
  memcpy(rbTestLogText + used, line, add);
  rbTestLogText[used + add] = 0;
}

static void rbTestDot(int col, int row, uint8_t color) {
  if (col < 0 || col >= SIGN_WIDTH || row < 0 || row >= SIGN_HEIGHT) return;
  for (uint8_t p = 0; p < 3; ++p) if (color & (4 >> p)) rbTestPlanes[p][col] |= 0x8000 >> row;
}
static void rbTestText(const char *text, int top, uint8_t tall, uint8_t color) {
  int x = (SIGN_WIDTH - int(strlen(text)) * 6 + 1) / 2;
  for (; *text; ++text, x += 6) {
    if (*text == ' ') continue;
    const uint8_t *rows = lookupGlyph((uint8_t)*text);
    for (uint8_t y = 0; y < 7; ++y) for (uint8_t c = 0; c < 5; ++c) if (rows[y] & (16 >> c))
      for (uint8_t k = 0; k < tall; ++k) rbTestDot(x + c, top + y * tall + k, color);
  }
}
// Farbe eines Pixels im Frame f; gezeichnet wird nur, wenn das Frame wechselt
static uint8_t rbTestPaint(uint8_t f, uint8_t col, uint8_t row) {
  if (rbTestFrame != f) {
    rbTestFrame = f;
    memset(rbTestPlanes, 0, sizeof(rbTestPlanes));
    const uint32_t gone = uint32_t(f) * rbTestStep;
    if (gone >= rbTestTotal) rbTestText("LOS!", 1, 2, 7);
    else {
      const uint16_t left = rbTestTotal - gone;
      const uint8_t color = left * 2 > rbTestTotal ? 2 : left * 5 > rbTestTotal ? 6 : 4;
      char text[16];
      snprintf(text, sizeof(text), "%s%u:%02u", rbTestStyle == 2 ? "NOCH " : "", (unsigned)(left / 60), (unsigned)(left % 60));
      rbTestText(text, rbTestStyle ? 0 : 1, rbTestStyle ? 1 : 2, color);
      if (rbTestStyle) {
        const uint8_t wide = (uint8_t)((uint32_t(left) * SIGN_WIDTH + rbTestTotal - 1) / rbTestTotal);
        for (uint8_t x = 0; x < wide; ++x) for (uint8_t y = 10; y < 15; ++y) rbTestDot(x, y, color);
      }
    }
  }
  uint8_t color = 0;
  for (uint8_t p = 0; p < 3; ++p) if (rbTestPlanes[p][col] & (0x8000 >> row)) color |= 4 >> p;
  return color;
}

// POST /api/test/countdown  total=60|300  style=0|1|2  end=off|loop
static void onTestCountdown() {
  const int total = web.arg("total").toInt(), style = web.arg("style").toInt();
  if ((total != 60 && total != 300) || style < 0 || style > 2) { respond(false, "Unbekannter Test.", 400); return; }
  if (!reserveJob()) return;
  autoProgram = false; rb42ProgramPlaying = false;
  rbTestTotal = (uint16_t)total; rbTestStep = total == 60 ? 1 : 5; rbTestStyle = (uint8_t)style; rbTestFrame = -1;
  rb61PendingAnimId = 0;
  rb60AnimPainter = rbTestPaint;
  rb60PendingAnimPattern = ANIM_PAINTER;
  rb60PendingAnimFrames = (uint8_t)(total / rbTestStep + (total == 60 ? 10 : 2));   // danach 10 Sekunden „LOS!“
  rb60PendingAnimMs = (uint16_t)(rbTestStep * 1000);
  pendingMode = 0x00;
  const bool off = web.arg("end") != "loop";
  if (off) rbClkPendMs = uint32_t(total) * 1000UL + 1000UL + RB_CLK_OFF_LEAD_MS;     // Aus-Auftrag 1 s nach dem Ende
  rbTestRunning = off;
  nextJob = ANIM; currentState = "queued"; currentMessage = "Countdown wird übertragen …";
  char msg[120];
  snprintf(msg, sizeof(msg), "Countdown %d s, Darstellung %d, %u Frames, am Ende %s", total, style + 1, (unsigned)rb60PendingAnimFrames, off ? "ausschalten" : "weiterlaufen");
  rbTestLog(msg);
  respond(true, currentMessage, 202);
}
// POST /api/test/mark   „LOS!“ ist zu sehen: Abweichung von der gerechneten Dauer
static void onTestMark() {
  if (!rbTestTotal || !rb60AnimStartMs) { respond(false, "Es läuft kein Countdown.", 409); return; }
  const long diff = (long)(millis() - rb60AnimStartMs) - long(rbTestTotal) * 1000L;
  char msg[110];
  snprintf(msg, sizeof(msg), "LOS! gesehen: %s%ld,%ld s gegenüber %u s", diff < 0 ? "-" : "+", labs(diff) / 1000, labs(diff) % 1000 / 100, (unsigned)rbTestTotal);
  rbTestLog(msg);
  respond(true, msg);
}
static void onTestLog() {
  web.sendHeader("Cache-Control", "no-store");
  web.send(200, "text/plain; charset=utf-8", String(rbBootId) + "\n" + rbTestLogText);
}
// aus loop(): Dauer der Übertragung und das Ausschalten festhalten
static void rbTestNote(Job job, bool ok, uint32_t ms, bool offJob) {
  char msg[120];
  if (offJob && rbTestRunning) {
    const long late = (long)(millis() - rb60AnimStartMs) - long(rbTestTotal) * 1000L;
    snprintf(msg, sizeof(msg), "Ausschalten %s, %ld,%ld s nach dem Ende", ok ? "OK" : "FEHLER", late / 1000, labs(late) % 1000 / 100);
    if (ok) rbTestRunning = false;
  } else if (job == ANIM && rb60PendingAnimPattern == ANIM_PAINTER && !rb61PendingAnimId)
    snprintf(msg, sizeof(msg), "Übertragung %s, %lu,%lu s", ok ? "OK" : "FEHLER", (unsigned long)(ms / 1000), (unsigned long)(ms % 1000 / 100));
  else return;
  rbTestLog(msg);
}

static const char RB_TEST_PAGE[] PROGMEM = R"HTML(<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RavestickBoard Testseite</title><style>
*{box-sizing:border-box}body{margin:0;font:16px/1.4 system-ui,sans-serif;background:#11141c;color:#ecf1fa}main{max-width:640px;margin:auto;padding:12px 12px 90px}
h1{font-size:21px;margin:6px 0}section{background:#1e222d;border:1px solid #343e50;border-radius:14px;padding:12px;margin:12px 0}h2{font-size:17px;margin:0 0 4px}p{margin:4px 0 10px;color:#b3bfd3;font-size:14px}
.r{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}button{flex:1 1 130px;font:600 15px system-ui,sans-serif;padding:11px 8px;border-radius:10px;border:0;background:#343e50;color:#ecf1fa}
.s{background:#3ddc97;color:#0b1f16}.y{background:#ffd45c;color:#1c1a10}.n button{background:none;border:1px solid #66748a;font-weight:500}.n button.on{background:#ffd45c;color:#1c1a10;border-color:#ffd45c}button:disabled{opacity:.4}
.q{font-weight:600;color:#ecf1fa;margin:12px 0 0}pre{white-space:pre-wrap;font-size:12px;color:#b3bfd3;margin:10px 0 0}textarea{width:100%;font:16px system-ui;background:#111822;color:#ecf1fa;border:1px solid #66748a;border-radius:8px;padding:8px}
#bar{position:fixed;left:0;right:0;bottom:0;background:#1e222d;border-top:1px solid #343e50;padding:12px}</style></head><body><main>
<h1>Testseite: Countdown</h1><p>Der Countdown wird einmal geladen und läuft dann in der Tafel. Antworten antippen, am Ende das Protokoll sichern. Es übersteht einen Neustart des ESP32.</p>
<section><h2>1. Darstellung</h2><p>Nacheinander senden und aus einigen Metern Abstand ansehen. Du musst nicht bis zum Ende warten.</p><div class="r"><button class="s" data-c="60,0,off">1: Nur Ziffern</button><button class="s" data-c="60,1,off">2: Ziffern, Balken</button><button class="s" data-c="60,2,off">3: Text, Balken</button></div><p class="q">Welche ist am besten lesbar?</p><div class="r n" data-n="1 Beste Darstellung"><button>1</button><button>2</button><button>3</button><button>Keine</button></div><p class="q">Hilft der Farbwechsel Grün, Gelb, Rot?</p><div class="r n" data-n="1 Farbwechsel"><button>Ja</button><button>Nein</button></div></section>
<section><h2>2. Genauigkeit, eine Minute</h2><p>Senden und bis zum Ende laufen lassen. Sobald „LOS!“ erscheint, sofort unten tippen. Danach schaltet sich die Tafel aus.</p><div class="r"><button class="s" data-c="60,1,off">1 Minute senden</button><button class="y" data-m="1">LOS! ist da</button></div><p class="q">Was passiert nach „LOS!“?</p><div class="r n" data-n="2 Nach LOS"><button>Tafel geht aus</button><button>Beginnt von vorn</button><button>Beides kurz</button></div></section>
<section><h2>3. Genauigkeit, fünf Minuten</h2><p>Schaltet in 5-Sekunden-Schritten. Wieder sofort tippen, wenn „LOS!“ erscheint.</p><div class="r"><button class="s" data-c="300,1,off">5 Minuten senden</button><button class="y" data-m="1">LOS! ist da</button></div><p class="q">Wie wirken die 5-Sekunden-Schritte?</p><div class="r n" data-n="3 Schritte"><button>Gut</button><button>Zu grob</button></div></section>
<section><h2>4. Ohne Ausschalten</h2><p>Hier greift der ESP32 absichtlich nicht ein.</p><div class="r"><button class="s" data-c="60,1,loop">1 Minute ohne Ende</button></div><p class="q">Wie lange steht „LOS!“, bevor es von vorn beginnt?</p><div class="r n" data-n="4 LOS steht"><button>Etwa 10 Sekunden</button><button>Kürzer</button><button>Länger</button></div></section>
<section><h2>5. Ohne ESP32</h2><p>1 Minute senden, nach der Übertragung den ESP32 vom Strom trennen und die Tafel beobachten.</p><p class="q">Zählt die Tafel weiter?</p><div class="r n" data-n="5 Ohne ESP32"><button>Ja</button><button>Nein</button></div></section>
<section><h2>Notiz und Protokoll</h2><textarea id="t" rows="3" placeholder="Was dir sonst auffällt"></textarea><div class="r"><button id="note">Notiz eintragen</button><button id="save" class="y">Protokoll sichern</button><button id="clear">Protokoll leeren</button></div><pre id="log"></pre></section>
</main><div id="bar" role="status">Bereit.</div><script>
const $=i=>document.getElementById(i),q=s=>[...document.querySelectorAll(s)],K='rb-test-091';let D={n:[],b:{}};try{D=JSON.parse(localStorage.getItem(K))||D;}catch(e){}
const say=t=>{$('bar').textContent=t;},hm=()=>new Date().toLocaleTimeString('de-DE');
const text=()=>'RavestickBoard Testseite 0.9.1\n\nANTWORTEN\n'+D.n.join('\n')+Object.entries(D.b).map(([b,t])=>'\n\nMESSUNG, Start '+b+'\n'+t).join('');
function keep(){try{localStorage.setItem(K,JSON.stringify(D));}catch(e){}$('log').textContent=text();}
async function pull(){try{const r=await fetch('/api/test/log');if(!r.ok)return;const t=await r.text(),i=t.indexOf('\n');if(t.length>i+1)D.b[t.slice(0,i)]=t.slice(i+1);keep();}catch(e){}}
const post=async(p,d)=>{const r=await fetch(p,{method:'POST',body:new URLSearchParams(d||{})});const j=await r.json().catch(()=>({}));if(!r.ok)throw Error(j.message||'Fehler '+r.status);return j;};
const lock=b=>q('[data-c]').forEach(x=>x.disabled=b);
async function wait(){try{const j=await(await fetch('/api/status')).json();if(j.state==='sending'||j.state==='queued'){say('Übertragung läuft …');return setTimeout(wait,700);}say(j.state==='error'?j.message:'Countdown läuft.');lock(false);pull();}catch(e){say('Keine Verbindung, neuer Versuch …');setTimeout(wait,1500);}}
q('[data-c]').forEach(b=>b.onclick=async()=>{const [total,style,end]=b.dataset.c.split(',');lock(true);say('Startet …');try{await post('/api/test/countdown',{total,style,end});wait();}catch(e){say(e.message);lock(false);}});
q('[data-m]').forEach(b=>b.onclick=async()=>{try{say((await post('/api/test/mark')).message);pull();}catch(e){say(e.message);}});
q('.n').forEach(g=>g.querySelectorAll('button').forEach(b=>b.onclick=()=>{D.n.push(hm()+' | '+g.dataset.n+': '+b.textContent);g.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));keep();say('Notiert.');pull();}));
$('note').onclick=()=>{const t=$('t').value.trim();if(!t)return;D.n.push(hm()+' | Notiz: '+t);$('t').value='';keep();say('Notiert.');};
$('save').onclick=async()=>{await pull();const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text()],{type:'text/plain'}));a.download='RavestickBoard_Testseite_0.9.1.txt';document.body.append(a);a.click();a.remove();};
$('clear').onclick=()=>{if(confirm('Alle Antworten und Messwerte löschen?')){D={n:[],b:{}};keep();}};
keep();pull();setInterval(()=>{if(!document.hidden)pull();},15000);</script></body></html>)HTML";
static void onTestPage() {
  web.sendHeader("Cache-Control", "no-store");
  web.send_P(200, "text/html; charset=utf-8", RB_TEST_PAGE);
}
static void rbTestRoutes() {
  httpRoute("/test", HTTP_GET, onTestPage);
  httpRoute("/api/test/countdown", HTTP_POST, onTestCountdown);
  httpRoute("/api/test/mark", HTTP_POST, onTestMark);
  httpRoute("/api/test/log", HTTP_GET, onTestLog);
}
