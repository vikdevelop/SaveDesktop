# Synchronisierung zwischen Computern im Netzwerk

Neben dem Speichern und Importieren der Konfiguration können Sie mit Save Desktop diese auch zwischen Computern in Ihrem Netzwerk über einen freigegebenen Cloud-Ordner oder einen freigegebenen Syncthing-Ordner synchronisieren.

## Einrichtung auf dem ersten Computer
1. Öffnen Sie die Seite **Sync** in der App „Save Desktop“.
2. Klicken Sie auf **„Synchronisierungsdatei einrichten“**.
3. Es erscheint ein Schnell-Einrichtungsassistent:
   * Wenn Sie GNOME, Cinnamon, Budgie oder eine ältere COSMIC-Version verwenden, wird die Methode **GNOME Online Accounts** verwendet.
   * Bei KDE Plasma oder anderen Desktops wird auf **Rclone** umgeschaltet (Sie müssen lediglich einen Befehl kopieren und in das Terminal einfügen).
   * Alternativ können Sie **Syncthing** verwenden, indem Sie auf **„Stattdessen den Syncthing-Ordner verwenden“** klicken und einen zu synchronisierenden Ordner auswählen.
4. Nach Abschluss des Assistenten öffnet sich das Dialogfeld **„Synchronisierungsdatei einrichten“**:
   * Im ausgewählten Ordner wird eine **Datei zur regelmäßigen Speicherung** (Ihr Desktop-Konfigurationsarchiv) erstellt.
   * Optional können Sie das Intervall oder den Dateinamen über die Schaltfläche **„Ändern“** anpassen.
5. Klicken Sie auf **„Übernehmen“**:
   * Im selben Ordner wird eine zweite Datei namens `SaveDesktop.json` erstellt. Sie enthält den Namen der Synchronisierungsdatei und das Speicherintervall.
   * Sie werden aufgefordert, sich aus Ihrer Sitzung **abzumelden**, damit die Synchronisierung vollständig aktiviert werden kann.

## Verbindung auf einem anderen Computer herstellen
1. Rufen Sie auf dem anderen Computer erneut die Seite **„Sync“** auf.
2. Klicken Sie auf **„Mit dem Cloud-Speicher verbinden“**.
3. Es erscheint derselbe Assistent – wählen Sie Ihren synchronisierten Ordner über GNOME OA, Rclone oder Syncthing aus.
4. Nach Abschluss des Assistenten:
   * Das Dialogfeld **„Mit dem Cloud-Speicher verbinden“** wird geöffnet.
   * Wählen Sie das **Synchronisierungsintervall** aus und aktivieren oder deaktivieren Sie die **bidirektionale Synchronisierung**.
5. Klicken Sie auf **„Übernehmen“**:
   * Sie werden aufgefordert, sich **abzumelden**, oder (bei manueller Synchronisierung) darüber informiert, dass Sie die Synchronisierung über das Kopfmenü der App durchführen können.
   * Nach der erneuten Anmeldung verbindet sich Save Desktop mit dem freigegebenen Ordner und synchronisiert Ihre Konfiguration automatisch, wobei zu Beginn und am Ende eine Benachrichtigung angezeigt wird.

### Bidirektionale Synchronisierung
Wenn die **bidirektionale Synchronisierung** auf beiden Computern aktiviert ist:
* werden die Synchronisierungseinstellungen (wie z. B. das Intervall und der Dateiname) von einem Rechner auf den anderen übertragen,
* wodurch Ihre Systeme synchron bleiben, ohne dass Sie jeden einzelnen manuell konfigurieren müssen.

## Bei der Synchronisierung verwendete Dateien
* **Datei für die regelmäßige Speicherung** – ein `.sd.zip`-Archiv Ihrer Desktop-Konfiguration, das regelmäßig aktualisiert wird.
* **SaveDesktop.json** – eine kleine Hilfsdatei, in der der Dateiname des Archivs und das Speicherintervall gespeichert sind; sie wird bei der Einrichtung der Synchronisierung verwendet.

{% include footer.html %}