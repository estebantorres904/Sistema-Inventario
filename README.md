# Sistema de inventario

El programa permite registrar productos, consultar existencias, actualizar o eliminar productos, buscar por nombre, calcular el valor del inventario y ver gráficas.

## Carpetas

- `front/`: ventana del programa y controles para escribir y ver productos.
- `app/`: funciones para guardar y consultar productos, cálculos, búsqueda y datos de prueba.
- `scripts/`: crear la base de datos y generar productos de prueba desde la terminal.
- `inventario.db`: base SQLite local. Se crea automáticamente y no se sube a Git.

El recorrido es: ventana (`front`) → funciones (`app`) → SQLite (`app/productos.py` y `app/database.py`). La opción de gráficas usa Matplotlib. SQLite viene con Python, por eso no hace falta instalar un servidor ni configurar contraseñas.

## Ejecutar

En una terminal abierta en esta carpeta:

```powershell
py -m pip install -r requirements.txt
py -m scripts.crear_tablas
py main.py
```

También puedes generar un lote de prueba desde la terminal:

```powershell
py -m scripts.generar_datos_sinteticos
```

O usa el botón **Generar datos** en la ventana. El generador usa la semilla 42. Si se parte de una base vacía, genera el mismo lote. Alrededor de 10% de los productos quedan con stock de 0 a 4; 70% con 5 a 60; y 20% con 61 a 150.

## Estructuras que usa el programa

- Tres listas paralelas: nombres, precios y unidades. La posición de un producto es igual en las tres listas.
- Un diccionario que guarda las posiciones por nombre. La búsqueda exacta es O(1) en promedio.
- Los reportes recorren las listas para encontrar stock crítico y calcular el valor total; ese recorrido es O(n).
- La base de datos SQLite conserva productos después de cerrar la ventana.

## Git

El repositorio local se inicializa en esta carpeta. `.gitignore` excluye la base, archivos temporales y entornos virtuales. Para guardar los cambios como un commit, revisa primero `git status`; luego puedes ejecutar:

```powershell
git add .
git commit -m "Entrega final sistema de inventario"
```

## Sustentación

Muestra la ventana, registra y busca un producto, cambia su stock, revisa el reporte y el valor total, y abre las gráficas. Después explica el flujo entre `front`, `app` y SQLite, y enseña las listas y el diccionario. Practiquen el recorrido todos los integrantes para poder responder preguntas de cualquier parte.
