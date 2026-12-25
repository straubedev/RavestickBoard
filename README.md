<p align="center"><img src="docs/assets/board-gif.gif" alt="CoolLEDX mit LED-Motiven" /></p>
<p align="center"><img src="docs/assets/totem.jpg" width="420" alt="RavestickBoard Festival-Totem mit Neonbanane" /></p>
<h1 align="center">🍌 RavestickBoard</h1>
<p align="center"><strong>Offline-Webcontroller für die 64 × 16-Pixel-LED-Tafel CoolLEDX / CoolLED1248 mit ESP32-C3.</strong><br>
Entstanden aus einer Festival-Banane und dem Wunsch, mehr aus der ursprünglichen CoolLED1248-App herauszuholen.</p>
<p align="center">
<img alt="Version" src="https://img.shields.io/badge/version-v0.9.1--dev-7056d8">
<img alt="Hardware" src="https://img.shields.io/badge/hardware-ESP32--C3-007c91">
<img alt="Status" src="https://img.shields.io/badge/status-dev%20hardware%20test%20pending-f3b653">
<img alt="Lizenz" src="https://img.shields.io/badge/license-MIT-brightgreen">
<img alt="Mission" src="https://img.shields.io/badge/mission-hugs%20and%20love-ff69b4">
</p>

> **Aktueller Entwicklungskandidat: v0.9.1-dev (25.12.2026).** Kompiliert, noch nicht auf der Hardware getestet. Getestete Rückfallversion: 0.9.0.1.

## Was ist RavestickBoard?

Ein kleiner **ESP32-C3 Super Mini** an der LED-Tafel öffnet das WLAN `RavestickBoard`. Du verbindest Handy oder Laptop, öffnest **http://192.168.4.1** und gestaltest dort, was die Tafel zeigt. Der ESP32 schickt es per Bluetooth an die **CoolLEDX-Tafel**, die den Inhalt danach selbstständig wiederholt.

Dafür braucht es keine App, kein Internet und keine veränderte Tafel. Die Hersteller-App bleibt nutzbar, darf aber nicht gleichzeitig mit der Tafel verbunden sein.

## Was kann es?

| Bereich | Inhalt |
|---|---|
| **Texte** | Lauftext und Blocktext (bis 40 Seiten), Farbe und Schrift pro Zeichen, 85 eigene Symbole, Live-Vorschau |
| **Schriften** | Original Normal und Fett, Engschrift, Mini; eigene Pixelschriften aus BDF-Dateien mit dem ganzen Zeichenvorrat, mit Zeichen-Editor |
| **Animationen** | GIF, Bilder und Schwenks importieren oder Frame für Frame zeichnen; bis 40 Animationen mit je 79 Frames |
| **Uhr** | Uhrzeit mit eigenem Design, 2 bis 79 Minuten, danach schaltet sich die Tafel aus |
| **Abspielen** | Bibliothek, Programme, acht Kurzwahl-Kacheln, Ambiente-Farben |
| **Bedienen** | Helligkeit, Tempo, Ein/Aus, Anzeige um 180° drehen; zwei Geräte gleichzeitig; Kurzbefehle und Siri ([Anleitung](docs/KURZBEFEHLE.md)) |
| **Sichern** | JSON-Backup mit Auswahl, eigenes WLAN-Passwort, Diagnose als Textdatei |

Ausführlich: [docs/FUNKTIONEN.md](docs/FUNKTIONEN.md)

## Aktuell: v0.9.1-dev

- Eigener Menüpunkt „Schriften“ mit allen eingebauten und eigenen Schriften
- Schriften mit mehr als 255 Zeichen; Teile lassen sich später löschen
- Abstände beim Import wie in der Datei oder frei einstellbar, Schalter „Nur Großbuchstaben“
- Übertragungen dauern etwa ein Viertel weniger
- Anzeige um 180° drehen
- Kürzere Texte, aufgeräumte Einstellungen, einheitliche Farben

**Bekannte Grenzen**

- Eine Uhr läuft als ein Block. Nach höchstens 79 Minuten geht die Tafel aus, ein Folgeblock startet nicht von selbst.
- Startet der ESP32 während der Uhr neu, bleibt die Tafel an und zeigt falsche Zeiten.
- In 0.9.1 gespeicherte Schriften lesen ältere Versionen nicht, auch nicht aus einem Backup.

## Installation

**Du brauchst:** ESP32-C3 Super Mini, Arduino IDE, das Boardpaket **esp32** von Espressif (**3.3.12**) und die Bibliothek **NimBLE-Arduino** von h2zero (**2.x**).

1. **Backup:** In der laufenden Version ein JSON-Backup erstellen.
2. **Öffnen:** `firmware/RavestickBoard_v0_9_1/RavestickBoard_v0_9_1.ino`. Alle elf Dateien bleiben im selben Ordner.
3. **Einstellen:** Board **ESP32C3 Dev Module**, **USB CDC On Boot: Enabled**, Partition **No OTA (2MB APP/2MB SPIFFS)**, **Erase All Flash: Disabled**.
4. **Flashen**, dann mit dem WLAN `RavestickBoard` verbinden und `http://192.168.4.1` öffnen.
5. **Passwort ändern:** Das Standardpasswort steht im Sketch und ist öffentlich. Ändern unter **Einstellungen → WLAN-Passwort**. Vergessen? BOOT-Taste im Betrieb 5 Sekunden halten.

Beim Aktualisieren bleiben gespeicherte Inhalte erhalten, solange Partition und „Erase All Flash“ wie oben eingestellt sind.

## Versionen

Neueste oben. Alle Einzelversionen: [VERSIONSGESCHICHTE.md](VERSIONSGESCHICHTE.md) · Einzelheiten: [CHANGELOG.md](CHANGELOG.md)

| Version | Datum | Neu | Hardwaretest |
|---|---|---|---|
| **0.9.1** | 25.12.2026 | Schriftbereich, große Schriften, schnelleres Senden, 180°-Drehung der Tafelanzeige | offen |
| **0.9.0.1** | 24.12.2026 | Korrekturen der Oberfläche nach einem Design-Review | bestanden, Rückfallversion |
| **0.9.0** | 24.12.2026 | Import eigener Schriften (BDF), Zeichen-Editor | bestanden (0.9.0.1) |
| **0.8.5.3** | 23.12.2026 | Tafel geht am Ende der Uhr aus, 24 h / 12 h | bestanden |
| **0.8.5** bis **0.8.5.2** | 20. bis 21.12.2026 | Uhrzeit mit Designs und Kurzwahl | bestanden (0.8.5.2) |
| **0.8.4** bis **0.8.4.1** | 02. bis 20.12.2026 | Bedienung am Handy, neue Zeichen, Text im Frame-Editor | bestanden |
| **0.8.0** bis **0.8.3** | 26. bis 27.11.2026 | Schwenk über große Bilder, Frame-Editor, Mischfarben | bestanden (0.8.3) |
| **0.7.0** bis **0.7.2** | 21. bis 26.11.2026 | Kurzbefehle, WLAN-Einstellungen, Backup mit Auswahl | bestanden |
| **0.6.1.8** bis **0.6.1.11** | 14. bis 17.11.2026 | 85 eigene Symbole, NimBLE, eigenes WLAN-Passwort | bestanden (0.6.1.11) |
| **0.6.0.0** bis **0.6.1.7** | 03. bis 12.11.2026 | Animationen, Sperre während der Übertragung | bestanden |
| **0.5.0** | 03.11. | „Meine Tafel“ und fremde Tafeln | bestanden |
| **0.4.0** bis **0.4.6** | 26.10. bis 03.11.2026 | Neue Oberfläche, Bibliothek, Programme, Zeichen gestalten | bestanden |
| **0.1.0** bis **0.3.5** | 22. bis 25.10.2026 | Erster Webcontroller, Blockseiten, Symbole | bestanden |

## Dokumentation

| Thema | Datei |
|---|---|
| Funktionen | [FUNKTIONEN](docs/FUNKTIONEN.md) · [KURZBEFEHLE](docs/KURZBEFEHLE.md) |
| Technik | [TECHNIK](docs/TECHNIK.md) · [DIAGNOSE](docs/DIAGNOSE.md) · [ENTSCHEIDUNGEN](docs/ENTSCHEIDUNGEN.md) |
| Planung | [ROADMAP](docs/ROADMAP.md) · [UI-FEINSCHLIFF](docs/UI_FEINSCHLIFF.md) · [THEMENSPEICHER](docs/THEMENSPEICHER.md) |
| Prüfen | [Testplan 0.9.1](docs/TESTPLAN_v0.9.1.md) · [Tests](tests/README.md) · [Hinweise für Audits](docs/AUDIT_HINWEISE.md) |
| Rechtliches | [QUELLEN UND LIZENZEN](docs/QUELLEN_UND_LIZENZEN.md) · [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES.md) |

## Mitmachen

Siehe [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) und die [Issue-Vorlagen](.github/ISSUE_TEMPLATE/). Nach Änderungen an `web/index.html` erzeugt `python tools/sync_web.py` die eingebettete Oberfläche neu.

RavestickBoard entsteht mit Unterstützung von KI-Werkzeugen (**ChatGPT und Claude**) bei Konzept, Code und Dokumentation. Getestet wird auf echter Hardware. Was nur am Rechner geprüft ist, steht so dabei.

## Dank

- **Adam Schulz**, [OpenSign](https://github.com/schulzad/coolled-sign-controller), für Austausch und Hinweise zu Animationen (`0x04`) und Bestätigungen der Tafel. Er hat die Nutzung ausdrücklich erlaubt; der Code hier ist eigenständig geschrieben.
- **h2zero** und alle Mitwirkenden von [NimBLE-Arduino](https://github.com/h2zero/NimBLE-Arduino) auf Basis von [Apache Mynewt NimBLE](https://github.com/apache/mynewt-nimble), der schlanken Bluetooth-Grundlage des Projekts.
- Weitere Protokollquellen: [coolled1248-rs](https://github.com/jean-santos/coolled1248-rs), [coolledux-linux-uploader](https://github.com/zackmcmurrin-dev/coolledux-linux-uploader), [coolledx-driver](https://github.com/UpDryTwist/coolledx-driver), [led](https://github.com/ohtaras/led).

## Lizenz

Der eigene Code steht unter der **[MIT-Lizenz](LICENSE)** (Copyright © 2026 straubedev).

| Baustein | Wofür | Lizenz |
|---|---|---|
| [Arduino-ESP32](https://github.com/espressif/arduino-esp32) | Boardpaket | nicht mitgeliefert |
| [NimBLE-Arduino](https://github.com/h2zero/NimBLE-Arduino) | Bluetooth | Apache-2.0, nicht mitgeliefert |
| [Lucide](https://lucide.dev/), teils von Feather abgeleitet | Icons | ISC und MIT, [Hinweise](THIRD_PARTY_NOTICES.md) |

Fremde Motive, Marken und importierte Schriften fallen nicht unter diese Lizenz.

<p align="center"><strong>Made for the rave, powered by a banana. 🍌</strong><br><sub>Independent project, not affiliated with the CoolLED1248/CoolLEDX manufacturer.</sub></p>
