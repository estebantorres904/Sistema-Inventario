import random
import unicodedata


# quita tildes y pasa el texto a minusculas para comparar nombres
def normalizar_nombre(nombre):
    nombre = unicodedata.normalize("NFKD", nombre)
    nombre = "".join(letra for letra in nombre if not unicodedata.combining(letra))
    return nombre.casefold().strip()


# arma un diccionario con la posicion de cada producto
def crear_indice(nombres):
    indice = {}
    for posicion in range(len(nombres)):
        clave = normalizar_nombre(nombres[posicion])
        if clave not in indice:
            indice[clave] = []
        indice[clave].append(posicion)
    return indice


# consulta el diccionario en vez de revisar todos los nombres
def buscar_producto(indice, nombre):
    return indice.get(normalizar_nombre(nombre), [])


def buscar_stock_critico(stocks, total_productos):
    posiciones_criticas = []
    for posicion in range(total_productos):
        if stocks[posicion] < 5:
            posiciones_criticas.append(posicion)
    return posiciones_criticas


def calcular_valor_total(precios, stocks, total_productos):
    valor_inventario = 0
    for posicion in range(total_productos):
        valor_inventario = valor_inventario + precios[posicion] * stocks[posicion]
    return valor_inventario


# devuelve los productos mas costosos sin repetir el primer nombre (tipo)
def buscar_top_caros(nombres, precios, total_productos, cantidad):
    posiciones_top = []
    tipos_usados = []
    for vuelta in range(cantidad):
        posicion_mayor = -1
        for posicion in range(total_productos):
            tipo = nombres[posicion].split(" ")[0]
            if tipo not in tipos_usados:
                if posicion_mayor == -1 or precios[posicion] > precios[posicion_mayor]:
                    posicion_mayor = posicion
        if posicion_mayor == -1:
            break
        posiciones_top.append(posicion_mayor)
        tipos_usados.append(nombres[posicion_mayor].split(" ")[0])
    return posiciones_top


# crea una cantidad de datos de prueba usando siempre la misma semilla
def generar_productos(productos_a_generar, productos_registrados, semilla=42):
    nombres_base = [
        "Arroz", "Frijol", "Azucar", "Aceite", "Panela", "Cafe", "Leche",
        "Huevos", "Queso", "Pan", "Gaseosa", "Agua", "Cerveza", "Papas",
        "Jabon", "Detergente", "Shampoo", "Tomate", "Pollo", "Carne",
    ]
    precios_base = [
        4800, 7200, 4500, 11500, 3500, 9800, 4300, 17500, 9500, 6200,
        6500, 1800, 3300, 2500, 2500, 12500, 11900, 4200, 13500, 12800,
    ]
    generador = random.Random(semilla)
    nombres_nuevos = []
    precios_nuevos = []
    stocks_nuevos = []

    for numero in range(1, productos_a_generar + 1):
        posicion = generador.randint(0, len(nombres_base) - 1)
        nombre = nombres_base[posicion] + " " + str(productos_registrados + numero)
        precio = int(round(precios_base[posicion] * generador.uniform(0.8, 1.2), -2))
        probabilidad = generador.random()
        if probabilidad < 0.10:
            stock = generador.randint(0, 4)
        elif probabilidad < 0.80:
            stock = generador.randint(5, 60)
        else:
            stock = generador.randint(61, 150)
        nombres_nuevos.append(nombre)
        precios_nuevos.append(precio)
        stocks_nuevos.append(stock)

    return nombres_nuevos, precios_nuevos, stocks_nuevos


def mostrar_graficas(nombres, precios, stocks, total_productos):
    if total_productos == 0:
        return
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        raise ImportError("Instale matplotlib desde requirements.txt para ver las graficas.")

    posiciones_criticas = buscar_stock_critico(stocks, total_productos)
    cantidad_criticos = len(posiciones_criticas)
    cantidad_normales = total_productos - cantidad_criticos
    posiciones_top = buscar_top_caros(nombres, precios, total_productos, 10)
    nombres_top = [nombres[posicion] for posicion in posiciones_top]
    precios_top = [precios[posicion] for posicion in posiciones_top]

    plt.figure(figsize=(16, 5))
    plt.subplot(1, 3, 1)
    plt.pie(
        [cantidad_normales, cantidad_criticos],
        labels=["Stock normal", "Stock critico (< 5)"],
        autopct="%1.1f%%", colors=["mediumseagreen", "tomato"],
    )
    plt.title("Productos en stock critico")
    plt.subplot(1, 3, 2)
    plt.barh(nombres_top[::-1], precios_top[::-1], color="steelblue")
    plt.title("Productos mas costosos por tipo")
    plt.xlabel("Precio ($)")
    plt.subplot(1, 3, 3)
    plt.hist(stocks, bins=20, color="slateblue", edgecolor="black")
    plt.title("Cantidad de productos segun su stock")
    plt.xlabel("Unidades en stock")
    plt.ylabel("Numero de productos")
    plt.tight_layout()
    plt.show()
