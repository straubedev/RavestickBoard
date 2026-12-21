# RavestickBoard · Hardwaretest v0.8.5.1-dev (Uhr-Seite nach 0.8.5)

**Stand: 21.12.2026 · vor dem Flashen geschrieben.** Ersetzt den Testplan von 0.8.5 (liegt in `archive/`). Die Firmware ist gegenüber 0.8.5 unverändert; neu ist die Oberfläche der Uhr-Seite. Aus dem Test 0.8.5 gelten weiter: Vortest 60 s je Bild in Ordnung, Uhr lief exakt, kleinster freier Heap 22.384 Byte.

**Rückfallversion:** v0.8.5 (Uhr funktioniert, Seite hat die bekannten Darstellungsfehler). **Zuerst** Gruppe A und B, weil die Korrekturen die Bedienung betreffen.

## Vorbereitung

1. Arduino IDE wie bisher (Arduino-ESP32 3.3.12, NimBLE-Arduino 2.5.2, ESP32C3 Dev Module, USB CDC On Boot Enabled, Partition „No OTA (2MB APP/2MB SPIFFS)“). Den Ordner `firmware/RavestickBoard_v0_8_5_1` öffnen.
2. iPhone, Laptop und eine Tafel; eine Referenzuhr mit Sekundenanzeige.

## A. Aufspielen und Start

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| A1 | Sketch `RavestickBoard_v0_8_5_1.ino` kompilieren; die beiden Zahlen am Ende in „Messwerte“ eintragen. | Kompiliert ohne Fehler; Zahlen praktisch wie bei 0.8.5 (1.6 MB Programm). |
| A2 | Flashen, mit dem WLAN RavestickBoard verbinden, Oberfläche öffnen. | Version 0.8.5.1-dev; Bibliothek, Programme, Animationen, Kurzwahlen und gespeicherte Uhr-Designs sind noch da. |

## B. Bedienfeld und Hinweis-Pille (Uhr-Seite)

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| B1 | Am iPhone Menü, „Uhrzeit“, ganz nach unten scrollen. | Das Bedienfeld (Helligkeit, Tempo, Knöpfe) steht unter dem Formular und verdeckt nichts; „Löschen“ und der Hinweis zu den Designs sind lesbar. |
| B2 | Zweizeilig wählen und bis zu „Farbe · Zeile 2“ scrollen. | „Farbe · Zeile 2“ ist sichtbar und mit den Farben bedienbar. Die Palettentaste steht in derselben Zeile wie die Farben. |
| B3 | Am Laptop dasselbe. | Gleiches Bild, Bedienfeld unten, nichts überdeckt. |
| B4 | „Uhr senden“ antippen und die Pille unten ansehen. | Zwei bis drei Zeilen: „Übertragung mit Wartezeit“, „Start in n s · die Uhr zeigt ab hh:mm“, dazu der Hinweis zum Abbrechen; kein Umbruch mitten in „Start in 5 s“. |

## C. Zeitformat

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| C1 | Zeitformat ansehen. | Voreinstellung „Wie dieses Gerät“; darunter steht, ob dein Gerät 24 oder 12 Stunden zeigt und was `{ap}` bewirkt. |
| C2 | Auf „24 Stunden“ und „12 Stunden mit AM/PM“ stellen, Text `{h}:{m} {ap}`. | Vorschau 24 h ohne AM/PM, 12 h mit AM oder PM. |
| C3 | Am iPhone senden („Wie dieses Gerät“) und die Tafel mit der Uhr des Handys vergleichen. | Die Tafel zeigt dieselbe Stundenzählung wie das Handy. Bitte aufschreiben, ob das stimmt und ob die Erklärung verständlich ist. |

## D. Zeichen gestalten und Symbole in der Uhr

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| D1 | Unter den Farben die Palettentaste antippen. | Fenster „Zeichen gestalten“ wie im Blocktext; die Vorschau zeigt die aktuelle Uhrzeit. |
| D2 | `{h}` antippen (ein Platzhalter wird als Ganzes gewählt), Farbe und Schrift setzen, Rückgängig und Wiederholen, „Fertig“. | Stunden in der gewählten Farbe/Schrift, Minuten unverändert; die Vorschau der Seite stimmt. |
| D3 | Herzknopf am Textfeld: ein Symbol einfügen (z. B. Herz), Text `❤{h}:{m}`. | Symbol erscheint in der Vorschau und auf der Tafel; zu breite Texte werden gemeldet. |
| D4 | Zweizeilig: Zeile 1 `ES IST`, Zeile 2 `{h}:{m}`, je eine eigene Farbe, in Zeile 2 einzelne Zeichen anders färben. | Beide Zeilen farbig wie gewählt, Tafel und Vorschau gleich. |
| D5 | Design speichern, Seite neu laden, Design laden. | Text, Gestaltung, Farben und Format kommen zurück. Wird der Speicher zu knapp (3.000 Byte), meldet die Seite das. |
| D6 | Design mit Gestaltung senden (Laufzeit 5 Minuten) und beobachten. | Jede Minute das richtige Bild, Gestaltung und Symbole auf jedem Bild. |

## E. Wiederholung aus 0.8.5

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| E1 | Ausrichtung „Zentriert“, Hinweistext unter der Vorschau lesen (früher C7 ungetestet). | Hinweis zur Ziffernbreite vorhanden; links- und rechtsbündig wählbar. |
| E2 | Am iPhone „Uhr senden“, in der Wartezeit Bildschirm sperren, nach etwa einer Minute entsperren (früher D5). | Bitte beschreiben, was passiert. |
| E3 | Kurzwahl mit Quelle „Uhr“ anlegen und antippen. | Wartezeit-Pille, danach läuft die Uhr. |
| E4 | Am Ende Diagnose, RAM-Datei und `/api/http.txt` speichern. | Keine ungeplanten Neustarts; kleinster freier Heap nicht deutlich unter 22.384 Byte. |
