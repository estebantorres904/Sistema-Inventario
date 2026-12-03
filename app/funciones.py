import random
import unicodedata


# Quita las tildes y convierte el nombre a minúsculas para buscarlo.
def normalizar_nombre(nombre):
    nombre = unicodedata.normalize("NFKD", nombre)
    nombre = "".join(letra for letra in nombre if not unicodedata.combining(letra))
    return nombre.casefold().strip()


# Crea una tabla hash que relaciona cada código con su repuesto.
def crear_indice(repuestos):
    indice = {}
    for repuesto in repuestos:
        codigo = normalizar_nombre(repuesto[1])
        if codigo:
            indice[codigo] = repuesto
    return indice


# Obtiene un repuesto guardado en el diccionario.
def buscar_producto(indice, codigo):
    return indice.get(normalizar_nombre(codigo))


# Busca un repuesto por código en tiempo promedio constante.
def buscar_codigo(indice, codigo):
    return buscar_producto(indice, codigo)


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


# Devuelve los repuestos más costosos de cada tipo.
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


# Genera repuestos de prueba usando siempre la misma semilla.
def generar_productos(productos_a_generar, productos_registrados, semilla=42):
    repuestos_base = [
        ("Filtro de aceite", 28000, "Toyota, Renault, Mazda"),
        ("Filtro de aire", 35000, "Chevrolet, Kia, Hyundai"),
        ("Pastillas de freno", 95000, "Mazda, Toyota, Nissan"),
        ("Bujia", 22000, "Renault, Chevrolet, Kia"),
        ("Aceite 10W-40 (litro)", 32000, "Multimarca"),
        ("Refrigerante (litro)", 18000, "Multimarca"),
        ("Correa de accesorios", 78000, "Chevrolet, Renault"),
        ("Bateria 12V", 380000, "Multimarca"),
        ("Bombillo H4", 16000, "Multimarca"),
        ("Rodamiento de rueda", 115000, "Toyota, Kia, Hyundai"),
        ("Amortiguador delantero", 245000, "Renault, Chevrolet"),
        ("Liquido de frenos", 26000, "Multimarca"),
        ("Kit de embrague", 520000, "Chevrolet, Renault"),
        ("Terminal de direccion", 68000, "Toyota, Mazda"),
        ("Empaque de culata", 185000, "Chevrolet, Kia"),
    ]
    generador = random.Random(semilla)
    nombres, precios, stocks, codigos, compatibilidades = [], [], [], [], []
    criticos = round(productos_a_generar * 0.10)
    normales = round(productos_a_generar * 0.70)
    niveles_stock = (["critico"] * criticos + ["normal"] * normales
                     + ["alto"] * (productos_a_generar - criticos - normales))
    generador.shuffle(niveles_stock)
    for numero in range(1, productos_a_generar + 1):
        nombre_base, precio_base, compatibilidad = generador.choice(repuestos_base)
        nombre = f"{nombre_base} {productos_registrados + numero}"
        precio = int(round(precio_base * generador.uniform(0.85, 1.15), -2))
        nivel = niveles_stock[numero - 1]
        if nivel == "critico":
            stock = generador.randint(0, 4)
        elif nivel == "normal":
            stock = generador.randint(5, 25)
        else:
            stock = generador.randint(26, 60)
        nombres.append(nombre)
        precios.append(precio)
        stocks.append(stock)
        codigos.append(f"REP-{productos_registrados + numero:04d}")
        compatibilidades.append(compatibilidad)
    return nombres, precios, stocks, codigos, compatibilidades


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
    plt.title("Repuestos con stock bajo")
    plt.subplot(1, 3, 2)
    plt.barh(nombres_top[::-1], precios_top[::-1], color="steelblue")
    plt.title("Repuestos mas costosos por tipo")
    plt.xlabel("Precio ($)")
    plt.subplot(1, 3, 3)
    plt.hist(stocks, bins=20, color="slateblue", edgecolor="black")
    plt.title("Unidades en stock por repuesto")
    plt.xlabel("Unidades en stock")
    plt.ylabel("Numero de productos")
    plt.tight_layout()
    plt.show()
