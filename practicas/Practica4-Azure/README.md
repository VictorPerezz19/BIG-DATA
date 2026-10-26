# Laboratorio Azure: VM Linux con control de costes
[](https://github.com/VictorPerezz19/Practica4-Azure/blob/main/README.md#laboratorio-azure-vm-linux-con-control-de-costes)

**Autor:** Víctor Pérez

## Entorno de Desarrollo
[](https://github.com/VictorPerezz19/Practica4-Azure/blob/main/README.md#entorno-de-desarrollo)

- **Proveedor cloud:** Microsoft Azure
- **Suscripción:** Azure for Students
- **Portal de gestión:** Azure Portal
- **Máquina virtual:** Linux con tamaño `B2ats v2`
- **Región:** `Spain Central`
- **Herramientas utilizadas:** Azure Pricing Calculator, Cost Analysis y SSH

## Instrucciones para reproducir el trabajo
[](https://github.com/VictorPerezz19/Practica4-Azure/blob/main/README.md#instrucciones-para-reproducir-el-trabajo)

Para preparar el entorno y realizar la práctica, sigue estos pasos desde Azure Portal:

1. **Estimación inicial:** Calcula el coste de la máquina virtual, el disco gestionado y la IP pública para los escenarios de uso indicados.
2. **Resource Group:** Crea el grupo de recursos `rg-practica04-vm-alumno17` en la región `Spain Central` y aplica las etiquetas solicitadas.
3. **Budget:** Configura un presupuesto de `3 USD` para el laboratorio con alertas al 50%, 80%, 100% del coste real y 100% del coste previsto.
4. **Máquina virtual:** Despliega una VM Linux con tamaño `B2ats v2`, disco Standard SSD e IP pública.
5. **Etiquetado:** Comprueba que la máquina virtual, el disco, la IP pública, la interfaz de red, el grupo de seguridad y la red virtual tienen las etiquetas requeridas.
6. **Análisis de costes:** Consulta Cost Analysis durante los días siguientes y compara el coste real con la estimación inicial.
7. **Desasignación:** Compara una VM apagada desde el sistema operativo con una VM en estado `Stopped (deallocated)` para comprobar qué recursos siguen generando costes.
8. **Limpieza:** Elimina el grupo de recursos completo al finalizar la práctica para evitar costes posteriores.

## Temas cubiertos
[](https://github.com/VictorPerezz19/Practica4-Azure/blob/main/README.md#temas-cubiertos)

1. **Estimación de costes:** Uso de Azure Pricing Calculator para comparar tres escenarios de funcionamiento durante 72 horas.
2. **Resource Groups y etiquetas:** Creación de un grupo de recursos y aplicación de tags para identificar y analizar los recursos.
3. **Budgets y alertas:** Configuración de un presupuesto con alertas de coste real y coste previsto.
4. **Máquinas virtuales Linux:** Despliegue y revisión de una VM Linux con disco gestionado, IP pública y recursos de red.
5. **Cost Analysis:** Consulta del coste acumulado, desglose por recurso y previsión mensual.
6. **Apagar y desasignar:** Diferencias entre detener una VM desde el sistema operativo y desasignarla desde Azure.
7. **Optimización y limpieza:** Identificación de recursos que siguen generando costes y eliminación final del grupo de recursos.

## Estructura del repositorio
[](https://github.com/VictorPerezz19/Practica4-Azure/blob/main/README.md#estructura-del-repositorio)

De acuerdo con la estructura del proyecto, los archivos están organizados de la siguiente manera:

```
Practica4-Azure/                 <-- Directorio raíz del proyecto
├── img/                         <-- Carpeta con las capturas de Azure
├── ExportedEstimate.xlsx       <-- Estimación de costes exportada
├── practica_04.md              <-- Documentación de la práctica en Markdown
├── practica_04.pdf             <-- Documentación exportada con evidencias
└── README.md                   <-- Este archivo explicativo
```
