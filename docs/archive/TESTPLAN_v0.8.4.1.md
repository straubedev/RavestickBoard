# RavestickBoard · Hardwaretest v0.8.4.1-dev (Korrekturen: Zeichensatz, Textfenster, Knopffarben, iPhone)

**Stand: 20.12.2026 · vor dem Flashen geschrieben.** Ersetzt den Testplan von 0.8.4 (liegt in `archive/`). 0.8.4.1 enthält alles aus 0.8.4. Neu: Zeichensatz (Dollar, kleines k, Anführungszeichen, Apostroph, Gedankenstriche, g/y/p/q in Engschrift), Textfenster im Editor mit Symbolknöpfen und Schriftliste, rote Knöpfe „Löschen“ und „Leeren“, ein Hinweis bei Ambiente, Fingerbewegung im Editor am iPhone, erweiterter Text der 403-Antwort.

**Zum Stand:** 0.8.4 ist auf der Hardware getestet (20.12.2026: Lauf von 1 h 27 min ohne ungeplante Neustarts, 944 BLE-Schreibvorgänge ohne Fehler, Host-/Origin-Prüfung bestätigt) und ist die **Rückfallversion**. 0.8.4.1 ist am Rechner geprüft (alle Tests mit Endung `0804`), **nicht kompiliert, nicht auf der Hardware, nicht auf dem iPhone.**

**Wichtig:** Die Änderungen sind klein; der Test ist deshalb kürzer als der von 0.8.4. Aus 0.8.4 bleiben drei Schritte offen und sind unten übernommen (Gruppe H).

## Vorbereitung

1. Mit 0.8.4 ein JSON-Backup ziehen; 0.8.4 als Rückfallversion aufbewahren.
2. Arduino IDE wie bisher (Arduino-ESP32 3.3.12, NimBLE-Arduino 2.5.2, ESP32C3 Dev Module, USB CDC On Boot Enabled, Partition „No OTA (2MB APP/2MB SPIFFS)“). `firmware/RavestickBoard_v0_8_4_1/RavestickBoard_v0_8_4_1.ino` öffnen, **alle acht Dateien des Ordners müssen daneben liegen**.
3. Geräte bereithalten: iPhone (App vom Homebildschirm und Safari-Tab), Laptop, eine Tafel.

## A. Aufspielen und Start

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| A1 | Sketch kompilieren. Die beiden Zahlen am Ende (Programmspeicher, globale Variablen) in „Messwerte“ eintragen. | Kompiliert ohne Fehler. Zum Vergleich 0.8.4: Programmspeicher 1.630.163 Byte (77 %), globale Variablen 79.496 Byte. Erwartet: kaum anders. |
| A2 | Flashen, mit dem WLAN RavestickBoard verbinden, Oberfläche öffnen (`http://192.168.4.1`). | Startseite wie gewohnt; Bibliothek, Programme, Animationen und Kurzwahlen sind noch da; Version 0.8.4.1-dev. |

## B. Schrift auf der Tafel

Jeweils als Lauftext oder Seite senden und die Tafel ansehen. Ein „?“ in Engschrift oder Mini oder eine Lücke in Original ist ein Fehler.

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| B1 | Original · Normal: `Karl kauft Kekse` und `k K` senden. | Das kleine k hat geschlossene Arme (45°, ein Steg aus zwei Zeilen) und ist so hoch wie n und v. |
| B2 | Original · Normal und Original · Fett: `5$ 12$ S$S` senden. | Der Strich des Dollars läuft durch das ganze Zeichen; in Normal 1 Pixel Überstand oben und unten, in Fett 2 Pixel. Beide gut lesbar. |
| B3 | Original · Normal und Fett: `Er sagte „Hallo“ und "Ja"` senden. | Anführungszeichen sind zwei gerade Striche, in allen drei Schreibweisen gleich; keine Lücke. |
| B4 | Alle vier Schriften: **it's it’s it‘s it´s it`s** senden. | Der Apostroph ist ein einzelner gerader Strich in allen fünf Schreibweisen; er ist nicht mit dem Anführungszeichen zu verwechseln. |
| B5 | Engschrift und Mini: `Er sagte „Hallo“ und "Ja"` senden. | Anführungszeichen erscheinen als zwei Striche (kein „?“). |
| B6 | Alle vier Schriften: `a-b a–b a—b a−b` senden. | Jeder Strich ist das normale Minus, keine Lücke und kein „?“. |
| B7 | Engschrift: `gypq Gymnasium Yoga` senden. | g, y, p, q haben dieselbe Oberkante wie a, e, n; kein Buchstabe ragt nach oben heraus. (g, y, p, q haben keine Unterlänge; das ist gewollt.) |
| B8 | Mini: `gypq` senden. | Großbuchstaben wie bisher (GYPQ). |

## C. Textfenster im Zeichen-Editor

Am iPhone quer prüfen (App vom Homebildschirm und Safari-Tab), danach am Laptop.

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| C1 | Editor öffnen, Werkzeug **Text** wählen, ins Bild tippen. | Ein Fenster mit Textfeld und daneben **nur einem Symbol-Knopf** (Herz mit Plus), darunter „Schrift“ als **Auswahlfeld**, Farbpalette und unten rechts zwei Knöpfe nur mit Symbol (✗ und ✓). Nichts läuft aus den Knöpfen heraus. |
| C2 | Auswahlfeld „Schrift“ antippen. | Vier Einträge: Original Normal, Original Fett, Engschrift, Mini. Die gewählte Schrift bleibt beim nächsten Öffnen erhalten. |
| C3 | „Hallo“ eingeben, Fett, Rot, ✓ antippen. | Der Text erscheint als schwebender Block (wie in 0.8.4); ✓ in der Leiste setzt ihn fest. |
| C4 | Symbol-Knopf antippen. | Das Symbolfenster liegt **über** dem Editor; ein Symbol lässt sich einfügen. |
| C5 | ✗ antippen. | Das Fenster schließt ohne Spur. |

## D. Knöpfe und Hinweise

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| D1 | Editor öffnen und die Werkzeugleiste ansehen. | „Löschen“ (Papierkorb) und „Leeren“ (Besen) sind rot (dunkles Rot, helle Schrift) wie die Knöpfe „Löschen“ in Bibliothek und Programmen; alle anderen Werkzeugknöpfe bleiben grau. |
| D2 | Ambiente öffnen (Basisfarben), dann Mischfarben. | Über den Kacheln steht derselbe Hinweis: „Eine Farbe antippen, um die gesamte Tafel mit dieser Farbe zu füllen. Die aktuelle Anzeige wird dadurch ersetzt. Mischfarben können leicht flackernd wirken.“ Unter den Kacheln steht nichts; Basis- und Mischfarben sind gleich groß. |

## E. Knöpfe am iPhone (B5 aus 0.8.4)

Nur am iPhone, jeweils in der App vom Homebildschirm und im Safari-Tab.

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| E1 | Editor quer öffnen und die Knöpfe oben (Rückgängig, Wiederherstellen, Werkzeuge, Zoom) zügig nacheinander antippen, ohne auf das Zeichenfeld zu tippen. | Jeder Tipp wirkt sofort; keine Knöpfe, die erst beim zweiten Tippen reagieren. |
| E2 | Dasselbe mit leicht verrutschendem Finger (Antippen mit Wischbewegung von wenigen Millimetern). | Der Tipp wirkt trotzdem. Bitte beschreiben, falls es weiterhin hakt, mit Gerät und iOS-Version. |
| E3 | Im Zeichenfeld mit dem Finger zeichnen, dann zwei Finger zum Zoomen. | Zeichnen und Zoomen funktionieren wie in 0.8.4; die Seite dahinter wandert nicht. |

## F. Firmware: Text der 403-Antwort

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| F1 | Am Laptop im selben WLAN: `curl.exe -i -H "Host: evil.example" http://192.168.4.1/api/status` | Antwort **403** mit der Meldung „Anfrage abgelehnt: Die Oberfläche muss direkt über die Adresse des Zugangspunkts (http://192.168.4.1) aufgerufen werden. Anfragen über einen anderen Namen oder von einer fremden Webseite werden nicht angenommen.“ |
| F2 | Alle Seiten der Oberfläche durchgehen und je eine Aktion senden. | Alles wie in 0.8.4; keine Meldung „Anfrage abgelehnt“. |

## G. Gesamtlauf und Messung

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| G1 | Lauftext, Blocktext, Animation, Ambiente-Farbe nacheinander senden. | Alles erscheint wie in 0.8.4. |
| G2 | Ein Programm starten und beenden; danach Kurzwahl antippen. | Programm läuft und endet; Kurzwahl wie gewohnt. |
| G3 | Am Ende die Diagnose-Datei, die RAM-Datei und `http://192.168.4.1/api/http.txt` speichern; den kleinsten freien Heap unter „Messwerte“ eintragen. | Keine ungeplanten Neustarts, keine Fehler; der Heap-Wert liegt nahe an den 17.136 Byte aus 0.8.4. |

## H. Offen aus 0.8.4 (nachholen, soweit möglich)

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| H1 | **Messung:** so viele Animationen speichern, wie das Limit zulässt (bis 40), dabei Heap und freien Dateisystemplatz festhalten. | Werte in „Messwerte“ (Anzahl Animationen, freier Dateisystemplatz). |
| H2 | Kurzbefehle (iPhone), falls eingerichtet: Kurzwahl 1 auslösen. | Funktioniert wie bisher (Kurzbefehle senden keinen Origin-Kopf). |
| H3 | Noch offen: iPhone-Screenshots der Kurzbefehle-Konfiguration (Tafeltext, Kurzwahl, Animation). | Kommen in die Anleitung `docs/KURZBEFEHLE.md`. |

Ergebnisse, Messwerte und Bemerkungen gehören in die Excel-Datei; die Diagnose-Datei, die RAM-Datei und `http://192.168.4.1/api/http.txt` bitte wie bisher mitschicken. Bei Fehlern in der Schrift bitte den gesendeten Text und die Schrift nennen; bei Fehlern im Editor Gerät, Querformat und Ablauf.
