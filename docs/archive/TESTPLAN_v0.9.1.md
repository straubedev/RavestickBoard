# RavestickBoard · Hardwaretest v0.9.1-dev

**Stand: 25.12.2026 · vor dem Flashen geschrieben.** Die Firmware hat sich geändert. **Am wichtigsten sind die Gruppen B, D und F.** Rückfallversion: v0.9.0.1 (getestet am 25.12.2026).

Du brauchst iPhone und Laptop, eine Tafel und zwei Schriften: die private Pokémon-Schrift und `6x12.bdf` aus [ha1tch/bdf-fonts](https://github.com/ha1tch/bdf-fonts) (Ordner `fonts`).

## A. Aufspielen

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| A1 | Backup aus 0.9.0.1 exportieren und aufheben. Danach kompilieren und die beiden Zahlen in „Messwerte“ eintragen. | Kein Fehler. Etwa 1.692.657 Byte Programmspeicher (80 %) und 81.992 Byte globale Variablen. |
| A2 | Flashen und die Oberfläche öffnen. | Version 0.9.1-dev. Bibliothek, Programme, Animationen, Kurzwahlen, Uhr-Designs und deine Schriften sind noch da. |
| A3 | Einen alten Text mit deiner Pokémon-Schrift, einen Blocktext, ein Programm und eine Animation senden. | Sieht auf der Tafel aus wie vorher. |

## B. Schriften ansehen und importieren

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| B1 | Menü, „Schriften“ öffnen und die Engschrift antippen. | Alle Schriften stehen untereinander mit Vorschau. Die Engschrift sieht so hoch aus wie auf der Tafel. Antippen zeigt ihre Zeichen. |
| B2 | „Schrift importieren“, 6x12.bdf wählen, „Alle der Datei“ antippen, bei jeder Gruppe „Alle“ wählen und speichern. | Rund 4.400 Zeichen. Ein Hinweis nennt, wie viele nicht übernommen wurden. Beim Speichern läuft eine Prozentanzeige. |
| B3 | Pokémon-Schrift neu importieren, Abstände „Wie in der Datei“ lassen, speichern und einen Text damit senden. | Abstände wie bisher, auf der Tafel wie in der Vorschau. |
| B4 | Dieselbe Datei noch einmal importieren und „Selbst festlegen“ wählen. „Zwischen Zeichen“ und „Zwischen Wörtern“ mit − und + verstellen. | Beide Abstände lassen sich getrennt einstellen. Die Vorschau folgt sofort, die Tafel zeigt nach dem Senden dasselbe. |
| B5 | Bei „Selbst festlegen“ den Haken „Ziffern gleich breit“ aus- und einschalten. Vorschautext: 11:11 00:00. | Mit Haken sind beide Uhrzeiten gleich breit. |
| B6 | „Nur Großbuchstaben“ einschalten, speichern und „Hallo“ senden. | Vorschau und Tafel zeigen HALLO. |
| B7 | Ein Foto statt einer Schrift wählen. | Verständliche Meldung, nichts wird gespeichert. |

## C. Zeichen bearbeiten und löschen

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| C1 | In 6x12 über „Zeichen suchen“ ein Zeichen finden, zum Beispiel я. | Nur die passenden Zeichen bleiben stehen. |
| C2 | Ein Zeichen antippen, ändern, Abstand links und rechts verstellen, speichern und senden. | Änderung in Vorschau und auf der Tafel. Es ist verständlich, was der Abstand bewirkt. |
| C3 | In 6x12 auswählen und eine ganze Gruppe löschen, zum Beispiel Kyrillisch. | Die Zeichen sind weg, der Rest bleibt. Die Schrift braucht weniger Speicher. |
| C4 | Ein Zeichen löschen, das in einem gespeicherten Text vorkommt. | Vorher kommt eine Warnung. |
| C5 | In Mini und danach in der Engschrift das ¥ ansehen oder selbst zeichnen und senden. | Das Zeichen erscheint in beiden Schriften, in der Engschrift doppelt so hoch. |

## D. Schneller senden

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| D1 | Einstellungen, „Erweiterte Einstellungen“, Animationstest „Balken (16 Frames)“. Zeit vom Start der Prozentanzeige bis zum Bild stoppen. | Etwa 9 statt bisher 12 Sekunden. Das Bild ist fehlerfrei. |
| D2 | Eine Animation mit vielen Frames, einen langen Lauftext und einen Blocktext mit mehreren Seiten senden. | Alles kommt vollständig an, kein Abbruch, keine Bildfehler. |
| D3 | Dasselbe mit einigen Metern Abstand zwischen ESP32 und Tafel. | Kommt an. Falls nicht: verständliche Meldung, danach lässt sich erneut senden. |

## E. Drehen

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| E1 | Einstellungen, „LED-Tafel“, „180° gedreht“ antippen und danach einen Text senden. | Anzeige und Prozentanzeige stehen auf dem Kopf. |
| E2 | Tafel vom Strom trennen und wieder einschalten. | Bleibt gedreht. |
| E3 | „Normal“ antippen. | Alles steht wieder richtig herum. |

## F. Uhr

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| F1 | Eine Uhr mit 5 Minuten Laufzeit senden. Mit der Uhr am iPhone vergleichen, wann die Tafel umspringt. | Start und Minutenwechsel liegen höchstens 2 Sekunden neben der iPhone-Uhr. Abweichung bitte notieren. |
| F2 | Dasselbe mit 79 Minuten Laufzeit. Nur den Start vergleichen. | Höchstens etwa 3 Sekunden Abweichung. Abweichung bitte notieren. |
| F3 | „Uhr senden“ antippen und in der Wartezeit abbrechen. | Der grüne Knopf wird rot und heißt „Abbrechen“. Danach wird nichts gesendet. |
| F4 | Eine Uhr von 5 Minuten bis zum Ende laufen lassen. | Die Tafel geht aus, ohne wieder bei der ersten Zeit zu beginnen. |

## G. Oberfläche

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| G1 | In Uhr und Texteditor langsam und schnell scrollen, am Laptop auch mit kleinem Fenster. | Die Vorschau wird einmal kleiner und bleibt ruhig. Ihr Rahmen ist rundum zu sehen, an den Ecken scheint nichts durch. |
| G2 | Kurzwahl öffnen, etwas senden und zurückkommen (iPhone). | Keine weiche Kante auf den obersten Kacheln, solange nichts zu scrollen ist. |
| G3 | Einstellungen durchgehen, auch „Passwort vergessen?“ und „Erweiterte Einstellungen“. | Texte sind kurz und verständlich, nichts Wichtiges fehlt. |
| G4 | Animation importieren und den Frame-Editor öffnen. | Überall steht „Frame“ für ein Einzelbild. Farben sehen aus wie in der Textvorschau. |
| G5 | Alle Menüpunkte ansehen. | Löschen ist überall gleich rot, Rahmen und Auswahl wirken einheitlich. |

## H. Testseite: Countdown

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| H1 | Im WLAN der Tafel http://192.168.4.1/test öffnen und die fünf Abschnitte durchgehen. Bei „LOS!“ sofort tippen. | Die Seite führt durch die Versuche. Antworten und Messwerte stehen unten im Protokoll. |
| H2 | „Protokoll sichern“ antippen und die Datei mitschicken. | Eine Textdatei mit allen Antworten, auch nach dem Neustart in Abschnitt 5. |

## I. Backup und Speicher

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| I1 | Backup mit Schriften exportieren, eine Schrift löschen, Backup zusammenführen. | Die Schrift ist wieder da, Texte damit lassen sich senden. |
| I2 | Das Backup aus 0.9.0.1 zusammenführen. | Wird angenommen, alte Schriften funktionieren. |
| I3 | Solange 6x12 gespeichert ist: ESP32 neu starten, dann iPhone und Laptop kurz nacheinander die Oberfläche öffnen. | Beide laden vollständig, kein Neustart. Das zweite Gerät darf etwas warten. |
| I4 | Am Ende Diagnose, RAM-Verlauf und HTTP-Spur herunterladen und mitschicken. | Kleinster freier Heap über 15.000 Byte (zuletzt 8.024). |
