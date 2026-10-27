# Lab 00 - Configuración de Azure Databricks

## Autor

- **Nombre:** Víctor Pérez
- **Curso:** DP-750 - Implement Data Engineering Solutions using Azure Databricks
- **Laboratorio:** 00 - Configurar el entorno de Azure Databricks

## Descripción

Este proyecto contiene una guía para aprovisionar un espacio de trabajo de Azure Databricks Premium mediante Azure Cloud Shell. El laboratorio explica cómo ejecutar el script de configuración, resolver el problema de disponibilidad de región y abrir el espacio de trabajo creado.

La duración estimada es de aproximadamente 15 minutos.

## Requisitos

- Una cuenta activa de Azure.
- Permisos suficientes para crear recursos en una suscripción de Azure.
- Acceso al [portal de Azure](https://portal.azure.com).
- Acceso a Azure Cloud Shell con Bash.
- Una suscripción de Azure con cuota disponible para Azure Databricks Premium.

No es necesario instalar Python, Node.js ni la CLI de Azure localmente, porque el laboratorio utiliza Azure Cloud Shell.

## Estructura del proyecto

```text
lab00-DP750/
├── README.md
├── lab00.md
├── lab00.pdf
└── img/
    ├── portal-azure-inicio.png
    ├── cloud-shell-iniciado.png
    ├── error-region-no-permitida.png
    ├── grupo-recursos-creado-francecentral.png
    ├── instalacion-finalizada.png
    ├── vista-general-workspace-databricks.png
    └── inicio-databricks.png
```

- `lab00.md`: guía principal del laboratorio en formato Markdown.
- `lab00.pdf`: versión PDF del laboratorio.
- `img/`: capturas utilizadas en la guía.

## Cómo ejecutar el laboratorio

Este repositorio no contiene una aplicación que se ejecute con un comando local. Para realizar el laboratorio:

1. Abre [`lab00.md`](lab00.md) o [`lab00.pdf`](lab00.pdf).
2. Inicia sesión en el [portal de Azure](https://portal.azure.com).
3. Abre **Cloud Shell** y selecciona **Bash**.
4. Ejecuta el script de aprovisionamiento:

   ```bash
   curl -sL https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Instructions/Labs/00-setup.sh | bash
   ```

5. Espera a que termine la implementación.
6. Si la región seleccionada no está disponible, utiliza `francecentral` siguiendo las indicaciones del documento.
7. En el portal de Azure, abre el espacio de trabajo `adb-dp750`.
8. Selecciona **Launch workspace** para acceder a Azure Databricks.

## Recursos creados

El laboratorio crea o utiliza los siguientes recursos:

- Grupo de recursos: `rg-dp750`
- Espacio de trabajo: `adb-dp750`
- Región alternativa documentada: `francecentral`

## Limpieza de recursos

Cuando termines el curso, elimina el grupo de recursos `rg-dp750` desde el portal de Azure si ya no necesitas los recursos. La eliminación del grupo de recursos también eliminará los recursos contenidos en él.

> Comprueba que no haya otros recursos importantes dentro del grupo antes de eliminarlo.

## Referencias

- [Portal de Azure](https://portal.azure.com)
- [Azure Cloud Shell](https://shell.azure.com)
- [Documentación de Azure Databricks](https://learn.microsoft.com/azure/databricks/)
- [Curso DP-750 en Microsoft Learn](https://learn.microsoft.com/training/courses/dp-750t00)
