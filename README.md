# Sistema de inventario para taller mecánico

Aplicación de escritorio para organizar repuestos, servicios y órdenes de reparación de un taller.

## Funciones

- Registrar y editar repuestos con código, precio, existencias y vehículos compatibles.
- Buscar por nombre o código de repuesto.
- Consultar existencias bajas, valor total y gráficas.
- Mantener un catálogo de servicios y mano de obra con sus precios.
- Crear órdenes con cliente, teléfono, vehículo, placa, diagnóstico, repuestos y servicios.
- Consultar el detalle y el valor de las órdenes.
- Cerrar una orden: se valida el stock disponible y se descuentan sus repuestos del inventario.
- Generar repuestos de prueba de mecánica automotriz.

La base SQLite se crea automáticamente. Si ya existía una tabla de productos, se agregan las nuevas columnas conservando sus registros.

## Carpetas

- front/: ventana de escritorio y formularios.
- app/: base SQLite, inventario, órdenes y reportes.
- scripts/: generador de repuestos de prueba.
- inventario.db: base local; se excluye de Git.

## Ejecutar

En una terminal abierta en esta carpeta, ejecuta py -m pip install -r requirements.txt y luego py main.py.

Para generar datos desde la terminal, ejecuta py -m scripts.generar_datos_sinteticos.

Los datos de prueba incluyen filtros, pastillas, bujías, aceites y otros repuestos. Se usa la semilla 42.

## Recorrido sugerido

1. Abre Servicios y agrega mano de obra, como cambio de aceite o revisión de frenos.
2. Registra repuestos con su código y compatibilidad.
3. Pulsa Nueva orden, completa los datos del cliente y vehículo, agrega repuestos y selecciona servicios.
4. En Ver órdenes, consulta el detalle y cierra la orden. El cierre descuenta los repuestos.
5. Explica el flujo de la interfaz (front) a las funciones (app) y SQLite.

## Estructuras de datos

- Listas paralelas para nombres, precios y existencias.
- Diccionario para buscar nombres en tiempo promedio O(1).
- Listas para filtrar productos con stock bajo y resumir órdenes.
- SQLite para persistir repuestos, servicios, órdenes y sus detalles.
