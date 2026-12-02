# Funciones sencillas para guardar y leer los productos de SQLite.


def leer_productos(conexion):
    filas = conexion.execute(
        "SELECT id, nombre, precio, stock FROM productos ORDER BY id"
    ).fetchall()
    ids = []
    nombres = []
    precios = []
    stocks = []
    for identificador, nombre, precio, stock in filas:
        ids.append(identificador)
        nombres.append(nombre)
        precios.append(precio)
        stocks.append(stock)
    return ids, nombres, precios, stocks


def guardar_productos(conexion, nombres, precios, stocks):
    datos = []
    for posicion in range(len(nombres)):
        datos.append((nombres[posicion], precios[posicion], stocks[posicion]))
    conexion.executemany(
        "INSERT INTO productos (nombre, precio, stock) VALUES (?, ?, ?)", datos
    )
    conexion.commit()


def actualizar_stock(conexion, identificador, nuevo_stock):
    cursor = conexion.execute(
        "UPDATE productos SET stock = ? WHERE id = ?", (nuevo_stock, identificador)
    )
    conexion.commit()
    return cursor.rowcount > 0


def actualizar_producto(conexion, identificador, nombre, precio, stock):
    cursor = conexion.execute(
        "UPDATE productos SET nombre = ?, precio = ?, stock = ? WHERE id = ?",
        (nombre, precio, stock, identificador),
    )
    conexion.commit()
    return cursor.rowcount > 0


def eliminar_producto(conexion, identificador):
    cursor = conexion.execute("DELETE FROM productos WHERE id = ?", (identificador,))
    conexion.commit()
    return cursor.rowcount > 0
