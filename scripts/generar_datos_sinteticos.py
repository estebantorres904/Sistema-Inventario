from app.database import conectar_base_datos
from app.funciones import generar_productos
from app.productos import guardar_productos


def main():
    try:
        cantidad = int(input("¿Cuántos repuestos de prueba desea generar? "))
        if cantidad < 1:
            print("La cantidad debe ser mayor que cero.")
            return
    except ValueError:
        print("Escriba una cantidad entera.")
        return

    conexion = conectar_base_datos()
    ultimo_id = conexion.execute("SELECT COALESCE(MAX(id), 0) FROM productos").fetchone()[0]
    nuevos = generar_productos(cantidad, ultimo_id)
    guardar_productos(conexion, *nuevos)
    total = conexion.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
    conexion.close()
    print("Repuestos generados:", cantidad)
    print("Total de repuestos guardados:", total)
    print("Semilla usada: 42")


if __name__ == "__main__":
    main()
