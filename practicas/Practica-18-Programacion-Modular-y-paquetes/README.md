# Práctica 18: ejemplos de Python

## Autor

Victor Perez

## Estructura

```text
Practica 18/
├── README.md
└── ejemplos/
    ├── ejemplo_1_1_primer_modulo/
    ├── ejemplo_2_1_modulo_saludos/
    ├── ejemplo_2_2_modulo_finanzas/
    ├── ejemplo_2_3_formas_de_importar/
    ├── ejemplo_2_4_modulo_comprehensions/
    ├── ejemplo_3_1_que_pasa_al_importar/
    ├── ejemplo_3_2_objeto_compartido/
    ├── ejemplo_4_1_name_main/
    ├── ejemplo_4_2_clase_con_pruebas/
    ├── ejemplo_5_1_modulos_con_clases/
    ├── ejemplo_5_2_clases_y_funciones/
    ├── ejemplo_6_1_donde_busca_python/
    ├── ejemplo_7_1_primer_paquete/
    ├── ejemplo_7_2_subpaquetes/
    ├── ejemplo_7_3_init_e_imports_relativos/
    ├── ejemplo_8_1_biblioteca_estandar/
    ├── ejemplo_9_1_pipeline_modular/
    └── pedidos_etl/
```

## Requisitos

- Python 3.10 o superior.
- No se necesitan dependencias externas para ejecutar los archivos `main.py`;
  todos usan la biblioteca estándar.
- Jupyter Notebook o JupyterLab es opcional para abrir el notebook del ETL.

## Ejecución

Abre una terminal en la raíz del proyecto y ejecuta el ejemplo deseado:

```powershell
python ejemplos\ejemplo_1_1_primer_modulo\main.py
python ejemplos\ejemplo_7_1_primer_paquete\main.py
python ejemplos\ejemplo_7_2_subpaquetes\main.py
python ejemplos\ejemplo_9_1_pipeline_modular\main.py
python ejemplos\pedidos_etl\main.py
```

También se puede entrar en la carpeta de un ejemplo y ejecutar su programa:

```powershell
cd ejemplos\ejemplo_5_1_modulos_con_clases
python main.py
```

Para abrir el notebook del ETL, si Jupyter está instalado:

```powershell
jupyter notebook ejemplos\pedidos_etl\informe_ventas.ipynb
```
