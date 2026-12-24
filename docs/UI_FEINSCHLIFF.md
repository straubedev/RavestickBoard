# UI-Feinschliff vor v1.0.0

**Stand: 24.12.2026.** Grundlage ist ein unabhängiges Review des Quelltexts von 0.9.0 mit 35 Punkten, danach im Browser bei 320, 375, 390 und 1280 Pixel Breite nachgemessen. Die Nummern UI-01 bis UI-35 stammen aus dem Review.

## Leitplanken

- Farbwelt, Navigation, Bedienlogik und Aussehen bleiben. Kein Redesign, keine neuen Funktionen.
- Gelb = Speichern, Auswahl, Bestätigen. Mint (`#3ddc97`) = Senden. Grau-Blau = Nebenaktion. Dunkelrot (`#522f35`) = Löschen.
- Vorhandene Bausteine benutzen statt sie zu kopieren und mit Sonderregeln zu korrigieren.
- Sicherheitsrelevante Hinweise nicht streichen, sondern dort zeigen, wo sie gebraucht werden.

## Reihenfolge

| Paket | Wann | Punkte |
|---|---|---|
| **1. Fehler** | erledigt in 0.9.0.1 | UI-04, 05, 12, 13, 14, 15, 16, 17, 32 |
| **2. Texte und Einstellungen** | eigener Build nach bestandenem Hardwaretest, vor Deutsch/Englisch | UI-06 bis 10, 21 bis 31, 33, 34 |
| **3. CSS und Komponenten** | abschließender Feinschliff vor 1.0.0 | UI-01, 02, 03, 11, 19, 20 |
| **Bleibt, wie es ist** | entschieden 24.12.2026 | UI-18, 35 |

## Paket 1: erledigt in 0.9.0.1

- [x] **UI-04** Löschen in der Schriftenliste ist rot (`.secondary.danger` wie überall).
- [x] **UI-05** Der Importhinweis steht im Abschnitt „Bibliothek & Datensicherung“.
- [x] **UI-12** Lange Schriftnamen brechen um; eigene statische Darstellung statt der Bibliotheksnamen.
- [x] **UI-13, UI-14** „Zeichen hinzufügen“ und Legende stehen vor dem Zeichenraster.
- [x] **UI-15** „Probleme anzeigen (Anzahl)“ im Stil der vorhandenen Chips.
- [x] **UI-16** Der Zeichen-Editor nutzt die Fußleiste von „Zeichen gestalten“ (`.rbz-foot`).
- [x] **UI-17** Das Zeichenfeld richtet sich nach der echten Innenbreite seiner Box.
- [x] **UI-32** Kurzwahl-Quellen: fünf gleich große Kacheln, am Handy drei oben und zwei mittig darunter, ab 560 Pixel fünf nebeneinander.

## Paket 2: Texte und Einstellungen

Ziel: weniger Dauertext. Was gestrichen ist, muss auch nicht übersetzt werden. Technische Grenzen und Abläufe ändern sich nicht.

### Einstellungen

- [ ] **UI-06 Backup:** „Alle Inhalte als JSON sichern oder wiederherstellen. Das WLAN-Passwort wird nicht mitgesichert.“ Den Hinweis zum Zusammenführen erst nach Auswahl der Importdatei zeigen.
- [ ] **UI-07 LED-Tafel:** Hinweis „Tafel einschalten und die Verbindung zur Hersteller-App trennen.“, Auswahl „Alle Bluetooth-Geräte anzeigen“. Den Unterschied zwischen „Als meine Tafel speichern“ und „Jetzt nutzen“ bei den Suchergebnissen erklären.
- [ ] **UI-08 WLAN-Passwort:** unter dem Feld „8–63 Zeichen, keine Umlaute.“; beim Speichern der Hinweis auf den WLAN-Neustart; aufklappbar „Passwort vergessen?“ mit der vollständigen BOOT-Anleitung.
- [ ] **UI-09 WLAN-Puffer und Sicherheit** unter „Erweiterte Einstellungen“. Texte: „8 Puffer (empfohlen)“, „32 Puffer (Standard)“, „WPA2/WPA3“.
- [ ] **UI-10 Animationstest** ebenfalls dorthin, der Text zum Uhr-Vortest in denselben Abschnitt. Dass der aktuelle Tafelinhalt ersetzt wird, bleibt sichtbar. Entwicklerhinweise aufklappbar.
- Gliederung: Datensicherung, Schriften, LED-Tafel, WLAN-Passwort, Erweiterte Einstellungen (aufklappbar: WLAN-Puffer und Sicherheit, Animationstest).

### Uhr

- [ ] **UI-21 Abbrechen:** Der Knopf ist fast immer gesperrt. Vorschlag: „Uhr senden“ über die volle Breite, in der Wartezeit wird daraus „Abbrechen“. Abbruchlogik und Sperren bleiben. **Vor dem Bau entscheiden.**
- [ ] **UI-22 Texte:** „Stunde und Minute werden automatisch aktualisiert.“ · „Start zur nächsten erreichbaren vollen Minute, etwa … s Übertragung. Bildschirm bis zum Start eingeschaltet lassen.“ · „Uhr-Designs sind als Kurzwahl nutzbar, nicht in Programmen oder externen Kurzbefehlen.“ Das Ausschalten am Ende direkt bei der Laufzeit nennen. Kein Text darf eine dauerhaft laufende Uhr versprechen.

### Animationen

- [ ] **UI-23 Import-Auswahl:** Sammelabsatz unter den vier Kacheln entfernen, Hinweise erst nach der Wahl.
- [ ] **UI-24 Schwenk:** Legende unter dem Bild (gelb = Start, weiß gestrichelt = Ende, blau gepunktet = Bahn) und „Rahmen ziehen oder an den Ecken skalieren.“ Gestenhilfe bei Bedarf.
- [ ] **UI-25 Farbumsetzung:** ein Text je gewähltem Verfahren. Schwelle: „Wandelt Farben in gleichmäßige Farbflächen um.“ Floyd-Steinberg: „Täuscht Zwischentöne durch verteilte Farbpixel vor.“ Mehrheitsfarbe: „Erhält klare Farbflächen von Pixelgrafiken.“ Hinweise auf gesperrte Regler bleiben.
- [ ] **UI-26 Begriffe:** Ein Einzelbild einer Animation heißt überall **„Frame“** (entschieden 24.12.2026; das Review schlug „Bild“ vor). „Bild“ bleibt für importierte Bilddateien, „Animation“ für die Folge. „Zeit je Frame in ms“ wird zu „Frame-Dauer (ms)“. Betrifft Oberfläche, Meldungen und Doku.
- [ ] **UI-27 Klammerzusätze:** „Gleiche Rahmengröße“, „Ohne Überlappung“, „Rückwärts abspielen“, „Hin und zurück“, „Nur senden“; „GIF-Bildzeiten beibehalten“ passend zu UI-26 formulieren.

### Texteditor und „Zeichen gestalten“

- [ ] **UI-28** Neue Texte ohne „Eigenständiger Entwurf“; bei Bibliothekseinträgen den Namen zeigen.
- [ ] **UI-29** „Seite 1 von 3“ mit der Zahl vorhandener Seiten; die Obergrenze 40 nur nennen, wenn sie erreicht wird.
- [ ] **UI-30** „Tippen oder wischen zum Auswählen · Doppeltipp für ganze Wörter“, vollständige Gestenhilfe bei Bedarf.
- [ ] **UI-31** Hinweise nur, wenn sie zutreffen: Mini „Nur Großbuchstaben.“, zweizeilig „Schrift im zweizeiligen Layout fest.“, nicht färbbares Symbol.

### Kurzwahl, Bibliothek, Programme

- [ ] **UI-33** Byte-Zähler erst kurz vor der Grenze zeigen und dort erklären, dass Sonderzeichen und Emojis mehr Platz brauchen. Speicherbelegung unter Diagnose oder Einstellungen.
- [ ] **UI-34** „fest synchronisiertes Tempo“ nur zeigen, wenn deshalb der Tempo-Regler gesperrt ist.

## Paket 3: CSS und Komponenten

Ziel: die bestehende Designsprache einheitlich und wartbar umsetzen, **ohne sie optisch zu verändern**.

- [ ] **UI-01 Kaskade:** 215 Verwendungen von `!important` (gemessen in 0.9.0). Mehrfach definiert sind vor allem `.rb-dock`, `.inner-panel`, `.shortcut-grid`, `.preview-sticky` und die Regeln für die Bildschirmgrößen.
- [ ] **UI-02 Abstände** als Tokens. Vorschlag zum Prüfen: 4 Icon und Text, 8 Beschriftung und Feld, 12 Felder einer Gruppe, 16 Innenabstand einer Box, 24 zwischen Abschnitten. Ausnahmen für sehr kleine Bildschirme und den Frame-Editor.
- [ ] **UI-03 Textrollen:** Abschnittsüberschrift, Feldbeschriftung, Hilfetext, Status. Ersetzt `.hint`, `.tiny`, `.muted`, `.v42-hint`, `.rbz-hint`, `.rbz-note` und `.fe-info`. Warnungen und Fehler bleiben eigen.
- [ ] **UI-11 Datei-Import:** ein gemeinsamer Knopf für Schrift, Backup, Bild und GIF; die Farbe folgt der Bedeutung.
- [ ] **UI-19 Angeheftete Vorschau:** eine Komponente für Uhr und Texteditor statt zweier Aufbauten mit eigenen Abdeckungen.
- [ ] **UI-20 Uhr-Formular:** drei Gruppen (gestalten, senden, Designs verwalten) mit einheitlichen Abständen.
- [ ] Dialogköpfe und Fußleisten in allen Fenstern gleich aufbauen (Rest aus UI-16).

**Vorgehen:**

1. Vorher-Bilder aller Seiten und Fenster bei 320, 375, 390, 844 × 390, 820, 1280 und 1440 Pixel, dazu die berechneten Stile der wichtigen Elemente.
2. Je Komponente die tatsächlich wirksamen Regeln ermitteln und zu **einer** Definition zusammenfassen. Die alten Regeln im selben Schritt löschen.
3. Keine neuen Überschreibungen, kein neues `!important`. Die Zahl darf je Schritt nur sinken; der Build-Test hält die Obergrenze fest.
4. Bilder vergleichen. Abweichungen sind Fehler, außer sie sind vorher vereinbart (UI-02, UI-20).
5. Danach iPhone (Safari und Homebildschirm), iPad und Laptop prüfen.

## Bleibt, wie es ist

- **UI-18 Werkzeugleiste mit sieben Knöpfen:** bei 320 Pixel 37 Pixel breit, ab 375 Pixel 44 und mehr. Kein Umbruch.
- **UI-35 Verläufe:** Sie erscheinen nur, wenn in der Richtung noch Inhalt folgt. Im Hardwaretest mit beobachten: erste und letzte Zeile der Bibliothek, Kurzwahl auf kleinen Bildschirmen, Übergang zwischen Kopfzeile und Vorschau.

## Abnahme vor 1.0.0

- [ ] iPhone SE und schmale Bildschirme, iPhone 13 Pro hochkant
- [ ] Frame-Editor quer
- [ ] Laptop 1280 × 720 und 1440 × 900
- [ ] Leere und volle Listen
- [ ] Alle Texte auch in der längeren der beiden Sprachen
