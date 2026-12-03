from collections import deque

from app.database import transaccion_segura


def leer_servicios(conexion):
    return conexion.execute(
        "SELECT id, nombre, descripcion, precio FROM servicios ORDER BY nombre"
    ).fetchall()


def guardar_servicio(conexion, nombre, descripcion, precio):
    with transaccion_segura(conexion):
        cursor = conexion.execute(
            "INSERT INTO servicios (nombre, descripcion, precio) VALUES (?, ?, ?)",
            (nombre.strip(), descripcion.strip(), precio),
        )
        identificador = cursor.lastrowid
    return identificador


def crear_cola_ordenes_abiertas(conexion):
    filas = conexion.execute(
        """SELECT id FROM ordenes
        WHERE estado = 'Abierta' ORDER BY fecha, id"""
    ).fetchall()
    return deque(fila[0] for fila in filas)


def quitar_orden_de_cola(cola, orden_id):
    if cola is not None:
        try:
            cola.remove(orden_id)
        except ValueError:
            pass


def contar_ordenes(conexion):
    return conexion.execute("SELECT COUNT(*) FROM ordenes").fetchone()[0]


def leer_ordenes(conexion, limite=50, desplazamiento=0):
    return conexion.execute(
        """SELECT o.id, o.fecha, o.cliente, o.vehiculo, o.placa, o.estado,
            COALESCE((
                SELECT SUM(d.cantidad * d.precio_unitario)
                FROM detalle_orden d WHERE d.orden_id = o.id
            ), 0)
        FROM ordenes o ORDER BY o.id DESC LIMIT ? OFFSET ?""",
        (limite, desplazamiento),
    ).fetchall()


def crear_orden(conexion, cliente, telefono, vehiculo, placa, descripcion,
                repuestos, servicios, cola=None):
    if not cliente.strip() or not vehiculo.strip() or not placa.strip() or not descripcion.strip():
        raise ValueError("Complete cliente, vehículo, placa y descripción.")
    if not repuestos and not servicios:
        raise ValueError("Agregue al menos un repuesto o servicio.")

    with transaccion_segura(conexion):
        cursor = conexion.execute(
            """INSERT INTO ordenes (cliente, telefono, vehiculo, placa, descripcion)
            VALUES (?, ?, ?, ?, ?)""",
            (cliente.strip(), telefono.strip(), vehiculo.strip(), placa.strip(), descripcion.strip()),
        )
        orden_id = cursor.lastrowid
        cantidades = {}
        for identificador, cantidad in repuestos:
            cantidades[identificador] = cantidades.get(identificador, 0) + cantidad
        for identificador, cantidad in cantidades.items():
            producto = conexion.execute(
                "SELECT nombre, precio, stock FROM productos WHERE id = ?",
                (identificador,),
            ).fetchone()
            if producto is None:
                raise ValueError("Uno de los repuestos ya no existe.")
            nombre, precio, stock = producto
            if cantidad < 1 or cantidad > stock:
                raise ValueError(f"Stock insuficiente para {nombre}. Disponible: {stock}.")
            actualizado = conexion.execute(
                "UPDATE productos SET stock = stock - ? WHERE id = ? AND stock >= ?",
                (cantidad, identificador, cantidad),
            )
            if actualizado.rowcount == 0:
                raise ValueError(f"Stock insuficiente para {nombre}.")
            conexion.execute(
                """INSERT INTO detalle_orden
                (orden_id, tipo, producto_id, descripcion, cantidad, precio_unitario)
                VALUES (?, 'Repuesto', ?, ?, ?, ?)""",
                (orden_id, identificador, nombre, cantidad, precio),
            )
        for identificador in servicios:
            servicio = conexion.execute(
                "SELECT nombre, precio FROM servicios WHERE id = ?", (identificador,)
            ).fetchone()
            if servicio is None:
                raise ValueError("Uno de los servicios seleccionados ya no existe.")
            nombre, precio = servicio
            conexion.execute(
                """INSERT INTO detalle_orden
                (orden_id, tipo, servicio_id, descripcion, cantidad, precio_unitario)
                VALUES (?, 'Servicio', ?, ?, 1, ?)""",
                (orden_id, identificador, nombre, precio),
            )
    if cola is not None:
        cola.append(orden_id)
    return orden_id


def cerrar_orden(conexion, orden_id, cola=None):
    with transaccion_segura(conexion):
        cursor = conexion.execute(
            "UPDATE ordenes SET estado = 'Cerrada' WHERE id = ? AND estado = 'Abierta'",
            (orden_id,),
        )
        if cursor.rowcount == 0:
            raise ValueError("No se encontró una orden abierta con ese número.")
    quitar_orden_de_cola(cola, orden_id)


def cancelar_orden(conexion, orden_id, cola=None):
    with transaccion_segura(conexion):
        orden = conexion.execute(
            "SELECT estado FROM ordenes WHERE id = ?", (orden_id,)
        ).fetchone()
        if orden is None or orden[0] != "Abierta":
            raise ValueError("Solo se pueden cancelar órdenes abiertas.")
        partes = conexion.execute(
            """SELECT producto_id, cantidad FROM detalle_orden
            WHERE orden_id = ? AND tipo = 'Repuesto'""",
            (orden_id,),
        ).fetchall()
        for producto_id, cantidad in partes:
            conexion.execute(
                "UPDATE productos SET stock = stock + ? WHERE id = ?",
                (cantidad, producto_id),
            )
        conexion.execute(
            "UPDATE ordenes SET estado = 'Cancelada' WHERE id = ?", (orden_id,)
        )
    quitar_orden_de_cola(cola, orden_id)


def detalle_de_orden(conexion, orden_id):
    return conexion.execute(
        """SELECT tipo, descripcion, cantidad, precio_unitario
        FROM detalle_orden WHERE orden_id = ? ORDER BY id""",
        (orden_id,),
    ).fetchall()
