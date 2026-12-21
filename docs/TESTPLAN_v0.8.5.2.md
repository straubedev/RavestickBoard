# RavestickBoard · Hardwaretest v0.8.5.2-dev (Uhr-Seite, Designsprache, Kurzwahl)

**Stand: 21.12.2026 · vor dem Flashen geschrieben.** Ersetzt den Testplan von 0.8.5.1 (liegt in `archive/`). Die Firmware ist gegenüber 0.8.5.1 unverändert; neu ist die Oberfläche. Compile 0.8.5.1: Sketch 1.639.219 Byte (78 %), globale Variablen 79.496 Byte (24 %). **Rückfallversion:** v0.8.5.1.

## Vorbereitung

1. Arduino IDE wie bisher, Ordner `firmware/RavestickBoard_v0_8_5_2` öffnen, kompilieren und flashen.
2. iPhone und Laptop; eine Tafel.

## A. Aufspielen

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| A1 | Kompilieren, die beiden Zahlen am Ende in „Messwerte“ eintragen. | Kein Fehler; Zahlen wie bei 0.8.5.1. |
| A2 | Flashen, Oberfläche öffnen. | Version 0.8.5.2-dev; Bibliothek, Programme, Animationen, Kurzwahlen und Uhr-Designs sind noch da. |

## B. Uhr-Seite: Aussehen wie der Texteditor

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| B1 | Menü, „Uhrzeit“. | „Uhrzeit“ steht in der Box. Die Vorschau bleibt beim Scrollen unter der Kopfzeile stehen. |
| B2 | Ausrichtung ansehen und antippen. | Drei Knöpfe (links, mittig, rechts) wie im Texteditor; die Vorschau folgt. |
| B3 | „Uhr senden“, „Abbrechen“, „Design speichern“, „Laden“, „Löschen“, „Stunde“, „Minute“ ansehen. | Alle mit Icon; „Uhr senden“ ist mint wie die anderen Sendeknöpfe. |
| B4 | Unter „Einstellungen“ die Knöpfe im Animationstest ansehen. | Alle fünf sind mint. |
| B5 | Menü, „Diagnose“. | „Diagnose“ steht in der Box. |

## C. Uhrzeit vom Gerät

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| C1 | Text `{h}:{m}`, Zeile ansehen: Es gibt kein Zeitformat und keinen AM/PM-Knopf. | Der Hinweis sagt, ob dein Gerät 12 oder 24 Stunden zeigt. |
| C2 | Senden und die Tafel mit dem Handy vergleichen. | Dieselbe Stundenzahl wie am Handy, bei 12-Stunden-Geräten ohne AM/PM. Bitte notieren, welches Format dein Gerät hat. |
| C3 | Am Laptop wiederholen (falls anderes Format). | Tafel passt zum jeweiligen Gerät. |

## D. Kurzwahl mit Uhr

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| D1 | Kurzwahl mit Quelle „Uhr“ antippen. | Während der Wartezeit wird die Kachel rot mit Kreuz und „Wartezeit abbrechen“; die anderen Kacheln sind gesperrt. |
| D2 | Die rote Kachel antippen. | Wartezeit wird abgebrochen, die Kachel ist wieder normal; die Tafel zeigt nichts Neues. |
| D3 | Kurzwahl erneut antippen und die Wartezeit abwarten. | Die Uhr läuft; die Kachel trägt Rahmen und Flugzeug („auf der Tafel“) wie die anderen Kurzwahlen. |
| D4 | Danach eine andere Kurzwahl (z. B. Ambiente) senden. | Die Markierung wandert zur neuen Kachel; die Uhr-Kachel ist nicht mehr markiert. |
| D5 | Die Uhr aus der Uhr-Seite senden (nicht über Kurzwahl). | Pille wie bisher; keine Kachel wird markiert, wenn das Design nicht gespeichert ist. |

## E. Wiederholung

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| E1 | Zeichen gestalten in der Uhr, Symbol, beide Zeilenfarben (aus 0.8.5.1, hat gestimmt). | Weiter in Ordnung. |
| E2 | Am Ende Diagnose und RAM-Datei speichern. | Keine ungeplanten Neustarts, kleinster freier Heap nicht deutlich unter 22.384 Byte. |
