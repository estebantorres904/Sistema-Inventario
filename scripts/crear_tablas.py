from app.database import conectar_base_datos


def main():
    conexion = conectar_base_datos()
    conexion.close()
    print("Base de datos y tabla de productos listas.")


if __name__ == "__main__":
    main()
