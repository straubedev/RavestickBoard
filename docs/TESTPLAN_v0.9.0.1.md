# RavestickBoard · Hardwaretest v0.9.0.1-dev (eigene Schriften)

**Stand: 24.12.2026 · vor dem Flashen geschrieben.** Die Firmware hat sich geändert. **Am wichtigsten sind die Gruppen B bis D.** Rückfallversion: v0.8.5.3 (getestet am 23.12.2026).

Du brauchst iPhone und Laptop, eine Tafel und drei Schriften: die private Pokémon-Schrift sowie `6x12.bdf` und `tahoma-16.bdf` aus [ha1tch/bdf-fonts](https://github.com/ha1tch/bdf-fonts) (Ordner `fonts`).

## A. Aufspielen

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| A1 | Vor dem Flashen ein JSON-Backup aus 0.8.5.3 exportieren. Dann kompilieren und die beiden Zahlen in „Messwerte“ eintragen. | Kein Fehler. Programmspeicher rund 1.673.035 Byte (79 %), globale Variablen rund 79.768 Byte. |
| A2 | Flashen, Oberfläche öffnen. | Version 0.9.0.1-dev. Bibliothek, Programme, Animationen, Kurzwahlen und Uhr-Designs sind noch da. |
| A3 | Einen alten Text, einen Blocktext, ein Programm und eine Uhr senden. | Sieht auf der Tafel aus wie vorher. |

## B. Schrift importieren

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| B1 | Einstellungen, „Eigene Schriften“, „Schrift importieren“, die Pokémon-Schrift wählen (iPhone, Dateien-App). | Die Datei lässt sich auswählen. Übersicht mit allen Zeichen, € # $ % * < = > @ gestrichelt als fehlend. |
| B2 | Namen ändern und speichern. | Prozentanzeige, dann Meldung „importiert“. Die Schrift steht in der Liste mit „ein- und zweizeilig“. |
| B3 | 6x12.bdf wählen und auf „Zweizeilig“ schalten, dann „Probleme anzeigen“. | Ä, Ö, Ü und einige Sonderzeichen sind rot umrandet. Mit dem Knopf bleiben nur diese übrig. |
| B4 | Übersicht ansehen, ohne zu scrollen (iPhone). | „Zeichen hinzufügen“, Anzahl und Legende stehen über den Zeichen. |
| B5 | Vorauswahl zwischen Deutsch, Englisch und Kyrillisch wechseln. | Die Übersicht zeigt jeweils nur die passenden Zeichen. |
| B6 | tahoma-16.bdf unter einem langen Namen importieren. | Nur einzeilig. Ä, Ö, Ü als abgeschnitten markiert. In der Liste bricht der Name um, Löschen ist rot. |
| B7 | Eine andere Datei wählen, zum Beispiel ein Foto. | Verständliche Meldung, nichts wird gespeichert. |

## C. Zeichen bearbeiten

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| C1 | In 6x12 zweizeilig das Ä antippen, mit Stift und Radierer passend machen, „Übernehmen“, „Speichern“. | Zeichnen mit dem Finger klappt, die Seite scrollt dabei nicht mit. Der rote Rahmen ist danach weg. |
| C2 | Dieselbe Schrift einzeilig ansehen. | Das einzeilige Ä ist unverändert. |
| C3 | In der Pokémon-Schrift das fehlende € zeichnen und speichern. | Es erscheint in der Vorschau und auf der Tafel. |
| C4 | In tahoma-16 das W und das @ antippen (iPhone). | Das Zeichenfeld bleibt in seiner Box. Unten trennt eine Linie die Knöpfe ab. |
| C5 | Verschieben, Breite, Rückgängig und „Zurück zum Original“ ausprobieren. | Alles wirkt sofort in Zeichenfeld und Vorschau. |
| C6 | „Eingebaute Schriften erweitern“: ¥ für Original Normal zeichnen und in einem Lauftext senden. | ¥ erscheint auf der Tafel. Ein vorhandenes Zeichen wie A lässt sich nicht hinzufügen. |

## D. Schriften benutzen

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| D1 | Lauftext mit der Pokémon-Schrift einzeilig, dann zweizeilig senden. | Tafel und Vorschau sind gleich. |
| D2 | In „Zeichen gestalten“ einzelnen Buchstaben über „Eigene“ die Schrift geben und senden. | Nur diese Zeichen wechseln. Die Taste trägt den Schriftnamen. |
| D3 | Langen Lauftext (über 300 Zeichen) mit eigener Schrift senden. Zeit bis zum Beginn der Übertragung beachten. | Läuft sauber durch, keine Lücken, kein Neustart. |
| D4 | Blocktext mit mehreren Seiten in verschiedenen eigenen Schriften senden und in der Bibliothek speichern. | Alle Seiten richtig, nach dem Öffnen unverändert. |
| D5 | Uhr mit eigener Schrift senden. | Die Ziffern sehen aus wie in der Vorschau. |
| D6 | Programm mit Einträgen in eigenen Schriften starten, auch als „Laufband“. | Läuft wie gewohnt. |
| D7 | Im Frame-Editor mit dem Textwerkzeug eine eigene Schrift wählen. | Der Text liegt in dieser Schrift auf dem Bild. |

## E. Löschen und Backup

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| E1 | Backup mit Schriften exportieren. | Die Meldung nennt die Zahl der Schriften. |
| E2 | Eine benutzte Schrift löschen. | Die Abfrage nennt die betroffenen Einträge. Danach stehen sie mit „Schrift fehlt“ in der Bibliothek, Senden ist gesperrt. |
| E3 | Das Backup wieder zusammenführen. | Die Schrift ist zurück, und die Texte aus dem Backup lassen sich senden. Die defekten Einträge stehen getrennt daneben. |
| E4 | ESP32 vom Strom trennen und wieder anschließen. | Schriften und Zusatzzeichen sind noch da. |

## F. Oberfläche

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| F1 | In allen Menüpunkten scrollen (iPhone). | Inhalte blenden weich aus, die erste und letzte Zeile der Bibliothek bleiben gut lesbar und bedienbar. Im Texteditor scheint über der Vorschau nichts durch. |
| F2 | Eine leere Kurzwahl antippen. | Fünf gleich große Quellen: drei oben, zwei mittig darunter, am Laptop alle nebeneinander. Alle Beschriftungen passen. |
| F3 | iPhone ins Querformat drehen (Sperre im Kontrollzentrum aus), mitten in einem Text. | Hinweis „Bitte ins Hochformat drehen“. Nach dem Zurückdrehen ist alles unverändert. |
| F4 | Frame-Editor öffnen und drehen. | Im Querformat normal benutzbar, kein Hinweis. Nach dem Schließen erscheint der Hinweis. |
| F5 | iPad und Laptop, auch mit kleinem Fenster. | Kein Hinweis. |
| F6 | Ein zweites Gerät öffnet die Oberfläche, während eine Schrift gespeichert wird. | Kein Neustart; die Schrift ist auf beiden Geräten auswählbar (nach Neuladen). |

## G. Messen

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| G1 | Am Ende Diagnose, RAM-Verlauf und HTTP-Spur herunterladen. | Kleinster freier Heap möglichst über 15.000 Byte. Bitte die Dateien mitschicken. |
