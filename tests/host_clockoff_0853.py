"""v0.8.5.3: Tafel am Ende der Uhr ausschalten. Echter Sketch-Code (rbClk*-Funktionen und die Entscheidung aus loop()) am Rechner mit g++.
Prueft: Zeitpunkt, Abbruch durch neuen Inhalt, Vorrang wartender Auftraege, Wiederholung bei Fehlschlag, Grenzen der Laufzeit, millis()-Ueberlauf.
Nicht geprueft: Bluetooth und die echte Tafel. Aufruf: python tests/host_clockoff_0853.py"""
import subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
fw = next((ROOT / 'firmware').glob('RavestickBoard_v0_9_2_1'))
ino = (fw / 'RavestickBoard_v0_9_2_1.ino').read_text(encoding='utf8')
a = ino.index('static constexpr uint32_t RB_CLK_OFF_LEAD_MS'); b = ino.index('// ---- Ende Uhr-Ausschalten', a)
c = ino.index('  bool clkOffJob = false, clkNextJob = false;'); d = ino.index('  if (nextJob != NONE) {', c)
# Einbaustellen im Sketch: Abbruch beim ersten Datenpaket, Start nach dem letzten, Ruecksetzen je Auftrag, Tafelwechsel
i = ino.index('rbTxDataStarted = true;'); assert 'rbClkCancel();' in ino[i:i + 60]
assert ino.index('rbClkCancel();', i) < ino.index('sent = sendPacket(', i) < ino.index('rbClkArm(rb60AnimStartMs);', i)
r = ino.index('bool reserveJob()'); assert 'rbClkPendMs = 0;' in ino[r:r + 700]
assert 'rbClkCancel();                          // die Uhr lief auf der bisherigen Tafel' in ino
assert 'else rbClkRequest(web.arg("off").toInt(), web.arg("next").toInt(), web.arg("nextId").toInt());' in (fw / 'RavestickBoard_Anim.h').read_text(encoding='utf8')
assert ino.count('sendSimple(c, 0x09') == 1
assert 'if (clkNextJob && !ok) { rb42ProgramPlaying = false; rbClkFallback(millis()); }' in ino
assert 'if (!pendingPowerOn) rbClkNext.kind = 0;' in ino   # von Hand ausgeschaltet: der Inhalt danach entfaellt
cpp = r'''
#include <cstdint>
#include <cstdio>
#include <string>
enum Job{NONE,TEXT,POWER,ANIM}; static Job nextJob=NONE; static bool pendingPowerOn=true; static std::string currentState="ok"; static uint32_t T=0;
static uint32_t millis(){return T;} static void diagnosticEvent(const char*,const char*,bool=false){}
static uint8_t rbPendKind=0; static uint32_t rbPendId=0; static bool rb42ProgramPlaying=false; static bool have=true; static int started=0;
static bool v042StartContent(uint8_t k,uint32_t id,int &st){st=have?202:404; if(have){nextJob=TEXT;started=k*1000+(int)id;} return have;} static void rbFontIdle(uint32_t){}
''' + ino[a:b] + 'static bool nextOne=false; static bool step(){\n' + ino[c:d] + r'''  if (clkOffJob || clkNextJob) nextJob = NONE;
  nextOne = clkNextJob; return clkOffJob;
}
#define CHECK(x) do{if(!(x)){printf("FAIL %d: %s\n",__LINE__,#x);return 1;}}while(0)
int main(){
 for(uint32_t start:{1000u,0xFFFFF000u}){            // zweiter Durchlauf: millis() laeuft waehrend der Uhr ueber
  T=start; rbClkCancel(); CHECK(!step());
  rbClkRequest(300,0,0); CHECK(!step()); rbClkArm(T); pendingPowerOn=true;
  T=start+294999; CHECK(!step()); T=start+295000; CHECK(step()&&!pendingPowerOn);   // 5 s vor Ende von 5 Minuten
  CHECK(!step()); T+=10000; CHECK(step());             // Fehlschlag: naechster Versuch nach 10 s
  rbClkCancel(); T+=10000; CHECK(!step());             // Erfolg oder neuer Inhalt: nie wieder
  rbClkRequest(300,0,0); rbClkArm(T); rbClkCancel(); T+=400000; CHECK(!step());          // neuer Inhalt mitten in der Uhr
  rbClkRequest(120,0,0); rbClkArm(T); T+=115000; nextJob=TEXT; CHECK(!step());           // wartender Inhalt geht vor ...
  rbClkCancel(); nextJob=NONE; T+=60000; CHECK(!step());                             // ... und loescht die Vormerkung
  rbClkRequest(120,0,0); rbClkArm(T); T+=115000; currentState="sending"; CHECK(!step()); currentState="ok"; CHECK(step());
  int n=1; for(int i=0;i<50;i++){T+=10000; n+=step();} CHECK(n==12);                 // endlich viele Versuche
 }
 rbClkCancel(); for(long s:{0L,4L,4741L,-5L,99999999L}){rbClkRequest(s,0,0);rbClkArm(T);CHECK(!rbClkOffTries);}
 rbClkRequest(4740,0,0); rbClkArm(T); CHECK(rbClkOffTries==12); CHECK(rbClkOffAt==T+4735000u);
 rbClkCancel(); rbClkArm(T); CHECK(!rbClkOffTries);    // normale Animation ohne Laufzeit merkt nichts vor
 // Countdown: knapper Vorlauf; Inhalt danach statt Ausschalten
 T=5000; rbClkRequest(79,0,0); rbClkArm(T); CHECK(rbClkOffAt==T+79000u-2600u); rbClkRequest(80,0,0); rbClkArm(T); CHECK(rbClkOffAt==T+80000u-5000u); rbClkCancel();
 rbClkRequest(40,3,4); rbClkArm(T); T+=37399; CHECK(!step()&&!nextOne); T+=1; CHECK(!step()&&nextOne&&started==3004);
 rbClkFallback(T); CHECK(step()&&!nextOne); rbClkCancel();                          // kam nicht an: ausschalten
 have=false; rbClkRequest(40,4,9); rbClkArm(T); T+=37400; CHECK(step()&&!nextOne); have=true; rbClkCancel();   // Inhalt fehlt: ausschalten
 rbClkRequest(40,1,7); rbClkArm(T); rbClkCancel(); T+=60000; CHECK(!step()&&!nextOne);                       // vorher etwas anderes gesendet
 rbClkRequest(40,1,7); rbClkArm(T); rbClkRequest(60,4,9); T+=37400; CHECK(!step()&&nextOne&&started==1007); rbClkCancel();   // neuer Auftrag scheitert vor den ersten Daten: der laufende behaelt seinen Inhalt
 rbClkRequest(40,1,7); rbClkArm(T); rbClkRequest(0,0,0); T+=37400; CHECK(!step()&&nextOne&&started==1007); rbClkCancel();    // dasselbe mit einer Animation ohne Laufzeit
 rbClkRequest(40,1,7); rbClkArm(T); rbClkRequest(60,4,9); rbClkCancel(); T+=60000; CHECK(!step()&&!nextOne);                 // Daten des neuen haben begonnen und brachen ab: nichts mehr
 rbClkRequest(40,1,7); rbClkArm(T); rbClkRequest(60,4,9); rbClkCancel(); rbClkArm(T); T+=57400; CHECK(!step()&&nextOne&&started==4009); rbClkCancel();   // der neue kam an
 rbClkRequest(40,1,7); rbClkArm(T); rbClkNext.kind=0; T+=37400; CHECK(step()&&!nextOne); rbClkCancel();                      // von Hand ausgeschaltet: am Ende bleibt es beim Ausschalten
 for(long k:{0L,5L,-1L}){rbClkRequest(40,k,3);CHECK(!rbClkPendNext.kind);} rbClkRequest(40,2,0); CHECK(!rbClkPendNext.kind);
 puts("PASS"); return 0;}
'''
with tempfile.TemporaryDirectory() as t:
    p = Path(t) / 't.cpp'; p.write_text(cpp)
    subprocess.run(['g++', '-std=c++17', '-Wall', '-Wextra', '-Werror', '-o', str(Path(t) / 't'), str(p)], check=True)
    o = subprocess.run([str(Path(t) / 't')], capture_output=True, text=True)
assert o.returncode == 0, o.stdout
print('PASS Uhr-Ende (echter Sketch-Code): Zeitpunkt, Abbruch durch neuen Inhalt, Vorrang, Wiederholung, Grenzen, millis()-Überlauf, Inhalt danach und Rückfall auf Ausschalten')
