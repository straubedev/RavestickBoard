# RavestickBoard · Hardwaretest v0.9.2.1-dev

**Stand: 26.12.2026 · vor dem Flashen geschrieben.** Die Firmware hat sich geändert. **Am wichtigsten sind die Gruppen D, E und F.** Rückfallversion: v0.9.1 (getestet am 25.12.2026).

Du brauchst iPhone und Laptop, eine Tafel und zwei Schriften: `6x12.bdf` aus [ha1tch/bdf-fonts](https://github.com/ha1tch/bdf-fonts) (Ordner `fonts`) und „Press Start 2P“ als TTF von [Google Fonts](https://fonts.google.com/specimen/Press+Start+2P).

## A. Aufspielen

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| A1 | In der laufenden Version ein Backup erstellen und aufheben. Danach kompilieren und die beiden Zahlen in „Messwerte“ eintragen. | Kein Fehler. Etwa 1.703.457 Byte Programmspeicher (81 %) und 79.816 Byte globale Variablen. |
| A2 | Flashen und die Oberfläche öffnen. | Version 0.9.2.1-dev. Bibliothek, Programme, Animationen, Kurzwahlen, Uhr-Designs und deine Schriften sind noch da. |
| A3 | Gleich nach dem Flashen ein Backup erstellen: Einstellungen, „Datensicherung“. | Das Backup enthält jetzt auch die Uhr-Designs (im Backup aus 0.9.1 fehlen sie). |
| A4 | Lauftext, Blocktext, Programm, Animation und einen alten Text mit eigener Schrift senden. | Sieht aus wie vorher. Ausnahme: Ein zweizeiliger Text in eigener Schrift zeigt jetzt Kleinbuchstaben, wenn er klein getippt ist. |

## B. Schriften importieren

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| B1 | Menü, „Schriften“, „Schrift importieren“, 6x12.bdf wählen und speichern. | Alle Zeichen sind ohne Vorauswahl dabei. Der Fortschritt läuft im Speichern-Knopf. |
| B2 | Press Start 2P importieren (TTF) und speichern, einen Text damit senden. | Der Editor findet die Größe selbst (8). Vorschau und Tafel zeigen dasselbe, die Kanten sind sauber. |
| B3 | Eine normale Schrift versuchen, zum Beispiel Arial als TTF. | Der Editor weist darauf hin, dass die Größe nicht erkannt wurde. Mit − und + lässt sie sich einstellen, nichts stürzt ab. |
| B4 | Beim Import „Zeichen löschen“ wählen und eine Gruppe entfernen, dann speichern. | Die Gruppe fehlt in der gespeicherten Schrift. |
| B5 | Eine gespeicherte Schrift öffnen, unter „Abstände und Höhe“ die Abstände ändern, die Schrift eine Zeile verschieben und speichern. | Vorschau folgt sofort, die Tafel zeigt nach dem Senden dasselbe. |
| B6 | Bei „Vorschautext“ einen Eintrag aus der Bibliothek auswählen. | Dein Text erscheint in der Schrift, die du gerade bearbeitest. |

## C. Zeichen bearbeiten

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| C1 | Einstellungen, „Fehlende Zeichen“, „Deutsch“ anhaken und eine Schrift ohne Umlaute öffnen. Danach den Haken entfernen und noch einmal öffnen. | Mit Haken nennt der Editor die fehlenden Zeichen, ohne Haken kommt kein Hinweis. |
| C2 | In dieser Schrift „Zeichen zusammensetzen“ antippen. | Ä, Ö, Ü und die kleinen Umlaute entstehen aus den vorhandenen Buchstaben. Passen die Punkte? |
| C3 | Das € antippen, bei „Vorlage“ ein C eintragen, ins Feld holen und fertig zeichnen. Speichern und senden. | Das C steht als Vorlage im Feld. Die Tafel zeigt dein €. |
| C4 | Mit den Pfeilen durch mehrere Zeichen gehen, ein Zeichen spiegeln und auf die Hilfslinien achten. | Alles geht ohne Umweg über die Übersicht. Die Linien helfen beim Zeichnen. |
| C5 | Ein Zeichen ändern, speichern, die Schrift wieder öffnen und „Zurück zum Original“ antippen. | Das Zeichen sieht wieder aus wie in der Datei. |
| C6 | Etwas zeichnen, nicht speichern, die Seite neu laden und „Schriften“ öffnen. | Oben steht „Weiter bearbeiten“, die Änderung ist noch da. |
| C7 | Eine Schrift nur umbenennen, speichern und wieder öffnen. Danach auf dem zweiten Gerät ansehen. | Überall steht der neue Name. |
| C8 | „Als BDF-Datei sichern“ antippen und die Datei wieder importieren. | Die Datei landet auf dem Gerät. Die importierte Schrift sieht einzeilig gleich aus. |

## D. Countdown

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| D1 | Menü, „Uhrzeit“, oben „Countdown“. 20 Sekunden, Grün/Gelb/Rot, Balken an, Abspann LOS! mit 10 Sekunden blinkend. Senden. | Zählt sauber bis 1 und wechselt die Farbe, der Balken wird kürzer. LOS! blinkt, danach geht die Tafel aus, ohne dass noch einmal die 20 aufblitzt. |
| D2 | Die Abspannseite antippen, „Seite löschen“ und noch einmal 20 Sekunden senden. | Dort steht „kein Abspann“. Nach der 1 wird die Tafel sofort dunkel und geht aus. Blitzt die 20 noch einmal auf, bitte notieren. |
| D3 | 60 Sekunden mit einem Abspann aus zwei Seiten, zusammen 19 Sekunden. Mit einer Stoppuhr vergleichen. | Höchstens 1 Sekunde Abweichung. Beide Seiten stehen so lange wie eingestellt. Hier darf am Ende kurz die 60 aufblitzen, weil alle Frames belegt sind. Abweichung bitte notieren. |
| D4 | Eigene Schrift wählen, Text „NOCH {s}“, eine feste Farbe, Anzeige „0:59“. | Vorschau und Tafel zeigen dasselbe. Ist der Text zu breit, sagt es die Seite vorher. |
| D5 | „Null um Uhrzeit“, eine Zeit in etwa 4 Minuten, 30 Sekunden. Senden, Bildschirm anlassen und mit der iPhone-Uhr vergleichen. | In der Wartezeit bleibt die Tafel bedienbar. Null fällt höchstens 1 Sekunde neben die Uhrzeit. Abweichung bitte notieren. |
| D6 | Eine Uhrzeit einstellen, die heute schon vorbei ist. Nicht senden. | Unten steht „Null morgen um …“. |
| D7 | „Null um Uhrzeit“ mit einer Zeit in etwa 30 Sekunden, danach einmal in der Wartezeit abbrechen. | Zu knapp: Es kommt ein Hinweis statt eines falschen Starts. Abbrechen sendet nichts. |

## E. Danach

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| E1 | Countdown mit 10 Sekunden und „Danach“ ein Blocktext aus der Bibliothek. Das Handy nach dem Senden sperren. | Der Blocktext kommt von selbst, auch ohne Handy. |
| E2 | Dasselbe mit einem Programm, einer Ambiente-Farbe und einer Animation. | Alle drei starten. Der Startbildschirm zeigt, was gerade läuft. |
| E3 | Eine Uhr mit 2 Minuten und „Danach“ einem Lauftext senden. Bis zum Ende warten. | Nach der letzten Minute kommt der Lauftext. Es ist keine falsche Uhrzeit zu sehen. |
| E4 | Einen Countdown mit „Danach“ senden und vor dem Ende einen anderen Text senden. | Der andere Text bleibt stehen. |
| E5 | Einen Countdown mit „Danach“ senden und vor dem Ende „Aus“ antippen. | Die Tafel bleibt aus. |
| E6 | Einen Countdown mit 60 Sekunden und „Danach“ einem Text senden. Während er läuft den ESP32 außer Reichweite bringen, einen zweiten Countdown mit einem anderen „Danach“ senden, bis die Fehlermeldung kommt, und zurückkommen. | Am Ende kommt der Inhalt des ersten Countdowns, nicht der des zweiten. Schwer zu treffen, darf ausgelassen werden. |

## F. Uhr

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| F1 | Eine Uhr mit 5 Minuten senden, danach eine mit 79 Minuten. Start mit der iPhone-Uhr vergleichen. | Beide höchstens 2 Sekunden Abweichung (zuletzt war die lange 4 Sekunden zu früh). Abweichung bitte notieren. |
| F2 | Uhr senden und das iPhone in der Wartezeit so lange sperren, bis der Start vorbei ist. Dann entsperren. | Die Uhr wartet auf die nächste volle Minute oder meldet, dass der Start verpasst wurde. Sie zeigt nie eine falsche Zeit. |
| F3 | Ein Design mit „Danach“ speichern, laden und einmal über eine Kurzwahl starten. | Der Inhalt danach gehört zum Design und kommt auch über die Kurzwahl. |

## G. Backup

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| G1 | Backup mit Uhr-Designs und Schriften erstellen. Ein Design und eine Schrift löschen, Backup zusammenführen. | Beides ist wieder da, nichts ist doppelt. Kurzwahl und „Danach“ passen noch. |
| G2 | Dasselbe Backup noch einmal zusammenführen, danach das aus A1. | Keine doppelten Schriften, Designs oder Texte. |
| G3 | iPhone und Laptop öffnen, auf beiden „Uhrzeit“ aufrufen. Am Laptop ein Design speichern, danach am iPhone eine Sprache anhaken. Am Laptop neu laden. | Design und Sprache sind beide da. |

## H. Oberfläche

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| H1 | Einstellungen öffnen und alle vier Unterseiten ansehen. | Die Übersicht nennt Tafel, WLAN-Passwort und Sprachen richtig. Der Pfeil führt zurück. |
| H2 | Diagnose öffnen, „Animationstest“ aufklappen und „Farben“ senden. | Das Muster erscheint auf der Tafel. |
| H3 | Menü öffnen und alle Einträge ansehen. | Jedes Symbol passt zu seinem Eintrag. |
| H4 | „Animation importieren“ öffnen. | Unter den vier Kacheln ist kein leerer Rand mehr. |
| H5 | Schriften, Uhrzeit und Countdown auf iPhone und Laptop ansehen. | Nichts ragt heraus, die Farben passen zum Rest. |

## I. Speicher

| Nr. | Was du tust | Was du siehst (Erwartung) |
|---|---|---|
| I1 | Diagnose, RAM-Verlauf und HTTP-Spur herunterladen. Erst danach weiter mit I2, denn der Neustart löscht die Messwerte. | Kleinster freier Heap über 15.000 Byte (zuletzt 16.220). |
| I2 | ESP32 neu starten, dann iPhone und Laptop kurz nacheinander die Oberfläche und „Schriften“ öffnen. | Beide laden vollständig, kein weiterer Neustart. |
| I3 | Die drei Dateien noch einmal herunterladen. Alle sechs mitschicken. | Auch hier über 15.000 Byte. |
