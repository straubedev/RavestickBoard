"""v0.9.1: Countdown der Testseite /test. Zeichnet mit dem echten Code aus RavestickBoard_Test.h (g++) alle Frames und prueft
Reihenfolge, Zeitangabe, Balkenbreite, Farbwechsel, das Ende und das Protokoll. Dazu Vertraege im Sketch: Paketwiederholung, Pause, Drehen.
Nicht geprueft: Bluetooth und die echte Tafel. Aufruf: python tests/host_countdown_0910.py"""
import subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
fw = ROOT / 'firmware/RavestickBoard_v0_9_1'
ino = (fw / 'RavestickBoard_v0_9_1.ino').read_text(encoding='utf8'); t = (fw / 'RavestickBoard_Test.h').read_text(encoding='utf8')
a = ino.index('struct Glyph'); a2 = ino.index('};', a) + 2
f = ino.index('static const Glyph FONT[] = {'); f2 = ino.index('};', f) + 2
body = t[t.index('static char rbTestLogText'):t.index('// POST /api/test/countdown')]
cpp = r'''
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <algorithm>
using std::min;
static constexpr int SIGN_WIDTH=64,SIGN_HEIGHT=16; static uint32_t T=0; static uint32_t millis(){return T;}
''' + ino[a:a2] + '\n' + ino[f:f2] + r'''
static const uint8_t *lookupGlyph(uint32_t cp){for(auto &g:FONT)if((uint32_t)g.code==cp)return g.rows;return nullptr;}
''' + body + r'''
#define CHECK(x) do{if(!(x)){printf("FAIL %d: %s (Stil %d, Frame %d)\n",__LINE__,#x,s,n);return 1;}}while(0)
static uint8_t px[64][64][16];
int main(){int s=0,n=0;
 for(int total:{60,300})for(s=0;s<3;s++){
  rbTestTotal=total;rbTestStep=total==60?1:5;rbTestStyle=s;rbTestFrame=-1;const int count=total/rbTestStep,frames=count+(total==60?10:2);
  CHECK(frames<=79);uint8_t prev[64][16];memset(prev,0,sizeof prev);
  for(n=0;n<frames;n++){uint8_t cur[64][16];int lit=0,bar=0,colors[8]={0};
   for(int x=0;x<64;x++)for(int y=0;y<16;y++){cur[x][y]=rbTestPaint(n,x,y);if(cur[x][y]){lit++;colors[cur[x][y]]++;}}
   CHECK(lit>20);
   if(n>count)CHECK(!memcmp(cur,prev,sizeof cur));else CHECK(memcmp(cur,prev,sizeof cur));   // jede Stufe anders, "LOS!" bleibt stehen
   if(n<count){const int left=total-n*rbTestStep,want=left*2>total?2:left*5>total?6:4;CHECK(colors[want]==lit);
    if(s){for(int x=0;x<64;x++)bar+=cur[x][12]!=0;CHECK(bar==(left*64+total-1)/total&&bar>=1);}}
   else CHECK(colors[7]==lit);
   for(int y=0;y<16;y++){CHECK(!cur[63][y]||s);}
   memcpy(prev,cur,sizeof cur);}
 }
 for(int i=0;i<400;i++){char z[60];snprintf(z,60,"Zeile %d",i);T=i*1000;rbTestLog(z);if(strlen(rbTestLogText)>=sizeof rbTestLogText){puts("FAIL Protokoll");return 1;}}
 if(!strstr(rbTestLogText,"Zeile 399\n")||strstr(rbTestLogText,"Zeile 1\n")){puts("FAIL Protokollende");return 1;}
 return 0;}
'''
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / 't.cpp'; p.write_text(cpp, encoding='utf8')
    subprocess.run(['g++', '-std=c++17', '-Wall', '-Wno-unused-variable', '-fsanitize=address,undefined', '-o', d + '/t', str(p)], check=True)
    r = subprocess.run([d + '/t'], capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr[:1500]
# Sendeweg: keine feste Pause nach einer Bestaetigung, bis zu drei Versuche je Paket nur bei gemeldetem Pruefsummenfehler
i = ino.index('bool runJob('); run = ino[i:ino.index('static void onHomePage()', i)]
assert 'rbTxDelay(0, "tx_after_ack");' in ino and 'if (rb60LastAck != 0x06) break;' in run
q = ino[ino.index('void queueRotate()'):]; q = q[:q.index('\n}\n')]
assert 'value != "0" && value != "1"' in q and 'nextJob = ROTATE;' in q and 'httpRoute("/api/rotate", HTTP_POST, queueRotate);' in ino
assert '#if RB_TEST_HANG' in ino and 'rbTestRoutes();' in ino
print('PASS Countdown der Testseite (alle Frames mit dem echten Code), Protokoll, Paketwiederholung, Drehen')
