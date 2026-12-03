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
- En una orden, un diccionario suma las cantidades repetidas por ID: consulta y suma promedio O(1), y el recorrido total es O(n) por líneas recibidas. Evita buscar cada repetición dentro de otra lista.
- Para agregar repuestos a una orden, se arma un diccionario código→repuesto. Construirlo cuesta O(n) y buscar cada código cuesta O(1) promedio; una búsqueda secuencial en lista costaría O(n).
- SQLite conserva los datos aunque se cierre el programa y permite consultas sin cargar todo en memoria. Sus índices B-tree ayudan con búsquedas por código, nombre, compatibilidad, stock, placa y orden; las búsquedas indexadas suelen costar O(log n), además del costo de leer resultados.
- Las tablas de la interfaz muestran 50 filas con `LIMIT` y `OFFSET`, así que se dibujan O(50) filas por página. En páginas muy lejanas el desplazamiento puede tardar más; paginación por cursor sería una mejora futura si el taller crece mucho.
- La cola FIFO de órdenes abiertas es un `deque`: agregar al final y consultar/sacar la primera cuesta O(1); quitar una orden elegida por ID cuesta O(n). Se reconstruye desde SQLite al iniciar.
- La pila de deshacer usa una lista: agregar y quitar la última operación cuesta O(1). Solo permite deshacer el último repuesto agregado al formulario de orden actual.

## Base de datos y crecimiento

Las tablas nuevas declaran restricciones `CHECK` para estados de orden y referencias entre el tipo de detalle y su repuesto o servicio. SQLite no agrega esos `CHECK` a tablas que ya existían: `CREATE TABLE IF NOT EXISTS` conserva su definición anterior. Para aplicarlos a una base antigua, primero haga una copia de seguridad y migre/reconstruya las tablas validando los datos; como alternativa para una instalación nueva, cierre el programa y renombre la base local para que se cree otra vacía. Renombrarla conserva la copia antigua, pero los registros de esa copia no aparecerán en la base nueva.

La aplicación está pensada para un taller pequeño y una sola instancia escribiendo a la vez. SQLite admite un escritor a la vez; si varias personas necesitan registrar órdenes desde equipos distintos, conviene pasar a un servidor de base de datos. También serían mejoras futuras cuentas y permisos, copias de seguridad automáticas y guardar el dinero como enteros en centavos en vez de `REAL`.

La base `inventario.db` es local y está excluida de Git; no se comparte al subir el código.

## Preguntas para la sustentación

1. **¿Por qué usar SQLite y no guardar los datos solo en memoria?** SQLite conserva los datos al cerrar la aplicación y permite consultarlos con SQL.
2. **¿Por qué usar un diccionario en vez de recorrer una lista para buscar el código?** El diccionario encuentra el código en tiempo promedio O(1); recorrer una lista puede necesitar O(n).
3. **¿Qué hace la cola?** Mantiene el orden FIFO de las órdenes abiertas para indicar cuál atender primero.
4. **¿Qué pasa al cancelar?** Solo se cancela una orden abierta; la transacción devuelve los repuestos y marca la orden como cancelada.
5. **¿Qué pasa si falla una operación de base de datos?** Se revierte la transacción para no dejar cambios parciales ni una transacción abierta.
6. **¿Para qué sirven los índices?** Aceleran consultas comunes, a cambio de ocupar espacio y actualizarse al cambiar datos.
7. **¿Por qué hay páginas de 50 filas?** Mantiene la interfaz manejable sin dibujar todo el inventario al mismo tiempo.
8. **¿Qué significa compatibilidad?** Es una nota de texto para orientar qué vehículos pueden usar el repuesto; no es un catálogo automático de vehículos.
9. **¿Qué hacen los datos sintéticos?** Crean repuestos ficticios repetibles con semilla 42 y proporciones definidas de stock.
10. **¿Qué limita el sistema actualmente?** Es para un taller pequeño en un computador; no ofrece usuarios, facturación ni escritura multiusuario en red.
