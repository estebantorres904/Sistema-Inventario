from app.database import conectar_base_datos
from app.funciones import generar_productos
from app.productos import guardar_productos, leer_productos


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
    ids, nombres, precios, stocks = leer_productos(conexion)
    nuevos = generar_productos(cantidad, max(ids, default=0))
    guardar_productos(conexion, nuevos[0], nuevos[1], nuevos[2], nuevos[3], nuevos[4])
    conexion.close()
    print("Repuestos generados:", cantidad)
    print("Total de repuestos guardados:", len(nombres) + cantidad)
    print("Semilla usada: 42")


if __name__ == "__main__":
    main()
