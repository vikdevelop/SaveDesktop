# Guardando, importando, y sincronizando las apps de Flatpak

Save Desktop le concede guardar, importar, y sincronizar aplicaciones de Flatpak junto con sus datos de usuario, en adición a iconos, temas, ajustes, y extensiones.

## ¿Cuándo puedo encontrar esto?

Las opciones relacionadas con Flatpak son situadas en el diálogo **Guardar elementos de configuración**.
Puede abrirlo desde la cabecera del menú (tres puntos en la barra de título de la ventana).

## Opciones disponibles

### Listado de aplicaciones Flatpak instaladas

Guarda y restaura la lista de aplicaciones Flatpak instaladas.

### Datos de usuario de las aplicaciones Flatpak instaladas

Permite incluir los datos de usuario de las aplicaciones Flatpak seleccionadas.
Pulse en el botón **">"** para elegir qué aplicaciones conservarán sus datos.

### Conservar aplicaciones y datos Flatpak instalados (activado por defecto)

Cuando está habilitado, la opción Save Desktop **NO desinstala las aplicaciones Flatpak ni sus datos que no estén presentes en el archivador**.

Cuando está inhabilitado, Save Desktop **desinstala todas las aplicaciones Flatpak instaladas que no aparezcan en el archivo importado, incluidos sus datos de usuario**.

⚠️ **Advertencia:**
Inhabilita esta opción solo si deseas que tu sistema coincida exactamente con el archivo importado. Las aplicaciones desinstalada y sus datos **no se pueden recuperar**.

¿Cómo funciona la importación?

Tras seleccionar un archivo o carpeta, se le preguntará qué elementos de configuración desea importar.
Pulse en **Aplicar** para iniciar el proceso de importación.

Ordenación al importar:

1. Configuración del escritorio (iconos, temas, fuentes, extensiones, ajustes, etc.)
2. Aplicaciones Flatpak y sus datos de usuario (tras el siguiente inicio de sesión)

La instalación y desinstalación de Flatpak se inicia **después de volver a iniciar sesión en el sistema**.

### Modo sincronización

En el modo de sincronización, las aplicaciones de Flatpak son procesadas **inmediatamente tras finalizar la sincronización** (no requiere relog).

## Nota importante

Si **Mantener apps y datos de Flatpak instaladas** está deshabilitado y tiene aplicaciones Flatpak instaladas que no estén incluidas en el archivador importado, será **permanentemente eliminadas junto con sus datos de usuario**.

{% include footer.html %}