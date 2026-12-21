# RavestickBoard · Hardwaretest v0.8.5-dev (Uhrzeit als Animation)

**Stand: 20.12.2026 · vor dem Flashen geschrieben.** Ersetzt den Testplan von 0.8.4.1 (liegt in `archive/`). 0.8.5 enthält alles aus 0.8.4.1. Neu: Uhrzeit als Animation, Designs und Kurzwahl-Quelle „Uhr“, Zeit je Bild bis 60 s, Vortest.

**Rückfallversion:** v0.8.4.1. **Reihenfolge:** Gruppe B (Vortest) zuerst. Spielt die Tafel keine 60 s je Bild ab, ist die Uhr in dieser Form nicht möglich; dann Gruppen C bis F auslassen.

## Vorbereitung

1. Mit 0.8.4.1 ein JSON-Backup ziehen. Die Uhr-Designs sind nicht im Backup.
2. Arduino IDE wie bisher (Arduino-ESP32 3.3.12, NimBLE-Arduino 2.5.2, ESP32C3 Dev Module, USB CDC On Boot Enabled, Partition „No OTA (2MB APP/2MB SPIFFS)“). Den Ordner `firmware/RavestickBoard_v0_8_5` öffnen.
3. Eine Referenzuhr mit Sekundenanzeige und eine Stoppuhr bereithalten; iPhone, Laptop und eine Tafel.

## A. Aufspielen und Start

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| A1 | Sketch `firmware/RavestickBoard_v0_8_5/RavestickBoard_v0_8_5.ino` kompilieren. Die beiden Zahlen am Ende (Programmspeicher, globale Variablen) in „Messwerte“ eintragen. | Kompiliert ohne Fehler und **ohne** die vier `-Wvolatile`-Warnungen von 0.8.4.1. Zum Vergleich 0.8.4.1: Programmspeicher 1.630.681 Byte (77 %), globale Variablen 79.496 Byte. |
| A2 | Flashen, mit dem WLAN RavestickBoard verbinden, Oberfläche öffnen (`http://192.168.4.1`). | Startseite wie gewohnt; Bibliothek, Programme, Animationen und Kurzwahlen sind noch da; Version 0.8.5-dev; im Menü steht zwischen „Animationen“ und „Ambiente“ der Punkt „Uhrzeit“ mit Uhr-Symbol. |

## B. Vortest: 60 Sekunden je Bild (zuerst, davon hängt die Uhr ab)

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| B1 | Einstellungen, Animationstest, **Vortest Uhr (2 × 60 s)** antippen. Mit der Stoppuhr messen, wie lange Bild 01 und Bild 02 stehen; die Zeiten in „Messwerte“ eintragen. Mindestens drei Durchläufe beobachten. | Bild 01 steht etwa 60 s, dann Bild 02 etwa 60 s, dann wieder 01. **Wenn die Tafel schneller wechselt oder hängt: hier abbrechen, die Uhr (Gruppen C bis F) nicht testen, Beobachtung notieren.** |
| B2 | Diagnose öffnen und den Eintrag zum Vortest ansehen. | „Animationstest gesendet“, Status der Tafel in Ordnung, kein Fehlercode. |
| B3 | Im Animationstest bei „Zeit je Frame“ `60001` eintragen und „Farben (7 Frames)“ senden. | Meldung, dass die Zeit zwischen 1 und 60000 ms liegen muss; nichts wird gesendet. Danach `700` eintragen: Die Farben laufen wie in 0.8.4.1. |
| B4 | „Grenze: 79 Frames“ und „80 Frames (Fehler erwartet)“ senden. | 79 Frames laufen; 80 lehnt die Tafel mit Fehlercode ab (wie in 0.8.4.1). |

## C. Uhrzeit: Bedienung und Vorschau

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| C1 | Menü, „Uhrzeit“ öffnen. | Seite mit Vorschau der aktuellen Uhrzeit (Voreinstellung `{h}:{m}`, 24 Stunden, mit führender Null, 30 Minuten). Knöpfe wie auf den anderen Seiten: gelb „Uhr senden“, grau die übrigen, rot „Löschen“. |
| C2 | Zeile 1 leeren, dann nacheinander „Stunde {h}“, „Minute {m}“ und „AM/PM {ap}“ antippen. Danach `ES IST {h}:{m}` eintippen. | Die Platzhalter erscheinen im Textfeld; die Vorschau zeigt Freitext und Uhrzeit gemeinsam. Bei leerem Text ist „Uhr senden“ gesperrt und ein Hinweis steht da. |
| C3 | Alle fünf Schriften nacheinander wählen (Original Normal, Original Bold, Engschrift, Mini Einzeilig, Mini Zweizeilig). | Die Vorschau zeigt die Uhrzeit in jeder Schrift wie der Blocktext sie zeigen würde. Bei „Mini · Zweizeilig“ erscheinen Zeile 2 und ihre Farbe; bei den anderen verschwinden sie. |
| C4 | Zweizeilig: Zeile 1 `ES IST`, Zeile 2 `{h}:{m}`; verschiedene Farben je Zeile. | Beide Zeilen in ihrer Farbe, Vorschau und später die Tafel gleich. |
| C5 | Zeitformat „12 Stunden mit AM/PM“, Text `{h}:{m} {ap}`; dann „ohne führende Null“. | Vorschau zeigt z. B. `03:09 PM`, ohne führende Null `3:09 PM`. Bei 24 Stunden bleibt `{ap}` leer. |
| C6 | Einen zu langen Text eintragen (z. B. `{h}:{m} UHR UHR UHR`). | Warnung mit Pixelbreite; „Uhr senden“ lässt sich nicht antippen, solange der Text nicht passt. |
| C7 | Ausrichtung auf „Zentriert“ lassen und den Hinweistext unter der Vorschau lesen. | Bei schwankender Ziffernbreite steht ein Hinweis zur Breite; links- und rechtsbündig sind wählbar. |

## D. Uhrzeit: Senden, Start zur vollen Minute

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| D1 | Laufzeit 5 Minuten, „Uhr senden“, mit einer Referenzuhr (Sekundenanzeige) beobachten. | Unten erscheint die Pille „Übertragung mit Wartezeit · Start in … s · die Uhr zeigt ab hh:mm“ mit Countdown; Bedienknöpfe sind gesperrt, „Abbrechen“ ist aktiv. Danach „Übertragung läuft …“, dann ist alles frei. |
| D2 | Das erste Bild nach dem Senden: Zeit zwischen dem Erscheinen und der vollen Minute der Referenzuhr in „Messwerte“ eintragen. Dreimal wiederholen. | Die Tafel zeigt hh:mm der angekündigten Minute und zeigt sie zur vollen Minute, Abweichung nur wenige Sekunden (Ziel unter 5 s; die Abweichung ist die Schwankung der Übertragungsdauer). |
| D3 | 5 Minuten lang zuschauen und die Minutenwechsel mit der Referenzuhr vergleichen. | Jede Minute wechselt das Bild; die Abweichung bleibt über die 5 Minuten gleich (kein Auseinanderlaufen). Messwert in „Messwerte“. |
| D4 | „Uhr senden“, während der Wartezeit „Abbrechen“ antippen. | Meldung „Uhr abgebrochen“; die Tafel zeigt weiter den alten Inhalt, Pille und Sperre verschwinden. |
| D5 | Am iPhone „Uhr senden“, in der Wartezeit den Bildschirm sperren, nach etwa einer Minute wieder entsperren. | Entweder läuft der Ablauf weiter, oder er beginnt mit der nächsten vollen Minute neu bzw. meldet die verpasste Wartezeit. Bitte beschreiben, was passiert. |
| D6 | Während ein Programm läuft: „Uhr senden“. | Das Programm wird nach dem laufenden Schritt beendet, die Uhr folgt (wie bei einer Animation). |

## E. Uhrzeit: Laufzeit

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| E1 | Laufzeit 30 Minuten senden und laufen lassen. Zum Schluss Diagnose, RAM-Datei und `/api/http.txt` speichern. | Kein ungeplanter Neustart, keine BLE-Fehler. Kleinsten freien Heap in „Messwerte“ eintragen. |
| E2 | Laufzeit 79 Minuten (Maximum) senden; Dauer der Übertragung in „Messwerte“ eintragen. | Fehlerfrei; Übertragung etwa 54 s (Schätzung 2,4 s + 0,65 s je Bild). Laufzeit 80 lässt sich nicht eingeben (Feld begrenzt auf 79). |
| E3 | Nach Ablauf der letzten Minute weiter zuschauen (bei kurzer Laufzeit, z. B. 3 Minuten). | Die Tafel beginnt wieder beim ersten Bild (alte Uhrzeit). Das ist so gewollt und im Hinweistext der Seite erklärt. |

## F. Uhr-Designs und Kurzwahl

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| F1 | Design unter einem Namen speichern („Design speichern“), danach ein anderes mit anderer Schrift und 12 Stunden. | Beide stehen unter „Gespeicherte Designs“. „Laden“ stellt Text, Schrift, Farben, Format und Laufzeit wieder her. |
| F2 | Dasselbe Design unter gleichem Namen mit Änderung erneut speichern. | Das vorhandene Design wird ersetzt, kein zweites angelegt. |
| F3 | Seite neu laden und den ESP32 einmal aus- und einschalten. | Die Designs sind noch da. |
| F4 | Auf der Startseite eine Kurzwahl belegen: Quelle **Uhr** (Symbol wie die anderen Quellen), Design wählen, speichern. | Kachel zeigt den Namen und darunter „Uhr“. |
| F5 | Die Kachel antippen. | Die Uhr startet mit Wartezeit wie in D1 (Pille unten), danach zeigt die Tafel die Uhr. |
| F6 | Während der Wartezeit dieselbe Kachel noch einmal antippen. | Abbruch mit Meldung; nichts wird gesendet. |
| F7 | Ein Design löschen, das einer Kurzwahl zugewiesen ist. | Rückfrage nennt die Kurzwahl. Nach dem Löschen zeigt die Kachel keinen Namen mehr, und das Antippen meldet, dass das Design fehlt. |
| F8 | Falls ein Kurzbefehl auf eine Uhr-Kurzwahl zeigt: auslösen. | Meldung, dass die Uhr nur aus der Oberfläche startet (Antwort 409); die Tafel bleibt unverändert. |

## G. Gesamtlauf

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| G1 | Lauftext, Blocktext, Animation, Ambiente-Farbe nacheinander senden. | Alles wie in 0.8.4.1; die Zeit je Bild bis 2000 ms bei normalen Animationen unverändert. |
| G2 | Ein Programm starten und beenden; danach eine Kurzwahl mit Animation antippen. | Programm läuft und endet; Kurzwahl wie gewohnt. |
| G3 | Am Ende Diagnose-Datei, RAM-Datei und `http://192.168.4.1/api/http.txt` speichern; kleinsten freien Heap eintragen. | Keine ungeplanten Neustarts, keine Fehler; Heap-Minimum nicht deutlich unter 0.8.4.1 (19.924 Byte). |

## H. Offen aus 0.8.4.1 (nachholen, soweit möglich)

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| H1 | Fenstergröße am iPhone quer: Dialog „Text“ im Editor und Kurzwahl-Dialog ansehen. | Das Fenster passt auf den Bildschirm (Beobachtung aus D1 von 0.8.4.1: etwas zu groß). |
| H2 | Messung mit 40 gespeicherten Animationen (Heap, freier Dateisystemplatz); Kurzbefehl und Screenshots für `docs/KURZBEFEHLE.md`. | Werte in „Messwerte“; Screenshots kommen in die Anleitung. |

Ergebnisse, Messwerte und Bemerkungen gehören in die Excel-Datei; Diagnose-Datei, RAM-Datei und `http://192.168.4.1/api/http.txt` bitte wie bisher mitschicken.
