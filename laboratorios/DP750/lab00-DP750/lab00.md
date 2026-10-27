# Configurar tu entorno de Azure Databricks

Antes de comenzar los laboratorios de este curso, necesitas aprovisionar un espacio de trabajo de Azure Databricks Premium. Este laboratorio de configuración te guía a través de ese proceso utilizando Azure Cloud Shell para que no necesites instalar ninguna herramienta localmente.

Esta configuración debería tomar aproximadamente 15 minutos para completarse.

## Aprovisionar un espacio de trabajo de Azure Databricks Premium

Utilizarás un único script de la CLI de Azure en Cloud Shell para crear un grupo de recursos y un espacio de trabajo de Azure Databricks Premium en una región de Azure seleccionada al azar.

### Tarea 1: Abrir Azure Cloud Shell

1. Inicia sesión en el portal de Azure en [https://portal.azure.com](https://portal.azure.com) utilizando las credenciales que se te han proporcionado.

> ![Portal de inicio de Azure](img/portal-azure-inicio.png)

2. Selecciona el botón de **Cloud Shell** (`>_`) en la barra de herramientas en la parte superior del portal. Si se te solicita, selecciona **Bash** como el tipo de shell.

> **Nota:** Si el botón de Cloud Shell no es visible, tu ventana del navegador puede ser demasiado estrecha. Intenta expandir la ventana o navega directamente a [https://shell.azure.com](https://shell.azure.com) para abrir Cloud Shell en una pestaña completa del navegador.

> ![Cloud Shell iniciado](img/cloud-shell-iniciado.png)

3. Si es la primera vez que usas Cloud Shell, se te pedirá que configures una cuenta de almacenamiento. Selecciona **No storage account required** (No se requiere cuenta de almacenamiento), elige tu suscripción y selecciona **Apply** (Aplicar).

4. Espera a que aparezca el prompt de Cloud Shell. Se verá algo así:

> `yourname@Azure:~$`

### Tarea 2: Ejecutar el script de aprovisionamiento

1. En Cloud Shell, ejecuta el siguiente comando para descargar y ejecutar el script de configuración:

> `curl -sL https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Instructions/Labs/00-setup.sh | bash`

2. Espera a que termine la implementación. Esto toma aproximadamente 5 minutos.

> **Nota:** La región se elige al azar de una lista de regiones públicas de Azure compatibles. El nombre del espacio de trabajo y el nombre del grupo de recursos son fijos para que puedas encontrarlos fácilmente en laboratorios posteriores.

Error de localizacion:
![Error de región no permitida](img/error-region-no-permitida.png)
Asigne francecentral para que funcione la region
![Grupo de recursos creado en France Central](img/grupo-recursos-creado-francecentral.png)
![Instalación finalizada](img/instalacion-finalizada.png)

### Tarea 3: Abrir el espacio de trabajo de Azure Databricks

1. En el portal de Azure, busca **Azure Databricks** en la barra de búsqueda superior y selecciónalo.

2. Selecciona el espacio de trabajo **adb-dp750** de la lista.

> ![Vista general del workspace de Azure Databricks](img/vista-general-workspace-databricks.png)

3. En la página de información general del espacio de trabajo, selecciona **Launch workspace** (Iniciar espacio de trabajo). La interfaz de usuario de Azure Databricks se abrirá en una nueva pestaña del navegador.

4. Confirma que puedes ver la página de inicio de Azure Databricks. Ahora estás listo para comenzar los laboratorios del curso.

![Página inicial de Azure Databricks](img/inicio-databricks.png)

> **¡Importante!** Mantén anotado el nombre del grupo de recursos `rg-dp750`. Lo necesitarás si deseas limpiar los recursos después del curso.
```eof