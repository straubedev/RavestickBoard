# RavestickBoard · Hardwaretest v0.8.5.3-dev (Uhr geht am Ende aus, Uhr-Seite aufgeräumt)

**Stand: 23.12.2026 · vor dem Flashen geschrieben.** Ersetzt den Testplan von 0.8.5.2 (liegt in `archive/`). **Die Firmware hat sich geändert:** Der ESP32 schaltet die Tafel am Ende der Uhr aus. **Zuerst Gruppe B**, das ist die neue Funktion. **Rückfallversion:** v0.8.5.2 (getestet am 23.12.2026).

## Vorbereitung

1. Arduino IDE wie bisher, Ordner `firmware/RavestickBoard_v0_8_5_3` öffnen, kompilieren und flashen.
2. iPhone und Laptop; eine Tafel. Für Gruppe B immer eine kurze Laufzeit nehmen (2 bis 5 Minuten).

## A. Aufspielen

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| A1 | Kompilieren, die beiden Zahlen am Ende in „Messwerte“ eintragen. | Kein Fehler; Programmspeicher nur wenig größer als bei 0.8.5.1. |
| A2 | Flashen, Oberfläche öffnen. | Version 0.8.5.3-dev; Bibliothek, Programme, Animationen, Kurzwahlen und Uhr-Designs sind noch da. |

## B. Tafel geht am Ende der Uhr aus

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| B1 | Uhr mit 3 Minuten Laufzeit senden und zusehen. | Drei richtige Minuten, dann geht die Tafel wenige Sekunden vor Ende der letzten Minute aus. Die erste Zeit erscheint nicht noch einmal. Bitte notieren, wie viele Sekunden zu früh oder zu spät. |
| B2 | Wie B1, aber nach dem Start das Handy sperren oder das WLAN am Handy trennen. | Die Tafel geht trotzdem aus. |
| B3 | Uhr mit 3 Minuten senden, nach einer Minute etwas anderes senden (zum Beispiel eine Kurzwahl mit Text) und bis nach dem Ende der Uhr warten. | Der neue Inhalt bleibt an. Es kommt kein nachträgliches Ausschalten. |
| B4 | Uhr mit 3 Minuten senden, nach einer Minute die Helligkeit ändern. | Die Uhr läuft weiter und geht am Ende aus. |
| B5 | Nachdem die Uhr ausgegangen ist, eine Kurzwahl senden. | Die Tafel geht von selbst an und zeigt den Inhalt. In den Einstellungen steht bei „LED-Anzeige“ danach „Letzter Befehl: Ein“. |
| B6 | Uhr über eine Kurzwahl starten (kurze Laufzeit im Design) und das Ende abwarten, Startseite offen lassen. | Die Markierung „auf der Tafel“ an der Uhr-Kachel verschwindet, wenn die Tafel aus ist (kann einige Sekunden dauern). |
| B7 | Eine normale Animation senden und länger als die vorige Uhr laufen lassen. | Sie läuft endlos weiter und wird nicht ausgeschaltet. |

## C. Uhr-Seite

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| C1 | Uhr-Seite öffnen und langsam nach unten scrollen (iPhone, dann Laptop). | Die Vorschau hat eine eigene Box, bleibt stehen und wird kleiner, wie im Texteditor. Zwischen Kopfzeile und Vorschau scheint nichts durch. |
| C2 | Umschalter „24 h“ und „12 h“ antippen. | Die Vorschau wechselt sofort (16:33 oder 04:33), ohne AM/PM. |
| C3 | Mit „12 h“ ein Design speichern, auf eine Kurzwahl legen und von dort senden. | Die Tafel zeigt 12 Stunden. Nach dem Laden des Designs steht der Umschalter auf „12 h“. |
| C4 | „Stunde“ und „Minute“ ansehen und antippen. | Beide mit dem Listen-Uhr-Symbol, ohne Klammern; eingefügt wird weiter `{h}` und `{m}`. |
| C5 | Texte unter Laufzeit und Platzhaltern, Auswahl „Stunde“ lesen. | Kurz und verständlich; „mit führender Null“ ohne Zahl. |
| C6 | Einen Namen eintragen. | „Design speichern“ ist gelb. |
| C7 | „Uhr senden“ antippen, während die Pille unten nicht zu sehen ist (iPhone). | Die Seite gleitet weich nach unten, die Pille ist zu sehen. Sie hat zwei Zeilen und keinen Hinweis zum Abbrechen. |
| C8 | Die Seite offen lassen und auf den Minutenwechsel achten. | Die Vorschau wechselt zusammen mit der Uhr des Handys. |
| C9 | Uhr über eine Kurzwahl starten und die Kachel beobachten; in der Wartezeit antippen. | Bei „Uhr wird vorbereitet“ ist sie grau wie die anderen, erst in der Wartezeit rot mit Kreuz. Das Antippen bricht dann sofort ab. |

## D. Diagnose

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| D1 | Diagnose öffnen und ganz nach unten scrollen. | Das Log-Feld liegt im Rahmen. |
| D2 | Nach einer abgelaufenen Uhr ins Log sehen. | Eintrag „UHR · Laufzeit zu Ende: Tafel wird ausgeschaltet“, danach „OK“. |
| D3 | Am Ende Diagnose und RAM-Datei speichern. | Keine ungeplanten Neustarts; kleinster freier Heap nicht deutlich unter 22.384 Byte. |

## Bekannte Grenzen (kein Fehler)

- Schaltest du die Tafel von Hand aus und wieder ein, beginnt der Block bei seiner ersten Zeit; die Uhr stimmt dann nicht mehr.
- Startet der ESP32 während der Uhr neu, ist das Ausschalten vergessen. Die Tafel beginnt nach der letzten Minute von vorn und zeigt falsche Zeiten.
