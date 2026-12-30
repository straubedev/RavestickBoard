// RavestickBoard – eigene Schriften: Dateien im LittleFS, Nachschlagen und Lesen der Zeichen.
// Die Weboberfläche wandelt Schriftdateien um; die Firmware kennt nur das fertige Format.
//
// Datei  /rb-font/f<ID>.rbf  (Format RBF2)  =  Kopf (64 Byte, RbFontHeader)
//     + count Einträge zu 5 Byte: Zeichencode (2, aufsteigend), Stelle im Datenteil (3)
//     + Datenteil (dataSize Byte): je Zeichen Laufweite (1), Versatz x mit Vorzeichen (1), Merker (1), Ausschnitt (2), Punkte.
//       Der Ausschnitt nennt oberste Zeile (4 Bit), Höhe (5 Bit) und Breite (5 Bit); die Punkte folgen zeilenweise dicht gepackt.
//       Gleiche Zeichen teilen sich eine Stelle.
//     + Zusatzangaben für die Oberfläche (Kennbuchstabe 1, Länge 2, Inhalt), die Firmware übergeht sie:
//       C Herkunft, O Originale bearbeiteter Zeichen, S zuletzt eingestellte Abstände
// Zweizeilig gilt derselbe Ausschnitt, um base2 Zeilen nach oben versetzt. Weicht ein Zeichen davon ab, steht hinter seinen
// Punkten eine eigene Fassung: Versatz x (1), Ausschnitt (2), Punkte (Merker RB_GLYPH_OWN_TWO).
// Dateien im Format RBF1 (feste Zeichensätze, siehe rbFontRows) bleiben lesbar.
// Der Code 0xFFFF ist das Ersatzzeichen für alles, was die Schrift nicht enthält. Mehrbyte-Zahlen: niedriges Byte zuerst.
//
// Kennungen: 1 bis 79 sind importierte Schriften. Sie werden nicht sofort wieder vergeben, damit ein Text mit einer
// gelöschten Schrift nicht unbemerkt eine andere bekommt. 101 bis 103 sind selbst gezeichnete Zusatzzeichen für die
// eingebauten Schriften (Original Normal, Original Fett, 5x7 für Engschrift und Mini).
// Schriftdarstellung (layout): 20 + ID einzeilig, 100 + ID zweizeilig.
// Schriftmarke im Text: U+E400 + ID (3 Byte, einzeilig).
//
// Im RAM liegen je benutzter Schrift nur jeder 32. Code (Sprungliste), dazu gemeinsam die zuletzt gebrauchten Laufweiten und
// Punktbilder. Alles entsteht erst bei Bedarf und wird im Leerlauf wieder freigegeben (rbFontIdle).
#pragma once
#include <LittleFS.h>

static constexpr uint8_t RB_FONT_MAX = 10;
static constexpr uint8_t RB_FONT_ID_MAX = 79;
static constexpr uint8_t RB_FONT_EXTRA_FIRST = 101, RB_FONT_EXTRA_LAST = 103;
static constexpr uint8_t RB_FONT_TABLE = RB_FONT_MAX + 3;
static constexpr uint8_t RB_LAYOUT_ONE = 20, RB_LAYOUT_TWO = 100;
static constexpr uint16_t RB_FONT_MARK = 0xE400;
static constexpr uint16_t RB_FONT_MISSING = 0xFFFF;
static constexpr uint8_t RB_FONT_MAX_ADVANCE = 32;
static constexpr uint8_t RB_FONT_TWO = 1, RB_FONT_CAPS = 2;       // Merker im Kopf: auch zweizeilig; 2 steht in älteren Dateien und hat keine Wirkung
static constexpr uint8_t RB_GLYPH_OWN_TWO = 4;                    // Merker am Zeichen: eigene zweizeilige Fassung
static constexpr uint8_t RB_FONT_JUMP = 32;                       // Codes je Eintrag der Sprungliste
static constexpr uint8_t RB_FONT_SETS = 32, RB_FONT_WAYS = 4;     // Zwischenspeicher der Laufweiten
static constexpr uint8_t RB_FONT_CACHE = 20;                      // Zwischenspeicher der Punktbilder
static constexpr uint32_t RB_FONT_IDLE_MS = 3000;

struct RbFontHeader {
  char magic[4];        // "RBF2" (alt: "RBF1")
  uint16_t count;       // Zeichen einschließlich Ersatzzeichen
  uint8_t flags;        // RB_FONT_TWO, RB_FONT_CAPS
  uint8_t shift;        // Abstand der zweiten Zeile zur ersten in Pixeln
  uint8_t cap;          // Höhe der Großbuchstaben
  uint8_t ascent, descent;
  uint8_t preset;       // Zeichenvorauswahl beim Import (nur für die Oberfläche)
  uint8_t nameLen;
  uint8_t base2;        // so viele Zeilen liegt die zweizeilige Fassung höher als die einzeilige
  char name[40];        // UTF-8, ohne Abschluss
  uint16_t reserved;
  uint32_t dataSize;    // Größe des Datenteils
  uint32_t crc;         // CRC-32 über alles hinter dem Kopf
};
static_assert(sizeof(RbFontHeader) == 64, "Schriftkopf muss 64 Byte haben");

struct RbFontInfo { uint8_t id, version, flags, shift, base2; uint16_t count; };
struct RbFontJump { uint8_t id; uint16_t *codes; };
struct RbFontSpot { uint8_t id, advance; uint16_t cp; uint32_t at; };                 // advance 0xFF = Zeichen fehlt
struct RbFontGlyph { uint8_t id, two; uint16_t cp; int8_t x; uint16_t rows[16]; };

static RbFontInfo rbFonts[RB_FONT_TABLE] = {};
static uint8_t rbFontCount = 0;
static RbFontJump rbFontJumps[RB_FONT_TABLE] = {};
static RbFontSpot *rbFontSpots = nullptr;
static uint8_t rbFontSpotNext = 0;
static RbFontGlyph *rbFontCache = nullptr;
static uint8_t rbFontCacheNext = 0;
static File rbFontFile;            // zuletzt benutzte Schrift bleibt offen, solange gezeichnet wird
static uint8_t rbFontFileId = 0;
static uint32_t rbFontUsedMs = 0;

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
  return f && (!rbFontIsTwo((uint8_t)layout) || (f->flags & RB_FONT_TWO));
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
  for (RbFontJump &j : rbFontJumps) { free(j.codes); j = RbFontJump{0, nullptr}; }
  free(rbFontSpots); rbFontSpots = nullptr; rbFontSpotNext = 0;
  free(rbFontCache); rbFontCache = nullptr; rbFontCacheNext = 0;
  if (rbFontFile) rbFontFile.close();
  rbFontFileId = 0;
}
// Aus loop() im Leerlauf: Zwischenspeicher und offene Datei nach kurzer Zeit freigeben
static void rbFontIdle(uint32_t now) {
  if (rbFontFileId && now - rbFontUsedMs > RB_FONT_IDLE_MS) rbFontRelease();
}

static inline uint8_t rbFontVersion(const RbFontHeader &h) {
  return memcmp(h.magic, "RBF2", 4) == 0 ? 2 : memcmp(h.magic, "RBF1", 4) == 0 ? 1 : 0;
}
static inline size_t rbFontOldStep(uint8_t flags) { return 38 + ((flags & RB_FONT_TWO) ? 16 : 0); }   // Zeichensatz im Format RBF1
static bool rbFontHeaderValid(const RbFontHeader &h, size_t fileSize) {
  const uint8_t version = rbFontVersion(h);
  if (!version || h.count < 1 || h.shift > 8 || h.nameLen < 1 || h.nameLen > sizeof(h.name)) return false;
  if (version == 1) return h.count <= 257 && h.flags <= 1 && fileSize == sizeof(h) + size_t(h.count) * (2 + rbFontOldStep(h.flags));
  return h.flags <= 3 && h.base2 <= 15 && h.dataSize >= 5 && h.dataSize < 0x1000000UL && fileSize >= sizeof(h) + size_t(h.count) * 5 + h.dataSize;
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
    if (rbFontCount < RB_FONT_TABLE && rbFontReadHeader(id, h)) rbFonts[rbFontCount++] = RbFontInfo{id, rbFontVersion(h), h.flags, h.shift, h.base2, h.count};
  }
}

static bool rbFontOpen(uint8_t id) {
  rbFontUsedMs = millis();
  if (rbFontFileId == id) return true;
  if (rbFontFile) rbFontFile.close();
  rbFontFile = LittleFS.open(rbFontPath(id), "r");
  rbFontFileId = rbFontFile ? id : 0;
  return rbFontFileId != 0;
}
static inline uint16_t rbFontWord(const uint8_t *p) { return uint16_t(p[0] | (p[1] << 8)); }
// Sprungliste einer Schrift: der erste Code jedes Blocks von RB_FONT_JUMP Einträgen
static const uint16_t *rbFontJumpList(const RbFontInfo &info) {
  RbFontJump *slot = nullptr;
  for (RbFontJump &j : rbFontJumps) {
    if (j.codes && j.id == info.id) return j.codes;
    if (!j.codes && !slot) slot = &j;
  }
  if (!slot || !rbFontOpen(info.id)) return nullptr;
  const uint16_t blocks = (info.count + RB_FONT_JUMP - 1) / RB_FONT_JUMP;
  uint16_t *codes = static_cast<uint16_t *>(malloc(size_t(blocks) * 2));
  if (!codes) return nullptr;
  const uint8_t entry = info.version == 2 ? 5 : 2;
  bool ok = true;
  for (uint16_t b = 0; ok && b < blocks; ++b) {
    uint8_t raw[2];
    ok = rbFontFile.seek(sizeof(RbFontHeader) + size_t(b) * RB_FONT_JUMP * entry) && rbFontFile.read(raw, 2) == 2;
    codes[b] = rbFontWord(raw);
  }
  if (!ok) { free(codes); return nullptr; }
  *slot = RbFontJump{info.id, codes};
  return codes;
}
// Stelle und Laufweite eines Zeichens; false = Schrift nicht lesbar. Fehlt das Zeichen, ist out.advance 0xFF.
static bool rbFontFind(uint8_t id, uint32_t code, RbFontSpot &out) {
  out = RbFontSpot{id, 0xFF, uint16_t(code), 0};
  if (code > RB_FONT_MISSING) return true;
  const uint16_t cp = uint16_t(code);
  const uint8_t set = uint8_t((cp ^ (cp >> 5) ^ (id * 7)) % RB_FONT_SETS);
  if (rbFontSpots) for (uint8_t w = 0; w < RB_FONT_WAYS; ++w) {
    const RbFontSpot &s = rbFontSpots[set * RB_FONT_WAYS + w];
    if (s.id == id && s.cp == cp) { rbFontUsedMs = millis(); out = s; return true; }
  }
  const RbFontInfo *info = rbFontInfo(id);
  const uint16_t *codes = info ? rbFontJumpList(*info) : nullptr;
  if (!codes) return false;
  if (cp >= codes[0]) {
    int lo = 0, hi = (info->count + RB_FONT_JUMP - 1) / RB_FONT_JUMP - 1;      // letzter Block, dessen erster Code <= cp ist
    while (lo < hi) { const int mid = (lo + hi + 1) / 2; if (codes[mid] <= cp) lo = mid; else hi = mid - 1; }
    const uint8_t entry = info->version == 2 ? 5 : 2;
    const uint32_t first = uint32_t(lo) * RB_FONT_JUMP;
    const uint8_t n = (uint8_t)min<uint32_t>(RB_FONT_JUMP, info->count - first);
    uint8_t raw[RB_FONT_JUMP * 5];
    if (!rbFontOpen(id) || !rbFontFile.seek(sizeof(RbFontHeader) + first * entry) || rbFontFile.read(raw, n * entry) != n * entry) return false;
    for (uint8_t i = 0; i < n; ++i) {
      const uint8_t *e = raw + i * entry;
      if (rbFontWord(e) != cp) continue;
      out.at = sizeof(RbFontHeader) + uint32_t(info->count) * entry
             + (info->version == 2 ? uint32_t(e[2]) | (uint32_t(e[3]) << 8) | (uint32_t(e[4]) << 16) : (first + i) * rbFontOldStep(info->flags));
      uint8_t advance;
      if (!rbFontFile.seek(out.at) || rbFontFile.read(&advance, 1) != 1) return false;
      out.advance = min<uint8_t>(advance, RB_FONT_MAX_ADVANCE);
      break;
    }
  }
  if (!rbFontSpots) rbFontSpots = static_cast<RbFontSpot *>(calloc(size_t(RB_FONT_SETS) * RB_FONT_WAYS, sizeof(RbFontSpot)));
  if (rbFontSpots) rbFontSpots[set * RB_FONT_WAYS + (rbFontSpotNext++ % RB_FONT_WAYS)] = out;
  return true;
}
static bool rbFontHas(uint8_t id, uint32_t cp) {
  RbFontSpot s;
  return cp < RB_FONT_MISSING && rbFontFind(id, cp, s) && s.advance != 0xFF;
}
// Laufweite; fehlt das Zeichen, gilt das Ersatzzeichen. -1 = Schrift oder Zeichen nicht da.
static int rbFontAdvance(uint8_t id, uint32_t cp, bool fallback) {
  if (!rbFontInfo(id)) return -1;
  RbFontSpot s;
  if (cp < RB_FONT_MISSING && rbFontFind(id, cp, s) && s.advance != 0xFF) return s.advance;
  return fallback && rbFontFind(id, RB_FONT_MISSING, s) && s.advance != 0xFF ? s.advance : -1;
}
// Gepackten Ausschnitt in Rasterzeilen legen, um up Zeilen nach oben versetzt; was nicht passt, entfällt
static void rbFontUnpack(uint16_t box, const uint8_t *bits, uint8_t up, uint8_t lines, uint16_t *rows) {
  const uint8_t top = box & 15, h = (box >> 4) & 31, w = (box >> 9) & 31;
  uint16_t at = 0;
  for (uint8_t y = 0; y < h; ++y) {
    uint16_t v = 0;
    for (uint8_t x = 0; x < w; ++x, ++at) if (bits[at >> 3] & (0x80 >> (at & 7))) v |= 0x8000 >> x;
    const int line = int(top) + y - up;
    if (line >= 0 && line < lines) rows[line] = v;
  }
}
static inline bool rbFontBoxValid(uint16_t box) { return ((box >> 4) & 31) <= 16 && ((box >> 9) & 31) <= 16; }
static inline uint8_t rbFontBoxBytes(uint16_t box) { return uint8_t((((box >> 4) & 31) * ((box >> 9) & 31) + 7) / 8); }
// Rasterzeilen eines Zeichens. Liefert die Zahl der Zeilen (16 einzeilig, 8 zweizeilig) oder 0.
static uint8_t rbFontRows(uint8_t id, uint32_t cp, bool two, bool fallback, RbFontGlyph &out) {
  const RbFontInfo *info = rbFontInfo(id);
  RbFontSpot s;
  if (!info) return 0;
  if (cp >= RB_FONT_MISSING || !rbFontFind(id, cp, s) || s.advance == 0xFF) {
    if (!fallback || !rbFontFind(id, RB_FONT_MISSING, s) || s.advance == 0xFF) return 0;
  }
  const uint8_t lines = two ? 8 : 16;
  if (rbFontCache) for (uint8_t k = 0; k < RB_FONT_CACHE; ++k) {
    const RbFontGlyph &g = rbFontCache[k];
    if (g.id == id && g.cp == s.cp && g.two == (two ? 1 : 0)) { rbFontUsedMs = millis(); out = g; return lines; }
  }
  uint8_t raw[56];                                    // größtes Zeichen: 5 + 32 und eigene zweizeilige Fassung 3 + 16
  if (!rbFontOpen(id) || !rbFontFile.seek(s.at)) return 0;
  const int got = rbFontFile.read(raw, sizeof(raw));
  if (got < 5) return 0;
  memset(raw + got, 0, sizeof(raw) - got);
  out = RbFontGlyph{};
  out.id = id; out.cp = s.cp; out.two = two ? 1 : 0; out.x = (int8_t)raw[1];
  if (info->version == 1) {
    const uint8_t *r = raw + 6 + (two ? 32 : 0);
    for (uint8_t y = 0; y < lines; ++y) out.rows[y] = rbFontWord(r + y * 2);
  } else {
    const uint16_t box = rbFontWord(raw + 3);
    if (!rbFontBoxValid(box)) return 0;
    if (two && (raw[2] & RB_GLYPH_OWN_TWO)) {
      const uint8_t *own = raw + 5 + rbFontBoxBytes(box);
      const uint16_t box2 = rbFontWord(own + 1);
      if (!rbFontBoxValid(box2) || rbFontBoxBytes(box2) > 16) return 0;
      out.x = (int8_t)own[0];
      rbFontUnpack(box2, own + 3, 0, lines, out.rows);
    } else rbFontUnpack(box, raw + 5, two ? info->base2 : 0, lines, out.rows);
  }
  if (!rbFontCache) rbFontCache = static_cast<RbFontGlyph *>(calloc(RB_FONT_CACHE, sizeof(RbFontGlyph)));
  if (rbFontCache) { rbFontCache[rbFontCacheNext] = out; rbFontCacheNext = (rbFontCacheNext + 1) % RB_FONT_CACHE; }
  return lines;
}

// Großbuchstabe als Ersatz, wenn einer Schrift der Kleinbuchstabe fehlt: Latein mit Erweiterung A und Kyrillisch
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
// Welches Zeichen eine eigene Schrift für cp zeigt: es selbst, sonst den Großbuchstaben, wenn nur der da ist; same = vereinheitlichtes Satzzeichen (Apostroph, Anführung, Strich)
static uint32_t rbFontShown(uint32_t cp, uint32_t same, uint8_t layout) {
  const uint8_t id = rbFontIdOf(layout);
  if (rbFontHas(id, cp)) return cp;
  if (same != cp) return same;
  const uint32_t up = rbFontUpper(cp);
  return up != cp && rbFontHas(id, up) ? up : cp;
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
