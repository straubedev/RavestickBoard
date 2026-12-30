// RavestickBoard – Routen für eigene Schriften (Liste, Abruf, Hochladen, Löschen).
// Wird hinter RavestickBoard_Anim.h eingebunden: Base64, Prüfsumme und Upload-Kennung kommen von dort.
#pragma once

static constexpr const char *RB_FONT_DIR = "/rb-font";
static constexpr const char *RB_FONT_TMP = "/rb-font/up.tmp";
static constexpr const char *RB_FONT_NEXT = "/rb-font/next.bin";   // zuletzt vergebene Kennung (1 Byte)
static constexpr uint32_t RB_FONT_FILE_MAX = 400000UL;     // darüber lehnt schon der Upload ab; meist begrenzt der freie Speicher
static constexpr uint32_t RB_FONT_GET_MIN_HEAP = 26000UL;  // darunter antwortet der Abruf mit 503, der Browser fragt erneut
static constexpr uint32_t RB_FONT_STALE_MS = 60000;

struct RbFontUpload { bool active; uint8_t id; uint32_t total, got, crc, owner, lastMs; };
static RbFontUpload rbFontUp = {};

void rbFontBegin() {
  if (!libraryMounted) return;
  if (!LittleFS.exists(RB_FONT_DIR)) LittleFS.mkdir(RB_FONT_DIR);
  if (LittleFS.exists(RB_FONT_TMP)) LittleFS.remove(RB_FONT_TMP);
  // Unterbrochenes Ersetzen: die alte Fassung zurückholen
  for (uint8_t id = 1; id <= RB_FONT_EXTRA_LAST; ++id) {
    const String path = rbFontPath(id), bak = path + ".bak";
    if (!LittleFS.exists(bak)) continue;
    if (LittleFS.exists(path)) LittleFS.remove(bak); else LittleFS.rename(bak, path);
  }
  rbFontScan();
  diagnosticEvent("FONT", String("Eigene Schriften: ") + (int)rbFontCount);
}

static uint8_t rbFontOwnCount() {
  uint8_t n = 0;
  for (uint8_t i = 0; i < rbFontCount; ++i) if (rbFonts[i].id <= RB_FONT_ID_MAX) ++n;
  return n;
}
// Nächste Kennung nach der zuletzt vergebenen; erst nach einem vollen Umlauf wird eine alte wieder benutzt.
static uint8_t rbFontNewId() {
  uint8_t last = 0;
  File f = LittleFS.open(RB_FONT_NEXT, "r");
  if (f) { if (f.read(&last, 1) != 1) last = 0; f.close(); }
  if (!last) for (uint8_t i = 0; i < rbFontCount; ++i) if (rbFonts[i].id <= RB_FONT_ID_MAX && rbFonts[i].id > last) last = rbFonts[i].id;
  for (uint8_t k = 1; k <= RB_FONT_ID_MAX; ++k) {
    const uint8_t id = (last + k - 1) % RB_FONT_ID_MAX + 1;
    if (!rbFontInfo(id)) return id;
  }
  return 0;
}
static void rbFontRemember(uint8_t id) {
  File f = LittleFS.open(RB_FONT_NEXT, "w");
  if (!f) return;
  f.write(&id, 1);
  f.close();
}
static bool rbFontUsable() {
  if (!libraryMounted) { rb61Reply(false, "Dateisystem nicht eingerichtet. Zuerst in der Bibliothek einrichten.", 503); return false; }
  if (!LittleFS.exists(RB_FONT_DIR) && !LittleFS.mkdir(RB_FONT_DIR)) { rb61Reply(false, "Schriftordner konnte nicht angelegt werden.", 500); return false; }
  return true;
}
// Dateien nur ändern, wenn nichts gesendet wird und kein Programm läuft (es liest die Schriften beim Zeichnen).
static bool rbFontFree() {
  if (rb61Busy()) { rb61Reply(false, "Der Controller ist beschäftigt.", 409); return false; }
  if (rb42ProgramPlaying) { rb61Reply(false, "Während ein Programm läuft, lassen sich Schriften nicht ändern. Erst Programm stoppen.", 409); return false; }
  return true;
}
static uint32_t rbFontNumber(const char *name, uint32_t limit) {
  const String v = web.arg(name);
  if (!v.length() || v.length() > 10) return 0;
  uint64_t n = 0;
  for (size_t i = 0; i < v.length(); ++i) { if (v[i] < '0' || v[i] > '9') return 0; n = n * 10 + uint64_t(v[i] - '0'); }
  return n > limit ? 0 : (uint32_t)n;
}
static bool rbFontIdValid(uint32_t id) {
  return (id >= 1 && id <= RB_FONT_ID_MAX) || (id >= RB_FONT_EXTRA_FIRST && id <= RB_FONT_EXTRA_LAST);
}

// GET /api/fonts
void onFontList() {
  if (!libraryMounted) { web.send(200, "application/json; charset=utf-8", "{\"ok\":true,\"ready\":false,\"max\":0,\"items\":[]}"); return; }
  libraryStartJson();
  JsonChunkWriter json;
  json.add("{\"ok\":true,\"ready\":true,\"max\":"); json.addNumber(RB_FONT_MAX);
  json.add(",\"free\":"); json.addNumber(LittleFS.totalBytes() - LittleFS.usedBytes());
  json.add(",\"items\":[");
  bool first = true;
  for (uint8_t i = 0; i < rbFontCount; ++i) {
    RbFontHeader h;
    if (!rbFontReadHeader(rbFonts[i].id, h)) continue;
    char name[sizeof(h.name) + 1] = {};
    memcpy(name, h.name, min<size_t>(h.nameLen, sizeof(h.name)));
    if (!first) json.add(",");
    first = false;
    json.add("{\"id\":"); json.addNumber(rbFonts[i].id);
    json.add(",\"name\":"); json.add(jsonQuote(String(name)));
    json.add(",\"count\":"); json.addNumber(h.count);
    json.add(",\"two\":"); json.addNumber(h.flags & RB_FONT_TWO);
    char rev[9];
    // Kennung = Pruefsumme ueber den Kopf. Er enthaelt Name, Masse und die Pruefsumme aller Zeichen, aendert sich also mit allem.
    snprintf(rev, sizeof(rev), "%08lx", (unsigned long)(rb61Crc32Update(0xFFFFFFFFUL, reinterpret_cast<const uint8_t *>(&h), sizeof(h)) ^ 0xFFFFFFFFUL));
    json.add(",\"rev\":\""); json.add(rev); json.add("\"}");
  }
  json.add("]}");
  json.finish();
}

// GET /api/font/get?id=   Antwort: die Datei selbst
// Das WLAN sendet langsamer, als die Datei gelesen wird; gestaute Stücke liegen im Heap. Deshalb wartet jedes Stück kurz,
// bis wieder genug frei ist.
static void rbFontWaitHeap() {
  const uint32_t start = millis();
  while (ESP.getFreeHeap() < RB_FONT_GET_MIN_HEAP && millis() - start < 400UL) { rbBeat = millis(); delay(5); }
}
void onFontGet() {
  const uint32_t id = rbFontNumber("id", RB_FONT_EXTRA_LAST);
  if (!rbFontIdValid(id) || !rbFontInfo((uint8_t)id)) { rb61Reply(false, "Schrift nicht gefunden.", 404); return; }
  if (ESP.getFreeHeap() < RB_FONT_GET_MIN_HEAP) {
    ++httpHeapDeferred;
    web.sendHeader("Retry-After", "1");
    rb61Reply(false, "Speicher knapp, bitte gleich noch einmal versuchen.", 503);
    return;
  }
  File f = LittleFS.open(rbFontPath((uint8_t)id), "r");
  if (!f) { rb61Reply(false, "Schrift nicht lesbar.", 500); return; }
  web.sendHeader("Cache-Control", "no-store");
  web.setContentLength(f.size());
  web.send(200, "application/octet-stream", "");
  uint8_t buf[512];
  int n;
  while ((n = f.read(buf, sizeof(buf))) > 0) { rbFontWaitHeap(); web.sendContent(reinterpret_cast<const char *>(buf), (size_t)n); }
  f.close();
}

// Vollständige Zwischendatei prüfen: Kopf, Größe, Prüfsummen, Codes aufsteigend, Stellen im Datenteil.
// Laufweite und Ausschnitt jedes Zeichens begrenzt das Lesen selbst.
static bool rbFontCheckFile(RbFontHeader &h, uint32_t wholeCrc) {
  File f = LittleFS.open(RB_FONT_TMP, "r");
  if (!f) return false;
  bool ok = f.read(reinterpret_cast<uint8_t *>(&h), sizeof(h)) == (int)sizeof(h) && rbFontHeaderValid(h, f.size());
  uint32_t all = rb61Crc32Update(0xFFFFFFFFUL, reinterpret_cast<const uint8_t *>(&h), sizeof(h)), body = 0xFFFFFFFFUL;
  const uint8_t entry = rbFontVersion(h) == 2 ? 5 : 2;
  int32_t before = 31;
  uint8_t raw[250];                                   // Vielfaches von 5 und 2
  for (uint32_t i = 0; ok && i < h.count;) {
    const uint16_t n = (uint16_t)min<uint32_t>(sizeof(raw) / entry, h.count - i);
    ok = f.read(raw, n * entry) == n * entry;
    for (uint16_t k = 0; ok && k < n; ++k) {
      const uint8_t *e = raw + k * entry;
      const int32_t cp = rbFontWord(e);
      ok = cp > before && (entry == 2 || (uint32_t(e[2]) | (uint32_t(e[3]) << 8) | (uint32_t(e[4]) << 16)) + 5 <= h.dataSize);
      before = cp;
    }
    all = rb61Crc32Update(all, raw, n * entry); body = rb61Crc32Update(body, raw, n * entry);
    i += n;
  }
  int n = 0;
  while (ok && (n = f.read(raw, sizeof(raw))) > 0) { all = rb61Crc32Update(all, raw, n); body = rb61Crc32Update(body, raw, n); }
  f.close();
  rbBeat = millis();
  return ok && (all ^ 0xFFFFFFFFUL) == wholeCrc && (body ^ 0xFFFFFFFFUL) == h.crc;
}

// POST /api/font/put   off up data; beim ersten Stück zusätzlich total, crc und id (0 = neue Schrift)
void onFontPut() {
  if (!rbFontUsable()) return;
  const uint32_t token = rb61UpToken();
  const bool foreign = rbFontUp.active && token != rbFontUp.owner && millis() - rbFontUp.lastMs < RB_FONT_STALE_MS;
  if (web.arg("abort") == "1") {
    if (!foreign) { rbFontUp.active = false; if (LittleFS.exists(RB_FONT_TMP)) LittleFS.remove(RB_FONT_TMP); }
    rb61Reply(true, foreign ? "Nichts verworfen: Ein anderes Gerät lädt gerade hoch." : "Upload verworfen.", 200);
    return;
  }
  if (!rbFontFree()) return;
  if (foreign) { rb61Reply(false, "Gerade lädt ein anderes Gerät eine Schrift hoch. Bitte kurz warten.", 409); return; }
  const String data = web.arg("data");
  uint8_t raw[RB61_CHUNK_RAW + 8];
  const int got = data.length() && data.length() <= (size_t)RB61_CHUNK_RAW / 3 * 4 + 8 ? rb61B64Decode(data.c_str(), data.length(), raw) : 0;
  if (got <= 0 || got > RB61_CHUNK_RAW) { rb61Reply(false, "Datenstück fehlt oder ist ungültig.", 400); return; }
  const uint32_t off = rbFontNumber("off", RB_FONT_FILE_MAX);

  if (off == 0) {
    const uint32_t total = rbFontNumber("total", RB_FONT_FILE_MAX), id = rbFontNumber("id", RB_FONT_EXTRA_LAST);
    if (total <= sizeof(RbFontHeader) || (uint32_t)got > total) { rb61Reply(false, "Die Schrift ist zu groß oder unvollständig.", 400); return; }
    if (id && !rbFontIdValid(id)) { rb61Reply(false, "Ungültige Schriftnummer.", 400); return; }
    if (id && id <= RB_FONT_ID_MAX && !rbFontInfo((uint8_t)id)) { rb61Reply(false, "Die zu ändernde Schrift fehlt.", 404); return; }
    if (!id && rbFontOwnCount() >= RB_FONT_MAX) { rb61Reply(false, String("Es sind schon ") + (int)RB_FONT_MAX + " Schriften gespeichert. Bitte erst eine löschen.", 409); return; }
    rbFontUp.active = false;
    if (LittleFS.exists(RB_FONT_TMP)) LittleFS.remove(RB_FONT_TMP);
    if (!rb61FreeFor(total)) { rb61Reply(false, "Nicht genug freier Speicher für die Schrift.", 507); return; }
    rbFontUp = RbFontUpload{true, (uint8_t)id, total, 0, rbFontNumber("crc", 0xFFFFFFFFUL), token, 0};
  } else if (!rbFontUp.active || off != rbFontUp.got || rbFontUp.got + (uint32_t)got > rbFontUp.total) {
    rb61Reply(false, "Upload-Reihenfolge stimmt nicht. Bitte neu beginnen.", 409);
    return;
  }
  File f = LittleFS.open(RB_FONT_TMP, off ? "a" : "w");
  const bool written = f && f.write(raw, got) == (size_t)got;
  if (f) f.close();
  if (!written) { rbFontUp.active = false; LittleFS.remove(RB_FONT_TMP); rb61Reply(false, "Schreiben ins Dateisystem fehlgeschlagen.", 500); return; }
  rbFontUp.got += (uint32_t)got;
  rbFontUp.lastMs = millis();
  if (rbFontUp.got < rbFontUp.total) { rb61Reply(true, "Stück gespeichert.", 200); return; }

  rbFontUp.active = false;
  RbFontHeader h;
  if (!rbFontCheckFile(h, rbFontUp.crc)) {
    LittleFS.remove(RB_FONT_TMP);
    diagnosticEvent("FONT", "Upload verworfen: Schriftdatei ungültig oder Prüfsumme falsch", true);
    rb61Reply(false, "Die Schrift ist unterwegs beschädigt worden oder ungültig. Bitte erneut speichern.", 422);
    return;
  }
  const uint8_t id = rbFontUp.id ? rbFontUp.id : rbFontNewId();
  if (!id) { LittleFS.remove(RB_FONT_TMP); rb61Reply(false, "Keine freie Schriftnummer mehr.", 507); return; }
  if (!rbFontUp.id) rbFontRemember(id);   // vor dem Umbenennen: die Nummer gilt auch nach einem Abbruch als vergeben
  rbFontRelease();                        // die alte Fassung darf beim Ersetzen nicht offen sein
  if (!rb61MoveOver(RB_FONT_TMP, rbFontPath(id))) {
    LittleFS.remove(RB_FONT_TMP);
    rbFontScan();
    rb61Reply(false, "Schrift konnte nicht gespeichert werden.", 500);
    return;
  }
  rbFontScan();
  diagnosticEvent("FONT", String("Schrift gespeichert, Nr. ") + (int)id + ", " + (int)h.count + " Zeichen");
  rb61Reply(true, "Schrift gespeichert.", 200, id);
}

// POST /api/font/delete  id
void onFontDelete() {
  if (!rbFontUsable() || !rbFontFree()) return;
  const uint32_t id = rbFontNumber("id", RB_FONT_EXTRA_LAST);
  if (!rbFontIdValid(id) || !LittleFS.exists(rbFontPath((uint8_t)id))) { rb61Reply(false, "Schrift nicht gefunden.", 404); return; }
  rbFontRelease();
  const bool ok = LittleFS.remove(rbFontPath((uint8_t)id));
  rbFontScan();
  if (ok) diagnosticEvent("FONT", String("Schrift gelöscht, Nr. ") + (int)id);
  rb61Reply(ok, ok ? "Schrift gelöscht." : "Löschen fehlgeschlagen.", ok ? 200 : 500, id);
}
