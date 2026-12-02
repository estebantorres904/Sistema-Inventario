from app.database import conectar_base_datos
from app.funciones import generar_productos
from app.productos import guardar_productos, leer_productos


def main():
    try:
        cantidad = int(input("¿Cuántos productos de prueba desea generar? "))
        if cantidad < 1:
            print("La cantidad debe ser mayor que cero.")
            return
    except ValueError:
        print("Escriba una cantidad entera.")
        return

    conexion = conectar_base_datos()
    ids, nombres, precios, stocks = leer_productos(conexion)
    nuevos = generar_productos(cantidad, len(nombres))
    guardar_productos(conexion, nuevos[0], nuevos[1], nuevos[2])
    conexion.close()
    print("Productos generados:", cantidad)
    print("Total de productos guardados:", len(nombres) + cantidad)
    print("Semilla usada: 42")


if __name__ == "__main__":
    main()
