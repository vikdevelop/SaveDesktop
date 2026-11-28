# Sincronización entre equipos en la red

Además de guardar la configuración e importarla, Guardar Escritorio además le concede sincronizarlo entre equipos en su red utilizando una carpeta de nube compartida o una carpeta compartida de Sincronización.

## Configuración en el primer equipo
1. Abra la página **Sync** en la app Save Desktop.
2. Pulse **"Configurar el archivo sync."**
3. Aparecerá un asistente de configuración rápido:
   * Si utilizas GNOME, Cinnamon, Budgie o una versión anterior de COSMIC, se utiliza el método de **Cuentas en línea de GNOME**.
   * Para KDE Plasma u otros entornos de escritorio, cambia a **Rclone** (solo tendrás que copiar un comando y pegarlo en la terminal).
   * Como alternativa, puede usar **Syncthing** haciendo clic en **“Usar la carpeta de Syncthing en su lugar”** y seleccionando una carpeta sincronizada.
4. Tras finalizar el asistente, se abrirá el cuadro de diálogo **“Configurar el archivo de sincronización”**:
   * Se empezará a generar un **archivo de guardado periódico** (el archivo de configuración de tu escritorio) dentro de la carpeta seleccionada.
   * Opcionalmente, puede cambiar el intervalo o el nombre del archivo utilizando el botón **“Cambiar”**.
5. Pulse **“Aplicar”**:
   * En la misma carpeta se crea un segundo archivo, `SaveDesktop.json`, que contiene el nombre del archivo de sincronización y el intervalo de guardado.
   * Se le pedirá que **cierre la sesión** para que la sincronización se active por completo.

## Conectarse Desde otro Equipo
1. En el otro equipo, vuelve a la página **Sync**.
2. Pulse **“Conectar al almacén de nube.”**
3. Aparecerá el mismo asistente – elija su carpeta sincronizada por medio de GNOME OA, Rclone, o Syncthing.
4. Tras el asistente:
   * Se abre el diálogo **“Conectar al almacén de la nube”**.
   * Seleccione el **intervalo de sincronía** y habilite o inhabilite **Sincronización bidireccional**.
5. Pulse **“Aplicar”**:
   * Se le solicitará que **cierre la sesión**, o (si utiliza sync manual) informado que puede sincronizar desde el menú de cabecera de la app.
   * Tras volver a iniciar sesión, Save Desktop se conecta a la carpeta compartida y sincroniza su configuración automáticamente, con una notificación en el inicio y al final.

### Sincronización Bidireccional
Si la **Sincronización Bidireccional** está habilitada en ambos equipos:
* Save Desktop copia los ajustes de sync (tales como intervalo y nombre de archivo) desde una máquina a la otra,
* Esto mantiene sus sistemas en sincronía sin necesidad de configurar cada uno manualmente.

## Archivos utilizados en la sincronización
* **Archivo de guardado periódico** – un archivador `.sd.zip` en su configuración de escritorio, actualizado regularmente.
* **SaveDesktop.json** – un archivo pequeño de ayudante que almacena el nombre de archivo del archivador y guarda intervalo, utilizando durante la configuración de sincronía.

{% include footer.html %}