def leer_productos(conexion):
    filas = conexion.execute(
        "SELECT id, nombre, precio, stock FROM productos ORDER BY id"
    ).fetchall()
    ids, nombres, precios, stocks = [], [], [], []
    for identificador, nombre, precio, stock in filas:
        ids.append(identificador)
        nombres.append(nombre)
        precios.append(precio)
        stocks.append(stock)
    return ids, nombres, precios, stocks


def leer_repuestos(conexion):
    return conexion.execute(
        "SELECT id, codigo, nombre, compatibilidad, precio, stock FROM productos ORDER BY id"
    ).fetchall()


def guardar_productos(conexion, nombres, precios, stocks, codigos=None, compatibilidades=None):
    if codigos is None:
        codigos = [""] * len(nombres)
    if compatibilidades is None:
        compatibilidades = [""] * len(nombres)
    datos = [
        (nombres[i], precios[i], stocks[i], codigos[i], compatibilidades[i])
        for i in range(len(nombres))
    ]
    conexion.executemany(
        "INSERT INTO productos (nombre, precio, stock, codigo, compatibilidad) VALUES (?, ?, ?, ?, ?)",
        datos,
    )
    conexion.commit()


def actualizar_producto(conexion, identificador, nombre, precio, stock, codigo="", compatibilidad=""):
    cursor = conexion.execute(
        """UPDATE productos
        SET nombre = ?, precio = ?, stock = ?, codigo = ?, compatibilidad = ?
        WHERE id = ?""",
        (nombre, precio, stock, codigo, compatibilidad, identificador),
    )
    conexion.commit()
    return cursor.rowcount > 0


def eliminar_producto(conexion, identificador):
    cursor = conexion.execute("DELETE FROM productos WHERE id = ?", (identificador,))
    conexion.commit()
    return cursor.rowcount > 0
