from contextlib import contextmanager
from pathlib import Path
import sqlite3


RUTA_BASE_DATOS = Path(__file__).resolve().parents[1] / "inventario.db"


@contextmanager
def transaccion_segura(conexion):
    try:
        # Si quedó una transacción abierta, se revierte antes de iniciar otra.
        if conexion.in_transaction:
            conexion.rollback()
        conexion.execute("BEGIN")
        yield
        conexion.commit()
    except Exception:
        if conexion.in_transaction:
            conexion.rollback()
        raise


def conectar_base_datos():
    conexion = sqlite3.connect(RUTA_BASE_DATOS)
    conexion.execute("PRAGMA foreign_keys = ON")
    conexion.execute(
        """CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
            precio REAL NOT NULL CHECK (precio >= 0),
            stock INTEGER NOT NULL CHECK (stock >= 0),
            codigo TEXT NOT NULL DEFAULT '',
            compatibilidad TEXT NOT NULL DEFAULT ''
        )"""
    )
    columnas = {fila[1] for fila in conexion.execute("PRAGMA table_info(productos)")}
    if "codigo" not in columnas:
        conexion.execute("ALTER TABLE productos ADD COLUMN codigo TEXT NOT NULL DEFAULT ''")
    if "compatibilidad" not in columnas:
        conexion.execute("ALTER TABLE productos ADD COLUMN compatibilidad TEXT NOT NULL DEFAULT ''")

    conexion.executescript(
        """CREATE TABLE IF NOT EXISTS servicios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE COLLATE NOCASE,
            descripcion TEXT NOT NULL DEFAULT '',
            precio REAL NOT NULL CHECK (precio >= 0)
        );
        CREATE TABLE IF NOT EXISTS ordenes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            telefono TEXT NOT NULL DEFAULT '',
            vehiculo TEXT NOT NULL,
            placa TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'Abierta' CHECK (estado IN ('Abierta', 'Cerrada', 'Cancelada')),
            fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS detalle_orden (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            orden_id INTEGER NOT NULL REFERENCES ordenes(id),
            tipo TEXT NOT NULL CHECK (tipo IN ('Repuesto', 'Servicio')),
            producto_id INTEGER REFERENCES productos(id) ON DELETE RESTRICT,
            servicio_id INTEGER REFERENCES servicios(id) ON DELETE RESTRICT,
            descripcion TEXT NOT NULL,
            cantidad INTEGER NOT NULL CHECK (cantidad > 0),
            precio_unitario REAL NOT NULL CHECK (precio_unitario >= 0),
            CHECK (
                (tipo = 'Repuesto' AND producto_id IS NOT NULL AND servicio_id IS NULL)
                OR
                (tipo = 'Servicio' AND servicio_id IS NOT NULL AND producto_id IS NULL)
            )
        );
        CREATE UNIQUE INDEX IF NOT EXISTS idx_productos_codigo
            ON productos(codigo) WHERE codigo <> '';
        CREATE INDEX IF NOT EXISTS idx_productos_codigo_busqueda ON productos(codigo COLLATE NOCASE);
        CREATE INDEX IF NOT EXISTS idx_productos_nombre ON productos(nombre COLLATE NOCASE);
        CREATE INDEX IF NOT EXISTS idx_productos_compatibilidad ON productos(compatibilidad COLLATE NOCASE);
        CREATE INDEX IF NOT EXISTS idx_productos_stock ON productos(stock);
        CREATE INDEX IF NOT EXISTS idx_detalle_orden_orden ON detalle_orden(orden_id);
        CREATE INDEX IF NOT EXISTS idx_detalle_orden_producto ON detalle_orden(producto_id);
        CREATE INDEX IF NOT EXISTS idx_ordenes_fecha ON ordenes(fecha, id);
        CREATE INDEX IF NOT EXISTS idx_ordenes_placa ON ordenes(placa);
        CREATE INDEX IF NOT EXISTS idx_ordenes_cliente ON ordenes(cliente);"""
    )
    conexion.commit()
    return conexion
