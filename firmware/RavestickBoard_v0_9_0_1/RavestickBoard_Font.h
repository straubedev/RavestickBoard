// RavestickBoard – eigene Schriften: Dateien im LittleFS, Nachschlagen und Lesen der Zeichen.
// Die Weboberfläche wandelt BDF-Schriften um; die Firmware kennt nur das fertige Format.
//
// Datei  /rb-font/f<ID>.rbf  =  Kopf (64 Byte, RbFontHeader)
//                             + count Zeichencodes (je 2 Byte, aufsteigend)
//                             + count Zeichensätze zu je 38 Byte, bei zweizeiligen Schriften 54 Byte:
//     Laufweite (1), Versatz x mit Vorzeichen (1), Merker (1), frei (3),
//     16 Rasterzeilen einzeilig (je 2 Byte, höchstes Bit = linke Spalte), 8 Rasterzeilen zweizeilig (je 2 Byte)
// Der Code 0xFFFF ist das Ersatzzeichen für alles, was die Schrift nicht enthält.
//
// Kennungen: 1 bis 79 sind importierte Schriften. Sie werden nicht sofort wieder vergeben, damit ein Text mit einer
// gelöschten Schrift nicht unbemerkt eine andere bekommt. 101 bis 103 sind selbst gezeichnete Zusatzzeichen für die
// eingebauten Schriften (Original Normal, Original Fett, 5x7 für Engschrift und Mini).
// Schriftdarstellung (layout): 20 + ID einzeilig, 100 + ID zweizeilig.
// Schriftmarke im Text: U+E400 + ID (3 Byte, einzeilig).
//
// Im RAM liegen je benutzter Schrift nur Codes und Laufweiten (3 Byte je Zeichen) und ein kleiner Zwischenspeicher
// der zuletzt gezeichneten Zeichen. Beides wird erst angelegt, wenn ein Text eine eigene Schrift benutzt.
#pragma once
#include <LittleFS.h>

static constexpr uint8_t RB_FONT_MAX = 10;
static constexpr uint16_t RB_FONT_GLYPHS = 257;      // 256 Zeichen und das Ersatzzeichen
static constexpr uint8_t RB_FONT_ID_MAX = 79;
static constexpr uint8_t RB_FONT_EXTRA_FIRST = 101, RB_FONT_EXTRA_LAST = 103;
static constexpr uint8_t RB_FONT_TABLE = RB_FONT_MAX + 3;
static constexpr uint8_t RB_LAYOUT_ONE = 20, RB_LAYOUT_TWO = 100;
static constexpr uint16_t RB_FONT_MARK = 0xE400;
static constexpr uint16_t RB_FONT_MISSING = 0xFFFF;
static constexpr uint8_t RB_FONT_MAX_ADVANCE = 32;
static constexpr uint8_t RB_FONT_GLYPH_HEAD = 6;
static constexpr uint8_t RB_FONT_CACHE = 20;
static constexpr uint32_t RB_FONT_HEAP_MIN = 24000;  // darunter wird vor dem Laden die am längsten unbenutzte Schrift freigegeben

struct RbFontHeader {
  char magic[4];        // "RBF1"
  uint16_t count;       // Zeichen einschließlich Ersatzzeichen
  uint8_t two;          // 1 = auch zweizeilig
  uint8_t shift;        // Abstand der zweiten Zeile zur ersten in Pixeln
  uint8_t cap;          // Höhe der Großbuchstaben
  uint8_t ascent, descent;
  uint8_t preset;       // Zeichenvorauswahl beim Import (nur für die Oberfläche)
  uint8_t nameLen;
  uint8_t reserved;
  char name[46];        // UTF-8, höchstens 40 Byte
  uint32_t crc;         // CRC-32 über alles hinter dem Kopf
};
static_assert(sizeof(RbFontHeader) == 64, "Schriftkopf muss 64 Byte haben");

struct RbFontInfo { uint8_t id, two, shift; uint16_t count; };
struct RbFontIndex { uint8_t id; uint16_t count; uint32_t used; uint8_t *mem; };
struct RbFontGlyph { uint8_t id, two; uint16_t cp; int8_t x; uint16_t rows[16]; };

static RbFontInfo rbFonts[RB_FONT_TABLE] = {};
static uint8_t rbFontCount = 0;
static RbFontIndex rbFontIdx[RB_FONT_TABLE] = {};
static uint32_t rbFontTick = 0;
static RbFontGlyph *rbFontCache = nullptr;
static uint8_t rbFontCacheNext = 0;

static inline bool rbFontIsOne(uint8_t layout) { return layout > RB_LAYOUT_ONE && layout <= RB_LAYOUT_ONE + RB_FONT_ID_MAX; }
static inline bool rbFontIsTwo(uint8_t layout) { return layout > RB_LAYOUT_TWO && layout <= RB_LAYOUT_TWO + RB_FONT_ID_MAX; }
static inline bool rbFontIsOwn(uint8_t layout) { return rbFontIsOne(layout) || rbFontIsTwo(layout); }
static inline uint8_t rbFontIdOf(uint8_t layout) { return rbFontIsTwo(layout) ? layout - RB_LAYOUT_TWO : rbFontIsOne(layout) ? layout - RB_LAYOUT_ONE : 0; }
static inline bool rbFontIsMark(uint32_t cp) { return cp > RB_FONT_MARK && cp <= uint32_t(RB_FONT_MARK) + RB_FONT_ID_MAX; }
// zwei Zeilen untereinander (Mini zweizeilig oder eigene Schrift zweizeilig)
static inline bool rbTwoLine(int layout) { return layout == 1 || (layout > 0 && layout < 256 && rbFontIsTwo((uint8_t)layout)); }

static String rbFontPath(uint8_t id) { return String("/rb-font/f") + String((int)id) + ".rbf"; }
static const RbFontInfo *rbFontInfo(uint8_t id) {
  for (uint8_t i = 0; i < rbFontCount; ++i) if (rbFonts[i].id == id) return &rbFonts[i];
  return nullptr;
}
// Form der Schriftdarstellung gültig (die Schrift selbst darf fehlen)
static inline bool rbLayoutForm(int layout) { return (layout >= 0 && layout <= 4) || (layout > 0 && layout < 256 && rbFontIsOwn((uint8_t)layout)); }
// Schriftdarstellung benutzbar: eingebaut oder vorhanden (zweizeilig nur, wenn die Schrift das kann)
static bool rbLayoutUsable(int layout) {
  if (layout >= 0 && layout <= 4) return true;
  if (!rbLayoutForm(layout)) return false;
  const RbFontInfo *f = rbFontInfo(rbFontIdOf((uint8_t)layout));
  return f && (!rbFontIsTwo((uint8_t)layout) || f->two);
}
// Oberkante der ersten und der zweiten Zeile
static uint8_t rbLineTop(uint8_t layout, bool second) {
  if (layout == 0) return 1;
  if (layout == 2) return 4;
  if (!second) return 0;
  if (rbFontIsTwo(layout)) { const RbFontInfo *f = rbFontInfo(rbFontIdOf(layout)); return f ? f->shift : 8; }
  return 8;
}

static void rbFontRelease() {
  for (RbFontIndex &x : rbFontIdx) { free(x.mem); x = RbFontIndex{0, 0, 0, nullptr}; }
  free(rbFontCache); rbFontCache = nullptr; rbFontCacheNext = 0;
}
static bool rbFontHeaderValid(const RbFontHeader &h, size_t fileSize) {
  if (memcmp(h.magic, "RBF1", 4) != 0 || h.count < 1 || h.count > RB_FONT_GLYPHS || h.two > 1 || h.shift > 8) return false;
  if (h.nameLen < 1 || h.nameLen > 40) return false;
  return fileSize == sizeof(h) + size_t(h.count) * (2 + RB_FONT_GLYPH_HEAD + 32 + (h.two ? 16 : 0));
}
static bool rbFontReadHeader(uint8_t id, RbFontHeader &h) {
  File f = LittleFS.open(rbFontPath(id), "r");
  if (!f) return false;
  const bool ok = f.read(reinterpret_cast<uint8_t *>(&h), sizeof(h)) == (int)sizeof(h) && rbFontHeaderValid(h, f.size());
  f.close();
  return ok;
}
// Vorhandene Schriften merken (beim Start und nach jeder Änderung)
static void rbFontScan() {
  rbFontRelease();
  rbFontCount = 0;
  for (uint8_t id = 1; id <= RB_FONT_EXTRA_LAST; ++id) {
    if (id > RB_FONT_ID_MAX && id < RB_FONT_EXTRA_FIRST) continue;
    if (!LittleFS.exists(rbFontPath(id))) continue;
    RbFontHeader h;
    if (rbFontCount < RB_FONT_TABLE && rbFontReadHeader(id, h)) rbFonts[rbFontCount++] = RbFontInfo{id, h.two, h.shift, h.count};
  }
}

static RbFontIndex *rbFontLoad(uint8_t id) {
  RbFontIndex *slot = nullptr;
  for (RbFontIndex &x : rbFontIdx) {
    if (x.mem && x.id == id) { x.used = ++rbFontTick; return &x; }
    if (!x.mem && !slot) slot = &x;
  }
  const RbFontInfo *info = rbFontInfo(id);
  if (!info || !slot) return nullptr;
  const size_t need = size_t(info->count) * 3;
  if (ESP.getFreeHeap() < RB_FONT_HEAP_MIN + need) {
    RbFontIndex *old = nullptr;
    for (RbFontIndex &x : rbFontIdx) if (x.mem && (!old || x.used < old->used)) old = &x;
    if (old) { free(old->mem); *old = RbFontIndex{0, 0, 0, nullptr}; }
  }
  uint8_t *mem = static_cast<uint8_t *>(malloc(need));
  if (!mem) return nullptr;
  File f = LittleFS.open(rbFontPath(id), "r");
  bool ok = f && f.seek(sizeof(RbFontHeader)) && f.read(mem, size_t(info->count) * 2) == int(info->count) * 2;
  // Laufweiten: erstes Byte jedes Zeichensatzes, blockweise gelesen
  const size_t step = RB_FONT_GLYPH_HEAD + 32 + (info->two ? 16 : 0);
  uint8_t buf[216];                                   // 4 Zeichensätze zu 54 Byte oder 5 zu 38
  const uint16_t batch = sizeof(buf) / step;
  for (uint16_t i = 0; ok && i < info->count; i += batch) {
    const uint16_t n = min<uint16_t>(batch, info->count - i);
    ok = f.read(buf, n * step) == int(n * step);
    for (uint16_t k = 0; ok && k < n; ++k) mem[info->count * 2 + i + k] = buf[k * step];
  }
  if (f) f.close();
  if (!ok) { free(mem); return nullptr; }
  *slot = RbFontIndex{id, info->count, ++rbFontTick, mem};
  return slot;
}
static int rbFontIndexOf(const RbFontIndex &x, uint32_t cp) {
  int lo = 0, hi = int(x.count) - 1;
  while (lo <= hi) {
    const int mid = (lo + hi) / 2;
    const uint16_t v = uint16_t(x.mem[mid * 2] | (x.mem[mid * 2 + 1] << 8));
    if (v == cp) return mid;
    if (v < cp) lo = mid + 1; else hi = mid - 1;
  }
  return -1;
}
static bool rbFontHas(uint8_t id, uint32_t cp) {
  if (cp >= RB_FONT_MISSING) return false;
  const RbFontIndex *x = rbFontLoad(id);
  return x && rbFontIndexOf(*x, cp) >= 0;
}
// Laufweite; fehlt das Zeichen, gilt das Ersatzzeichen. -1 = Schrift oder Zeichen nicht da.
static int rbFontAdvance(uint8_t id, uint32_t cp, bool fallback) {
  const RbFontIndex *x = rbFontLoad(id);
  if (!x) return -1;
  int i = cp < RB_FONT_MISSING ? rbFontIndexOf(*x, cp) : -1;
  if (i < 0 && fallback) i = rbFontIndexOf(*x, RB_FONT_MISSING);
  return i < 0 ? -1 : x->mem[size_t(x->count) * 2 + i];
}
// Rasterzeilen eines Zeichens. Liefert die Zahl der Zeilen (16 einzeilig, 8 zweizeilig) oder 0.
static uint8_t rbFontRows(uint8_t id, uint32_t cp, bool two, bool fallback, RbFontGlyph &out) {
  const RbFontIndex *x = rbFontLoad(id);
  if (!x) return 0;
  int i = cp < RB_FONT_MISSING ? rbFontIndexOf(*x, cp) : -1;
  if (i < 0) { if (!fallback) return 0; cp = RB_FONT_MISSING; i = rbFontIndexOf(*x, cp); }
  if (i < 0) return 0;
  const uint8_t lines = two ? 8 : 16;
  if (rbFontCache) for (uint8_t k = 0; k < RB_FONT_CACHE; ++k) {
    const RbFontGlyph &g = rbFontCache[k];
    if (g.id == id && g.cp == cp && g.two == (two ? 1 : 0)) { out = g; return lines; }
  }
  const RbFontInfo *info = rbFontInfo(id);
  const size_t step = RB_FONT_GLYPH_HEAD + 32 + (info->two ? 16 : 0);
  uint8_t raw[RB_FONT_GLYPH_HEAD + 48];
  File f = LittleFS.open(rbFontPath(id), "r");
  const bool ok = f && f.seek(sizeof(RbFontHeader) + size_t(x->count) * 2 + size_t(i) * step) && f.read(raw, step) == (int)step;
  if (f) f.close();
  if (!ok) return 0;
  out.id = id; out.cp = uint16_t(cp); out.two = two ? 1 : 0; out.x = (int8_t)raw[1];
  const uint8_t *r = raw + RB_FONT_GLYPH_HEAD + (two ? 32 : 0);
  for (uint8_t y = 0; y < 16; ++y) out.rows[y] = y < lines ? uint16_t(r[y * 2] | (r[y * 2 + 1] << 8)) : 0;
  if (!rbFontCache) rbFontCache = static_cast<RbFontGlyph *>(calloc(RB_FONT_CACHE, sizeof(RbFontGlyph)));
  if (rbFontCache) { rbFontCache[rbFontCacheNext] = out; rbFontCacheNext = (rbFontCacheNext + 1) % RB_FONT_CACHE; }
  return lines;
}

// Großbuchstabe für zweizeilige Schriften: Latein mit Erweiterung A und Kyrillisch
static uint32_t rbFontUpper(uint32_t cp) {
  if ((cp >= 'a' && cp <= 'z') || (cp >= 0xE0 && cp <= 0xFE && cp != 0xF7)) return cp - 32;
  if (cp == 0xDF) return 0x1E9E;
  if (cp == 0xFF) return 0x178;
  if (cp == 0x131) return 'I';
  if ((cp >= 0x100 && cp <= 0x137) || (cp >= 0x14A && cp <= 0x177) || (cp >= 0x490 && cp <= 0x491)) return cp & ~1UL;
  if ((cp >= 0x139 && cp <= 0x148) || (cp >= 0x179 && cp <= 0x17E)) return cp & 1 ? cp : cp - 1;
  if (cp >= 0x430 && cp <= 0x44F) return cp - 32;
  if (cp >= 0x450 && cp <= 0x45F) return cp - 80;
  return cp;
}
// Welches Zeichen eine eigene Schrift für cp zeigt; same = vereinheitlichtes Satzzeichen (Apostroph, Anführung, Strich)
static uint32_t rbFontShown(uint32_t cp, uint32_t same, uint8_t layout) {
  const uint8_t id = rbFontIdOf(layout);
  if (rbFontIsTwo(layout)) { const uint32_t up = rbFontUpper(cp); if (up != cp && (rbFontHas(id, up) || !rbFontHas(id, cp))) return up; }
  if (same != cp && !rbFontHas(id, cp)) return same;
  return cp;
}

// Welche eigenen Schriften ein Text braucht: Bit je Kennung (1 bis 79)
struct RbFontSet { uint32_t bits[3]; };
static void rbFontSetAdd(RbFontSet &s, uint8_t id) { if (id && id <= RB_FONT_ID_MAX) s.bits[id >> 5] |= 1UL << (id & 31); }
static void rbFontCollect(RbFontSet &s, const char *text, uint8_t layout) {
  rbFontSetAdd(s, rbFontIdOf(layout));
  if (rbTwoLine(layout)) return;                      // zweizeilig gelten keine Schriftmarken
  for (const uint8_t *p = reinterpret_cast<const uint8_t *>(text); *p; ++p)
    if (p[0] == 0xEE && (p[1] == 0x90 || p[1] == 0x91) && p[2] >= 0x80) {
      const uint32_t cp = 0xE000UL | (uint32_t(p[1] & 0x3F) << 6) | (p[2] & 0x3F);
      if (rbFontIsMark(cp)) rbFontSetAdd(s, uint8_t(cp - RB_FONT_MARK));
    }
}
static bool rbFontSetPresent(const RbFontSet &s) {
  for (uint8_t id = 1; id <= RB_FONT_ID_MAX; ++id) if ((s.bits[id >> 5] >> (id & 31) & 1) && !rbFontInfo(id)) return false;
  return true;
}
// Alles da, was der Text braucht? (eigene Schriften und die Schriftdarstellung selbst)
static bool rbFontTextReady(const char *text, uint8_t layout) {
  RbFontSet s = {};
  rbFontCollect(s, text, layout);
  return rbLayoutUsable(layout) && rbFontSetPresent(s);
}
static const char RB_FONT_GONE[] = "Eine benutzte Schrift fehlt. Bitte im Editor eine andere Schrift wählen.";
