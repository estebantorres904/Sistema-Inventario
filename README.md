# Sistema de inventario para taller mecánico

Aplicación de escritorio sencilla para organizar repuestos, servicios y órdenes de reparación.

## Funciones

- Registrar repuestos con código, precio, stock y una nota de compatibilidad, por ejemplo: Toyota Corolla 2018.
- Buscar por nombre, código o el comienzo de la nota de compatibilidad.
- Ver el inventario en páginas de 50 repuestos.
- Guardar servicios y mano de obra con su precio.
- Crear órdenes con los datos del cliente y vehículo, y agregar repuestos por código.
- El stock se descuenta al crear la orden. Si se cancela mientras está abierta, los repuestos vuelven al inventario.
- Consultar, cerrar o cancelar órdenes. La lista también muestra 50 órdenes por página.

La base SQLite se crea automáticamente. Si ya existían productos, la actualización agrega los índices necesarios y conserva sus registros.

## Ejecutar

En una terminal abierta en esta carpeta, ejecuta:

    py -m pip install -r requirements.txt
    py main.py

Para generar repuestos de muestra:

    py -m scripts.generar_datos_sinteticos

## Recorrido sugerido

1. Agrega servicios y mano de obra desde Servicios.
2. Registra repuestos y anota su compatibilidad en texto.
3. Crea una orden con el cliente, vehículo, placa, diagnóstico y repuestos.
4. En Ver órdenes, consulta el detalle. Cerrar conserva el descuento; cancelar una orden abierta devuelve los repuestos.
5. Usa Anterior y Siguiente para navegar por los registros.

## Estructuras

- SQLite guarda los registros y usa índices para búsquedas comunes.
- LIMIT y OFFSET permiten mostrar grupos de 50 filas.
- Las listas paralelas se usan para construir las gráficas.
