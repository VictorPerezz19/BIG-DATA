# Práctica 04 — VM Linux con control de costes

**Alumno:** Víctor Pérez / Alumno17
**Fecha:** 22/09/2026

---

## Sección 3 — Estimar el coste antes de desplegar

He utilizado la calculadora de precios de Azure para estimar los costes de la máquina virtual (Standard_B2s), el disco (Standard SSD 32 GiB) y la IP Pública.

### Cálculos de los tres escenarios (72 horas máximo):
*Nota: Coste 72 h = Coste mensual × 72 / 730*

| Escenario | Horas de cómputo | Coste cómputo | Coste disco (72 h) | Coste IP (72 h) | Total estimado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| A. VM encendida todo el laboratorio | 72 | 3,30 US$ | 0,25 US$ | 0,36 US$ | 3,91 US$ |
| B. VM con apagado automático nocturno (≈ 12 h/día) | 36 | 1,65 US$ | 0,25 US$ | 0,36 US$ | 2,26 US$ |
| C. VM encendida solo 8 h en total | 8 | 0,37 US$ | 0,25 US$ | 0,36 US$ | 0,98 US$ |

> 📸 **CAPTURA 1:** Haz una captura de pantalla de la estimación guardada o exportada en el Pricing Calculator.
> ![Estimación de costes](img/captura-1a-estimacion-vm.png)
> ![Estimación de costes](img/captura-1b-estimacion-disco.png)
> ![Estimación de costes](img/captura-1c-estimacion-ip.png)

   **Estimación de costes totales del mes 72h**

> ![Estimación de costes totales del mes 72h](img/captura-1d-estimacion-total.png)

---

## Sección 4 — Crear el Resource Group etiquetado

Se ha creado el Resource Group `rg-practica04-vm-alumno17` en la región `Spain Center` con las etiquetas solicitadas.

> 📸 **CAPTURA 2:** Haz una captura de pantalla en el portal de Azure mostrando tu Resource Group recién creado donde se vean claramente las etiquetas (Tags) aplicadas.
> ![Resource Group y Tags](img/captura-2-rg-etiquetas.png)

---

## Sección 5 — Crear un Budget específico para el laboratorio

Se ha configurado un Budget a nivel de Resource Group basado en el importe del Escenario B.

* **Importe del Budget configurado:** 3 USD

> 📸 **CAPTURA 3:** Haz una captura de pantalla de la configuración final de tu Budget donde se vean las condiciones de alerta (50%, 80%, 100% Actual y 100% Forecasted).
> ![Configuración del Budget](img/captura-3-budget-alertas.png)

**Predicción para el Día 2:**
Sí, la alerta Forecasted (Previsión) probablemente será la primera en activarse. Al principio, Azure calculará la previsión de gasto asumiendo que la máquina estará encendida las 24 horas del día. Hasta que el sistema no empiece a registrar los apagados automáticos nocturnos, la previsión superará rápidamente el límite de 3 USD.

---

## Sección 6 — Desplegar la máquina virtual

### Paso 7. Revisar y crear
| Dato | Valor |
| :--- | :--- |
| Precio por hora mostrado por el portal | 0,0122 USD/hr |
| Precio por hora según tu estimación | 0,045 USD/hr (Estimación original B2s) |
| Fecha y hora de creación | 22/09/2026, 20:28 |

> 📸 **CAPTURA 4:** Haz una captura de pantalla de la pestaña "Review + create" antes de darle a crear, donde se vea el precio por hora y la validación superada.
> ![Review and Create VM](img/captura-4-vm-review-create.png)

---

## Sección 7 — Verificar el etiquetado de todos los recursos

| Recurso | Tipo | ¿Tiene los 5 Tags? | ¿Genera coste? | 
| ----- | ----- | ----- | ----- | 
| vm-practica04-alumno17 | Virtual machine | Sí | Sí | 
| vm-practica04-alumno17_OsDisk_1_c47d... | Disk | Sí | Sí | 
| vm-practica04-alumno17-ip | Public IP address | Sí | Sí | 
| vm-practica04-alumno17302 | Network interface | Sí | No | 
| vm-practica04-alumno17-nsg | Network security group | Sí | No | 
| vnet-spaincentral-1 | Virtual network | Sí | No |

> 📸 **CAPTURA 5:** ![alt text](img/captura-5-recursos-etiquetados.png)
> 

---

## Sección 8 — Primera revisión en Cost Analysis (Día 2)

**Paso 2. Coste por recurso:**

| Recurso | Coste acumulado | 
| ----- | ----- | 
| Máquina virtual | 0.00 € | 
| Disco | 0.03 € | 
| IP pública | 0.04 € | 
| Otros | 0.00 € | 
| **Total (Actual Cost)** | **0.07 €** | 

> 📸 **CAPTURA 6:** ![alt text](img/captura-6-cost-analysis-dia2.png)

**Paso 6. Consultar la previsión:**

| Dato | Valor | 
| ----- | ----- | 
| Actual Cost | 0.07 € | 
| Forecasted Cost (fin de mes) | -- | 
| Budget del laboratorio | 3.00 € | 
| ¿Actual supera el Budget? | No | 
| ¿Forecast supera el Budget? | No | 

**Paso 7. Revisar las alertas:**

| Alerta | ¿Se ha activado? | Fecha y hora | 
| ----- | ----- | ----- | 
| Actual 50 % | No | N/A | 
| Actual 80 % | No | N/A | 
| Actual 100 % | No | N/A | 
| Forecasted 100 % | No | N/A | 

*¿Se cumplió la predicción que hiciste en la Sección 5?*
No se ha podido cumplir ni comprobar todavía. Al ser el Día 2 y tener la máquina poco tiempo de vida, el sistema de Azure aún está recopilando datos y no ha podido calcular la previsión a fin de mes (el Forecast muestra "--"). Además, el coste real actual (0,07 €) es tan bajo que no ha llegado ni al 50% de los 3,00 € del Budget, por lo que las alertas siguen inactivas.

---

## Sección 9 — Experimento: apagar no es lo mismo que desasignar (Día 3)

> 📸 **CAPTURA 7:** ![alt text](img/captura-7a-vm-deallocated.png)
![alt text](img/captura-7b-cost-analysis-dia3.png)

**Efecto al día siguiente (Costes diarios por medidor):**

| Medidor | Coste Día 1 (21 Sep) | Coste Día 2 (22 Sep) | Coste Día 3 (23 Sep) | 
| ----- | ----- | ----- | ----- | 
| Cómputo B2s | 0.00 € | 0.00 € | 0.00 € | 
| Disco Standard SSD | 0.02 € | 0.06 € | 0.02 € | 
| IP pública | 0.03 € | 0.10 € | 0.01 € | 

*El medidor de cómputo se muestra a 0.00 € todos los días porque la capa elegida entra dentro de la cuota gratuita para estudiantes "B2ats v2 - Free".*

**Respuestas:**

1. ¿Qué medidor baja cuando la VM está desasignada?
   El medidor de cómputo (Virtual Machines). Al pasar a estado "deallocated", Azure libera el hardware físico en el centro de datos y deja de contabilizar el uso de CPU y RAM.

2. ¿Qué medidores siguen generando coste?
   El almacenamiento (el disco gestionado, que en mi caso es E4 LRS) y la red (la dirección IP pública estática). Aunque la máquina esté desasignada, estos recursos siguen reservados y ocupando espacio.

3. Si un compañero deja 20 VMs apagadas desde el sistema operativo durante un fin de semana, ¿qué está pagando DataNova?
   Estará pagando el coste completo de cómputo de las 20 máquinas, además de sus discos e IPs. Al apagar desde el SO, la máquina queda en estado "Stopped" pero el hardware físico sigue reservado en el servidor de Azure, por lo que se factura igual que si estuviera encendida.

4. ¿Qué acción garantizaría que ningún medidor siga cobrando?
   Eliminar permanentemente el Grupo de Recursos completo.

---

## Sección 10 — Comparar estimación y coste real

| Concepto | Estimado (Escenario B) | Real (Cost Analysis) | Diferencia |
| :--- | :--- | :--- | :--- |
| Cómputo | 1,65 US$ | 0,00 € | - 1,65 US$ (Ahorro 100%) |
| Disco | 0,25 US$ | 0,10 € | - 0,15 US$ aprox. |
| IP pública | 0,36 US$ | 0,14 € | - 0,22 US$ aprox. |
| **Total** | **2,26 US$** | **0,24 €** | **- 2,02 US$ aprox.** |

**Respuestas:**
1. ¿Qué escenario de la Sección 3 se parece más a lo que realmente ocurrió?
   En cuanto a tiempo de uso de los componentes, se parece más al Escenario B. Sin embargo, en coste económico real no se parece a ninguno, ya que la estimación preveía gasto de CPU y finalmente el cómputo ha sido gratuito por la suscripción de estudiante.

2. ¿Qué componente se desvió más de lo estimado? ¿Por qué?
   El cómputo (Máquina Virtual). Se estimaba pagar unos 1,65 US$, pero el coste real fue 0,00 €. Esto ocurrió porque la capa seleccionada (B2ats v2) entra dentro de los servicios gratuitos de la suscripción "Azure for Students" (medidor B2ats v2 - Free).

3. ¿Algún coste no estaba en tu estimación?
   No, todos los componentes que han generado gasto real en Azure fueron previstos correctamente en la estimación inicial.

4. Si DataNova tuviera que mantener este servidor para 10 analistas durante un mes, 8 horas al día y 22 días, ¿qué coste estimarías con los datos reales que has obtenido?
   - **Coste Disco e IP (24/7):** El disco cuesta aprox. 0,10€ cada 3 días (~1,00€/mes) y la IP 0,14€ cada 3 días (~1,40€/mes). Total fijo por VM = 2,40 €/mes.
   - **Coste de Cómputo:** Si asumimos que DataNova tiene una cuenta corporativa y no el beneficio de estudiante gratuito, usaríamos el coste real que nos dio el portal al crearla serian 2,14 $/mes por VM.
   - **Total estimado para 10 analistas:** (2,40 € fijos + ~2,14 € cómputo) × 10 VMs = **~45,40 € al mes**.

---

## Sección 11 — Limpieza

> 📸 **CAPTURA 8:** ![alt text](img/captura-8-recursos-eliminados.png)

---

## Sección 12 — Informe final

| Elemento | Resultado |
| :--- | :--- |
| Nombre de la práctica | Práctica 04 — VM Linux con control de costes |
| Resource Group | rg-practica04-vm-alumno17 |
| Servicios utilizados | Virtual Machines, Managed Disks, Public IP, Virtual Network, Network Interface, Network Security Group |
| Coste estimado antes de desplegar | 2,26 US$ (Escenario B) |
| Budget disponible | 3,00 € |
| Alertas configuradas | Actual 50%, Actual 80%, Actual 100% y Forecasted 100% |
| Alertas activadas | Ninguna (el gasto final fue demasiado bajo) |
| Coste observado | 0,24 € |
| Recurso con mayor coste | IP pública (0,14 €) seguida del Disco (0,10 €) |
| Recursos eliminados | Sí |
| Observaciones | La capa de cómputo seleccionada estaba bonificada al 100% por la suscripción de estudiante (Azure for Students), lo que demostró que los recursos inactivos como la IP y el disco gestionado son los que realmente consumen el presupuesto si no se elimina el grupo de recursos al terminar. |

---

## Sección 13 — Ejercicio final

1. **¿Qué alertas se habrán activado con umbrales Actual 50 %, 80 %, 100 % y Forecasted 100 %?**
   Solo se habrá activado la alerta del **Forecasted 100 %**. El coste actual en el día 10 (22 €) representa un 44 % del presupuesto de 50 €, por lo que no llega a disparar el primer umbral de Actual 50 %. Sin embargo, la previsión (68 €) supera holgadamente el 100 % del presupuesto, haciendo saltar la alerta predictiva.

2. **¿Por qué el Forecasted Cost es tan superior al Actual Cost?**
   Porque el *Actual Cost* refleja únicamente el gasto acumulado hasta el día 10 del mes, mientras que el *Forecasted Cost* es una proyección matemática de la factura final a final de mes, asumiendo que los recursos (incluidas esas 3 VMs mal apagadas) seguirán encendidos las 24 horas y consumiendo al mismo ritmo el resto de los días.

3. **¿Qué parte del gasto de las 3 VMs detenidas se podría eliminar sin borrarlas?**
   Se puede eliminar completamente el gasto de **cómputo (hardware)** si, en lugar de dejarlas apagadas desde el sistema operativo (estado "Stopped"), se detienen desde el portal de Azure o mediante CLI para que pasen al estado **"Stopped (deallocated)"**, liberando así la CPU y la RAM en los servidores físicos.

4. **Ordena estas acciones de mayor a menor impacto en el ahorro inmediato:**
   1. Desasignar las 3 VMs detenidas. *(Impacto más alto: detiene inmediatamente el cobro de cómputo inútil del 60% de tu infraestructura)*.
   2. Configurar apagado automático en las 5 VMs. *(Ahorra hasta un 50-60% del coste diario de cómputo al evitar que queden encendidas por la noche)*.
   3. Cambiar los discos de Premium SSD a Standard SSD. *(Ahorro fijo mensual moderado al bajar la categoría de almacenamiento)*.
   4. Eliminar las IP públicas que no se usan. *(Ahorro mínimo, el coste de las IPs es de pocos céntimos al día)*.
   5. Añadir Tags a todos los recursos. *(No genera ahorro directo económico)*.

5. **¿Cuál de las acciones anteriores no ahorra dinero pero es imprescindible para analizarlo?**
   **Añadir Tags a todos los recursos**. Aplicar etiquetas no reduce la factura por sí mismo, pero es el pilar fundamental del *Cost Analysis* para poder agrupar, filtrar y descubrir de dónde viene exactamente el gasto y tomar decisiones.