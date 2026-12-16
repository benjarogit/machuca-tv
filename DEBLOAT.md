# Optional apps on the Mi TV 4S

[Deutsch](#deutsch) · [App list](#catalog) · [Checks and limits](#checks-and-limits)

The tool handles one optional stock package per command. It needs Python 3.11+ and recent [Android platform tools](https://developer.android.com/tools/adb). No root, downloads, TV-side helper app or firmware change. Use a computer and TV you control.

## English

1. Run `python3 -IB debloat.py` for the offline catalog. No TV is needed.
2. Connect your TV using ADB on a trusted network or USB and authorize only your own computer. Run `adb devices -l` locally. Check the target carefully and note its numeric `transport_id`. Keep that output private. If you cannot distinguish identical TVs, disconnect the others first.
3. Replace **7** in every example with the current transport number. Recheck it after reconnecting. The tool does not open a network connection to a TV or approve prompts for you.

```sh
python3 -IB debloat.py --transport 7 list
python3 -IB debloat.py --transport 7 remove print
```

The second command previews removing printing. Skip this if you use it. To proceed run the following command and type `remove print` at the interactive prompt.

```sh
python3 -IB debloat.py --transport 7 remove print --apply
```

To bring printing back, run the following and type `restore print`. Check the feature afterwards. Other features use the same commands with a different key from the table.

```sh
python3 -IB debloat.py --transport 7 restore print --apply
```

Close debugging on the TV when done. If ADB disconnects mid-operation, confirm the target again and check the list before taking another action.

## Deutsch

1. Mit `python3 -IB debloat.py` die verfügbaren Funktionen ohne Gerätezugriff anzeigen. Voraussetzung für Änderungen sind Python 3.11 oder neuer und aktuelle Android-Plattformtools auf dem Rechner.
2. Nur den eigenen Fernseher per ADB über USB oder im vertrauenswürdigen Heimnetz verbinden. Den Schlüssel vor der Freigabe prüfen. Mit `adb devices -l` die aktuelle Zahl hinter `transport_id` ablesen. Die Ausgabe enthält private Daten. Bei mehreren identischen Fernsehern zuerst die anderen trennen.
3. In allen Beispielen die **7** durch diese Zahl ersetzen. Nach einer neuen Verbindung die Nummer erneut prüfen.

| Aufgabe | Befehl für den Druckdienst |
| --- | --- |
| Status lesen | `python3 -IB debloat.py --transport 7 list` |
| Entfernung ansehen | `python3 -IB debloat.py --transport 7 remove print` |
| Im Hauptprofil entfernen | `python3 -IB debloat.py --transport 7 remove print --apply` |
| Im Hauptprofil wiederherstellen | `python3 -IB debloat.py --transport 7 restore print --apply` |

Bei einer Änderung genau den angezeigten Text eingeben, etwa `remove print`. Für andere Funktionen das Wort `print` durch ein Kürzel aus der Tabelle ersetzen. Nach jeder Änderung die betroffene Funktion prüfen. Bei Verbindungsabbruch erst den Status kontrollieren. Danach Debugging am TV wieder ausschalten.

`installed` bedeutet im Profil vorhanden, auch wenn eine App deaktiviert ist. `absent` bedeutet im Profil entfernt, aber dem System bekannt. `unavailable` bedeutet, dass das Werkzeug kein passendes Systempaket findet.

Die Werkskopie bleibt erhalten. Android soll die App-Daten behalten. Eine Wiederherstellung kann dennoch eine neue Einrichtung erfordern. Es gibt keine Garantie für freien Speicher. Bei Nutzung von Bedienungshilfen oder Vorlesefunktionen bitte `talkback` und `speech` behalten. Aktive Bildschirmschoner und die hinterlegte Reserve sind geschützt.

## Catalog

| Key | Feature affected | Betroffene Funktion |
| --- | --- | --- |
| `demo` | Store demo | Ladenvorführung |
| `print` | Android printing | Druckdienst |
| `calendar` | Google Calendar sync | Kalender-Synchronisierung |
| `colors` | Android Colors screensaver | Farben-Bildschirmschoner |
| `backdrop` | Google ambient display | Google-Hintergrundbilder |
| `mi-dream` | Xiaomi wallpaper service | Xiaomi-Bildschirmschoner |
| `partners` | Partner app setup defaults | Einrichtung von Partner-Apps |
| `voice` | Google Assistant, mic button and voice search | Sprachsuche und Mikrofontaste |
| `talkback` | Screen reader | Bildschirmleser |
| `speech` | Text-to-speech in other apps | Vorlesefunktion in Apps |

## Checks and limits

- Supported target is MiTV-MSSP3, machuca, M7322, 55 inches, Android API 30, build RTT2.211214.001.1065 release-keys, active user 0. Identity and system package membership are checked again after confirmation.
- The tool uses Android's package manager to remove registration for user 0 while requesting data retention with `-k`. Restoring registers the existing system package again. App data, defaults, permissions and updates may need attention. System files remain in place and storage savings may be minimal. This tool never removes update files separately.
- A package shown as installed may be disabled. Restoring is available for any eligible absent package, including one previously removed by another tool. It cannot reconstruct prior settings.
- Both the selected and fallback screensavers must resolve to other services. If Android still names Backdrop as the fallback, the tool leaves it in place. The tool does not rewrite defaults. Keep TalkBack and speech output if anyone relies on them. Other apps may use speech even with accessibility switched off.
- There is no bulk mode or arbitrary package input. Launchers, TV input, Cast, Play Store, update services, keyboards and HDMI management are outside the catalog.
- Hardware testing covered inventory, preview and a complete restore/remove cycle for the print service on build 1065. Other round trips are simulated. Run the offline tests with `python3 -B -m unittest -v test_debloat`.
