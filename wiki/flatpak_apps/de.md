# Flatpak-Apps speichern, importieren und synchronisieren

Save Desktop ermöglicht es Ihnen, Flatpak-Anwendungen zusammen mit ihren Benutzerdaten sowie Symbolen, Designs, Einstellungen und Erweiterungen zu speichern, zu importieren und zu synchronisieren.

## Wo finde ich das?

Die Optionen für Flatpak befinden sich im Dialogfeld **Konfigurationselemente auswählen**.
Sie können es über das Kopfmenü (drei Punkte in der Titelleiste des Fensters) öffnen.

## Verfügbare Optionen

### Liste der installierten Flatpak-Apps

Speichert und stellt die Liste der installierten Flatpak-Anwendungen wieder her.

### Benutzerdaten installierter Flatpak-Anwendungen

Ermöglicht es Ihnen, Benutzerdaten ausgewählter Flatpak-Anwendungen einzubeziehen.
Klicken Sie auf die Schaltfläche **„>“**, um auszuwählen, für welche Anwendungen Daten gespeichert werden sollen.

### Installierte Flatpak-Anwendungen und Daten beibehalten (standardmäßig aktiviert)

Wenn diese Option aktiviert ist, **entfernt „Desktop speichern“ KEINE Flatpak-Anwendungen oder deren Daten, die nicht im Archiv enthalten sind**.

Wenn diese Option deaktiviert ist, entfernt „Save Desktop“ **alle installierten Flatpak-Apps, die nicht im importierten Archiv aufgeführt sind – einschließlich ihrer Benutzerdaten**.

⚠️ **Warnung:**
Deaktivieren Sie diese Option nur, wenn Sie bewusst möchten, dass Ihr System exakt mit dem importierten Archiv übereinstimmt. Entfernte Anwendungen und ihre Daten **können nicht wiederhergestellt werden**.

## Wie funktioniert der Import?

Nachdem Sie ein Archiv oder einen Ordner ausgewählt haben, werden Sie gefragt, welche Konfigurationselemente importiert werden sollen.
Klicken Sie auf **Übernehmen**, um den Importvorgang zu starten.

Importreihenfolge:

1. Desktop-Konfiguration (Symbole, Designs, Schriftarten, Erweiterungen, Einstellungen usw.)
2. Flatpak-Anwendungen und deren Benutzerdaten (nach der nächsten Anmeldung)

Die Installation und Deinstallation von Flatpak-Anwendungen beginnt **nach der erneuten Anmeldung am System**.

### Synchronisationsmodus

Im Synchronisationsmodus werden Flatpak-Anwendungen **unmittelbar nach Abschluss der Synchronisation** verarbeitet (kein erneutes Anmelden erforderlich).

## Wichtiger Hinweis

Wenn die Option **„Installierte Flatpak-Anwendungen und Daten beibehalten“** deaktiviert ist und Sie Flatpak-Anwendungen installiert haben, die nicht im importierten Archiv enthalten sind, werden diese **zusammen mit ihren Benutzerdaten dauerhaft entfernt**.

{% include footer.html %}