from pathlib import Path
import sqlite3


RUTA_BASE_DATOS = Path(__file__).resolve().parents[1] / "inventario.db"


# crea la base y la tabla si todavia no existen
def conectar_base_datos():
    conexion = sqlite3.connect(RUTA_BASE_DATOS)
    conexion.execute(
        """CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
            precio REAL NOT NULL CHECK (precio >= 0),
            stock INTEGER NOT NULL CHECK (stock >= 0)
        )"""
    )
    conexion.commit()
    return conexion
