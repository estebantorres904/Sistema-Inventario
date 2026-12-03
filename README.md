# Sistema de inventario para taller mecánico

Aplicación de escritorio para un taller pequeño. Permite llevar repuestos, compatibilidades, servicios y órdenes de reparación. No incluye cuentas de usuario, facturación electrónica, uso simultáneo desde varios computadores ni edición o eliminación de órdenes; se pueden cerrar o cancelar.

## Funciones principales

- Registrar repuestos con código, precio, stock y compatibilidad escrita.
- Buscar por código exacto o por el inicio del nombre y la compatibilidad; mostrar inventario por páginas y filtrar stock bajo.
- Registrar servicios y mano de obra, crear órdenes de reparación y descontar repuestos disponibles.
- Consultar, cerrar o cancelar órdenes. Cancelar una orden abierta devuelve el stock.
- Consultar el valor del inventario y ver gráficas de existencias.

## Partes del sistema

```text
Interfaz Tkinter (front/app.py)
          |
          v
Funciones de inventario y taller (app/)
          |
          v
Base local SQLite (inventario.db)

Gráficas: Matplotlib recibe datos del inventario
```

## Requisitos e instalación

Se requiere Python 3.9 o posterior. En Windows, desde esta carpeta:

```powershell
py -m pip install -r requirements.txt
py main.py
```

En macOS o Linux usa `python3 -m pip install -r requirements.txt` y `python3 main.py` (o `python` si ese es el comando instalado). Tkinter viene con Python en Windows; en Linux puede requerir el paquete del sistema `python3-tk`. La base de datos se crea localmente al abrir la aplicación.

Para cargar datos de ejemplo desde una terminal:

```powershell
py -m scripts.generar_datos_sinteticos
```

El generador usa semilla 42 y crea cantidades reproducibles. Para 1000 repuestos: 100 (10%) quedan con stock crítico de 0–4 unidades, 700 (70%) con 5–25 y 200 (20%) con 26–60. Son datos ficticios para demostración.

## Recorrido de demostración (10 minutos)

1. Abrir la aplicación y mostrar los repuestos paginados y la búsqueda por código o compatibilidad.
2. Buscar un código y explicar que una búsqueda como `%` se trata literalmente.
3. Mostrar servicios y registrar uno de mano de obra si hace falta.
4. Crear una orden indicando cliente, vehículo, placa y diagnóstico; agregar un repuesto y un servicio.
5. Mostrar el descuento del stock, la orden abierta y el indicador de siguiente orden por atender.
6. Cancelar la orden y comprobar que el stock vuelve. Probar una segunda cancelación y explicar que se rechaza.
7. Mostrar la gráfica y el valor total del inventario.

## Estructuras y rendimiento

- Los reportes y las gráficas usan listas paralelas de nombres, precios y stock. Se recorren en O(n), con posiciones alineadas; es una forma sencilla de pasar los datos a la gráfica.
- En una orden, un diccionario suma las cantidades repetidas por ID: consulta y suma promedio O(1), y el recorrido total es O(n) por líneas recibidas.
- Para agregar repuestos, se construye un diccionario código→repuesto al abrir la ventana. Construirlo cuesta O(n) y buscar un código cuesta O(1) promedio. Si no aparece, se vuelve a cargar desde SQLite para recoger repuestos agregados mientras la ventana estaba abierta.
- SQLite conserva los datos aunque se cierre el programa. Las consultas SQL por código exacto pueden usar `idx_productos_codigo_busqueda` (plan `SEARCH`, O(log n)). Al armar la orden, el formulario usa el diccionario en memoria; al refrescarlo carga los repuestos desde SQLite.
- La búsqueda principal combina nombre, código y compatibilidad con `OR`; el plan actual muestra `SCAN productos`, por lo que recorre la tabla en O(n). Los prefijos de nombre o compatibilidad por separado recorren sus índices (SCAN), no hacen una búsqueda binaria. Es suficiente para miles de repuestos; si el taller crece, se puede separar la consulta por campos o usar una estrategia de búsqueda distinta.
- El índice de stock sí se usa para filtrar repuestos críticos; el índice de fecha ayuda a reconstruir la cola FIFO y el de detalle ayuda a consultar líneas de órdenes. Los índices de nombre y compatibilidad se recorren completos en estas búsquedas. Los índices de placa y cliente no se usan en las consultas actuales, así que no se cuentan como una mejora actual.
- Las tablas de la interfaz muestran 50 filas con `LIMIT` y `OFFSET`, así que se dibujan O(50) filas por página. En páginas muy lejanas el desplazamiento puede tardar más; paginación por cursor sería una mejora futura si el taller crece mucho.
- La cola FIFO de órdenes abiertas es un `deque`: agregar al final y consultar/sacar la primera cuesta O(1); quitar una orden elegida por ID cuesta O(n). Se reconstruye desde SQLite al iniciar.
- La pila de deshacer usa una lista: agregar y quitar la última operación cuesta O(1). Solo permite deshacer el último repuesto agregado al formulario de orden actual.

## Base de datos y crecimiento

Las tablas nuevas declaran restricciones `CHECK` para estados de orden y referencias entre el tipo de detalle y su repuesto o servicio. La `inventario.db` existente puede haberse creado antes de esas restricciones; SQLite no agrega los `CHECK` a tablas ya creadas. Para verlos activos en la demostración, cierre la aplicación, renombre `inventario.db` a `inventario_viejo.db`, abra la aplicación para que cree una base nueva y genere los repuestos con el botón o con el script. La base vieja queda como respaldo y sus datos no aparecerán en la nueva.

La aplicación está pensada para un taller pequeño y una sola instancia escribiendo a la vez. SQLite admite un escritor a la vez; si varias personas necesitan registrar órdenes desde equipos distintos, conviene pasar a un servidor de base de datos. También serían mejoras futuras cuentas y permisos, copias de seguridad automáticas y guardar el dinero como enteros en centavos en vez de `REAL`.

La base `inventario.db` es local y está excluida de Git; no se comparte al subir el código.

## Preguntas para la sustentación

1. **¿Por qué usar SQLite y no guardar los datos solo en memoria?** SQLite conserva los datos al cerrar la aplicación y permite consultarlos con SQL.
2. **¿Por qué usar un diccionario en vez de recorrer una lista para buscar el código?** El diccionario encuentra el código en tiempo promedio O(1); recorrer una lista puede necesitar O(n).
3. **¿Qué hace la cola?** Mantiene el orden FIFO de las órdenes abiertas para indicar cuál atender primero.
4. **¿Qué pasa al cancelar?** Solo se cancela una orden abierta; la transacción devuelve los repuestos y marca la orden como cancelada.
5. **¿Qué pasa si falla una operación de base de datos?** Se revierte la transacción para no dejar cambios parciales ni una transacción abierta.
6. **¿Para qué sirven los índices aquí?** El código exacto y el stock crítico sí usan índices; la búsqueda combinada por nombre, código y compatibilidad recorre la tabla. Los índices de placa y cliente no se usan actualmente.
7. **¿Por qué un diccionario si SQLite ya busca por código con índice?** SQLite también busca en O(log n), pero el diccionario evita una consulta por cada repuesto agregado a la orden y permite aplicar una tabla hash. Cuesta O(n) construirlo cada vez que se abre la ventana de nueva orden.
8. **¿Por qué hay páginas de 50 filas?** Mantiene la interfaz manejable sin dibujar todo el inventario al mismo tiempo.
9. **¿Qué significa compatibilidad?** Es una nota de texto para orientar qué vehículos pueden usar el repuesto; no es un catálogo automático de vehículos.
10. **¿Qué hacen los datos sintéticos?** Crean repuestos ficticios repetibles con semilla 42 y proporciones definidas de stock.
11. **¿Qué limita el sistema actualmente?** Es para un taller pequeño en un computador; no ofrece usuarios, facturación ni escritura multiusuario en red.
