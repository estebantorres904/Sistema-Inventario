def leer_servicios(conexion):
    return conexion.execute(
        "SELECT id, nombre, descripcion, precio FROM servicios ORDER BY nombre"
    ).fetchall()


def guardar_servicio(conexion, nombre, descripcion, precio):
    cursor = conexion.execute(
        "INSERT INTO servicios (nombre, descripcion, precio) VALUES (?, ?, ?)",
        (nombre.strip(), descripcion.strip(), precio),
    )
    conexion.commit()
    return cursor.lastrowid


def leer_ordenes(conexion):
    return conexion.execute(
        """SELECT o.id, o.fecha, o.cliente, o.vehiculo, o.placa, o.estado,
            COALESCE(SUM(d.cantidad * d.precio_unitario), 0)
        FROM ordenes o LEFT JOIN detalle_orden d ON d.orden_id = o.id
        GROUP BY o.id ORDER BY o.id DESC"""
    ).fetchall()


def crear_orden(conexion, cliente, telefono, vehiculo, placa, descripcion,
                repuestos, servicios):
    if not cliente.strip() or not vehiculo.strip() or not placa.strip() or not descripcion.strip():
        raise ValueError("Complete cliente, vehículo, placa y descripción.")
    if not repuestos and not servicios:
        raise ValueError("Agregue al menos un repuesto o servicio.")

    conexion.execute("BEGIN")
    try:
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
            conexion.execute(
                """INSERT INTO detalle_orden
                (orden_id, tipo, producto_id, descripcion, cantidad, precio_unitario)
                VALUES (?, 'Repuesto', ?, ?, ?, ?)""",
                (orden_id, identificador, nombre, cantidad, precio),
            )
        for identificador in servicios:
            servicio = conexion.execute(
                "SELECT nombre, precio FROM servicios WHERE id = ?",
                (identificador,),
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
        conexion.commit()
        return orden_id
    except Exception:
        conexion.rollback()
        raise


def cerrar_orden(conexion, orden_id):
    conexion.execute("BEGIN")
    try:
        orden = conexion.execute(
            "SELECT estado FROM ordenes WHERE id = ?", (orden_id,)
        ).fetchone()
        if orden is None:
            raise ValueError("No se encontró la orden.")
        if orden[0] == "Cerrada":
            raise ValueError("La orden ya está cerrada.")
        detalles = conexion.execute(
            """SELECT producto_id, cantidad, descripcion
            FROM detalle_orden WHERE orden_id = ? AND tipo = 'Repuesto'""",
            (orden_id,),
        ).fetchall()
        for producto_id, cantidad, nombre in detalles:
            fila = conexion.execute(
                "SELECT stock FROM productos WHERE id = ?", (producto_id,)
            ).fetchone()
            if fila is None or fila[0] < cantidad:
                raise ValueError(f"Stock insuficiente para cerrar la orden: {nombre}.")
        for producto_id, cantidad, _ in detalles:
            conexion.execute(
                "UPDATE productos SET stock = stock - ? WHERE id = ?",
                (cantidad, producto_id),
            )
        conexion.execute(
            "UPDATE ordenes SET estado = 'Cerrada' WHERE id = ?", (orden_id,)
        )
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise


def detalle_de_orden(conexion, orden_id):
    return conexion.execute(
        """SELECT tipo, descripcion, cantidad, precio_unitario
        FROM detalle_orden WHERE orden_id = ? ORDER BY id""",
        (orden_id,),
    ).fetchall()
