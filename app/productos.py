from app.database import transaccion_segura


TAMANO_PAGINA = 50


def contar_productos(conexion, busqueda=""):
    busqueda = busqueda.strip()
    if not busqueda:
        return conexion.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
    patron = busqueda + "%"
    return conexion.execute(
        """SELECT COUNT(*) FROM productos
        WHERE nombre LIKE ? COLLATE NOCASE OR codigo = ? COLLATE NOCASE
        OR compatibilidad LIKE ? COLLATE NOCASE""",
        (patron, busqueda, patron),
    ).fetchone()[0]


def leer_pagina_repuestos(conexion, limite=TAMANO_PAGINA, desplazamiento=0,
                          busqueda=""):
    busqueda = busqueda.strip()
    if busqueda:
        patron = busqueda + "%"
        return conexion.execute(
            """SELECT id, codigo, nombre, compatibilidad, precio, stock
            FROM productos
            WHERE nombre LIKE ? COLLATE NOCASE OR codigo = ? COLLATE NOCASE
            OR compatibilidad LIKE ? COLLATE NOCASE
            ORDER BY id LIMIT ? OFFSET ?""",
            (patron, busqueda, patron, limite, desplazamiento),
        ).fetchall()
    return conexion.execute(
        """SELECT id, codigo, nombre, compatibilidad, precio, stock
        FROM productos ORDER BY id LIMIT ? OFFSET ?""",
        (limite, desplazamiento),
    ).fetchall()


def leer_pagina_stock_bajo(conexion, limite=TAMANO_PAGINA, desplazamiento=0):
    return conexion.execute(
        """SELECT id, codigo, nombre, compatibilidad, precio, stock
        FROM productos WHERE stock < 5 ORDER BY stock, id LIMIT ? OFFSET ?""",
        (limite, desplazamiento),
    ).fetchall()


def contar_stock_bajo(conexion):
    return conexion.execute("SELECT COUNT(*) FROM productos WHERE stock < 5").fetchone()[0]


def leer_repuestos(conexion):
    return conexion.execute(
        "SELECT id, codigo, nombre, compatibilidad, precio, stock FROM productos ORDER BY id"
    ).fetchall()


def obtener_repuesto(conexion, identificador):
    return conexion.execute(
        "SELECT id, codigo, nombre, compatibilidad, precio, stock FROM productos WHERE id = ?",
        (identificador,),
    ).fetchone()


def buscar_repuesto_por_codigo(conexion, codigo):
    return conexion.execute(
        "SELECT id, codigo, nombre, compatibilidad, precio, stock FROM productos WHERE codigo = ? COLLATE NOCASE",
        (codigo.strip(),),
    ).fetchone()


def guardar_productos(conexion, nombres, precios, stocks, codigos=None, compatibilidades=None):
    if codigos is None:
        codigos = [""] * len(nombres)
    if compatibilidades is None:
        compatibilidades = [""] * len(nombres)
    datos = [
        (nombres[i], precios[i], stocks[i], codigos[i], compatibilidades[i])
        for i in range(len(nombres))
    ]
    with transaccion_segura(conexion):
        conexion.executemany(
            """INSERT INTO productos
            (nombre, precio, stock, codigo, compatibilidad) VALUES (?, ?, ?, ?, ?)""",
            datos,
        )


def actualizar_producto(conexion, identificador, nombre, precio, stock, codigo="", compatibilidad=""):
    with transaccion_segura(conexion):
        cursor = conexion.execute(
            """UPDATE productos SET nombre = ?, precio = ?, stock = ?, codigo = ?,
            compatibilidad = ? WHERE id = ?""",
            (nombre, precio, stock, codigo, compatibilidad, identificador),
        )
        actualizado = cursor.rowcount > 0
    return actualizado


def eliminar_producto(conexion, identificador):
    with transaccion_segura(conexion):
        cursor = conexion.execute("DELETE FROM productos WHERE id = ?", (identificador,))
        eliminado = cursor.rowcount > 0
    return eliminado


def resumen_inventario(conexion):
    total, valor = conexion.execute(
        "SELECT COUNT(*), COALESCE(SUM(precio * stock), 0) FROM productos"
    ).fetchone()
    return total, valor


def datos_graficas(conexion):
    return conexion.execute(
        "SELECT nombre, precio, stock FROM productos ORDER BY id"
    ).fetchall()
