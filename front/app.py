import math
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from app.database import conectar_base_datos
from app.funciones import (
    buscar_producto,
    buscar_stock_critico,
    calcular_valor_total,
    crear_indice,
    generar_productos,
    mostrar_graficas,
)
from app.productos import (
    actualizar_producto,
    eliminar_producto,
    guardar_productos,
    leer_productos,
)


# esta funcion crea la ventana y conecta sus botones con las funciones
def iniciar_interfaz():
    conexion = conectar_base_datos()
    ids, nombres, precios, stocks = leer_productos(conexion)
    datos = {"ids": ids, "nombres": nombres, "precios": precios, "stocks": stocks}
    indice = crear_indice(nombres)

    ventana = tk.Tk()
    ventana.title("Sistema de inventario")
    ventana.geometry("980x650")
    ventana.minsize(800, 500)

    titulo = ttk.Label(ventana, text="Sistema de inventario", font=("Arial", 18, "bold"))
    titulo.pack(pady=(14, 4))
    ttk.Label(ventana, text="Registre productos y consulte el estado del inventario.").pack(pady=(0, 12))

    formulario = ttk.LabelFrame(ventana, text="Datos del producto")
    formulario.pack(fill="x", padx=16, pady=5)

    nombre_var = tk.StringVar()
    precio_var = tk.StringVar()
    stock_var = tk.StringVar()
    busqueda_var = tk.StringVar()

    ttk.Label(formulario, text="Nombre:").grid(row=0, column=0, padx=8, pady=8, sticky="w")
    ttk.Entry(formulario, textvariable=nombre_var, width=28).grid(row=0, column=1, padx=8, pady=8)
    ttk.Label(formulario, text="Precio:").grid(row=0, column=2, padx=8, pady=8, sticky="w")
    ttk.Entry(formulario, textvariable=precio_var, width=16).grid(row=0, column=3, padx=8, pady=8)
    ttk.Label(formulario, text="Stock:").grid(row=0, column=4, padx=8, pady=8, sticky="w")
    ttk.Entry(formulario, textvariable=stock_var, width=12).grid(row=0, column=5, padx=8, pady=8)

    busqueda = ttk.Frame(ventana)
    busqueda.pack(fill="x", padx=16, pady=8)
    ttk.Label(busqueda, text="Buscar nombre exacto:").pack(side="left", padx=(0, 8))
    ttk.Entry(busqueda, textvariable=busqueda_var, width=30).pack(side="left")

    tabla_frame = ttk.Frame(ventana)
    tabla_frame.pack(fill="both", expand=True, padx=16, pady=8)
    columnas = ("id", "nombre", "precio", "stock")
    tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=16)
    tabla.heading("id", text="ID")
    tabla.heading("nombre", text="Producto")
    tabla.heading("precio", text="Precio")
    tabla.heading("stock", text="Unidades")
    tabla.column("id", width=60, anchor="center")
    tabla.column("nombre", width=390)
    tabla.column("precio", width=150, anchor="e")
    tabla.column("stock", width=110, anchor="center")
    barra = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=barra.set)
    tabla.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")

    estado_var = tk.StringVar(value=f"Productos guardados: {len(nombres)}")
    ttk.Label(ventana, textvariable=estado_var, anchor="w").pack(fill="x", padx=18, pady=(0, 10))

    def mostrar_filas(posiciones=None):
        for elemento in tabla.get_children():
            tabla.delete(elemento)
        if posiciones is None:
            posiciones = range(len(datos["nombres"]))
        for posicion in posiciones:
            identificador = datos["ids"][posicion]
            tabla.insert(
                "", "end", iid=str(identificador),
                values=(identificador, datos["nombres"][posicion],
                        f"${datos['precios'][posicion]:,.2f}", datos["stocks"][posicion]),
            )
        estado_var.set(f"Productos mostrados: {len(tabla.get_children())} de {len(datos['nombres'])}")

    def recargar_productos():
        nuevos_ids, nuevos_nombres, nuevos_precios, nuevos_stocks = leer_productos(conexion)
        datos["ids"] = nuevos_ids
        datos["nombres"] = nuevos_nombres
        datos["precios"] = nuevos_precios
        datos["stocks"] = nuevos_stocks
        indice.clear()
        indice.update(crear_indice(nuevos_nombres))
        mostrar_filas()

    def guardar_desde_formulario():
        nombre = nombre_var.get().strip()
        if nombre == "":
            messagebox.showerror("Dato faltante", "Escriba el nombre del producto.")
            return
        try:
            precio = float(precio_var.get())
            stock = int(stock_var.get())
            if not math.isfinite(precio) or precio < 0 or stock < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos incorrectos", "Revise el precio y las unidades de stock.")
            return
        guardar_productos(conexion, [nombre], [precio], [stock])
        nombre_var.set("")
        precio_var.set("")
        stock_var.set("")
        recargar_productos()
        messagebox.showinfo("Inventario", "Producto guardado correctamente.")

    def buscar_desde_formulario():
        nombre = busqueda_var.get().strip()
        posiciones = buscar_producto(indice, nombre)
        if not posiciones:
            messagebox.showinfo("Búsqueda", "No se encontró ese producto.")
            return
        mostrar_filas(posiciones)

    def mostrar_criticos():
        posiciones = buscar_stock_critico(datos["stocks"], len(datos["nombres"]))
        mostrar_filas(posiciones)
        if not posiciones:
            messagebox.showinfo("Stock crítico", "No hay productos con menos de 5 unidades.")

    def mostrar_valor():
        valor = calcular_valor_total(datos["precios"], datos["stocks"], len(datos["nombres"]))
        messagebox.showinfo("Valor del inventario", f"El valor total es ${valor:,.2f}")

    def generar_datos():
        cantidad = simpledialog.askinteger(
            "Datos de prueba", "¿Cuántos productos desea generar?", minvalue=1
        )
        if cantidad is None:
            return
        nuevos = generar_productos(cantidad, len(datos["nombres"]))
        guardar_productos(conexion, nuevos[0], nuevos[1], nuevos[2])
        recargar_productos()
        messagebox.showinfo("Datos de prueba", f"Se agregaron {cantidad} productos con semilla 42.")

    def cargar_producto_seleccionado():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Editar", "Seleccione un producto de la tabla.")
            return
        identificador = int(seleccion[0])
        posicion = datos["ids"].index(identificador)
        nombre_var.set(datos["nombres"][posicion])
        precio_var.set(str(datos["precios"][posicion]))
        stock_var.set(str(datos["stocks"][posicion]))

    def actualizar_producto_seleccionado():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Actualizar", "Seleccione un producto de la tabla.")
            return
        nombre = nombre_var.get().strip()
        if nombre == "":
            messagebox.showerror("Dato faltante", "Escriba el nombre del producto.")
            return
        try:
            precio = float(precio_var.get())
            stock = int(stock_var.get())
            if not math.isfinite(precio) or precio < 0 or stock < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos incorrectos", "Revise el precio y las unidades de stock.")
            return
        actualizado = actualizar_producto(conexion, int(seleccion[0]), nombre, precio, stock)
        if not actualizado:
            messagebox.showerror("Actualizar", "No se encontró el producto seleccionado.")
            return
        recargar_productos()
        nombre_var.set("")
        precio_var.set("")
        stock_var.set("")
        messagebox.showinfo("Actualizar", "Se actualizaron los datos del producto.")

    def borrar_producto():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Eliminar", "Seleccione un producto de la tabla.")
            return
        if messagebox.askyesno("Eliminar", "¿Desea eliminar el producto seleccionado?"):
            eliminar_producto(conexion, int(seleccion[0]))
            recargar_productos()

    botones = ttk.Frame(ventana)
    botones.pack(fill="x", padx=16, pady=6)
    acciones = [
        ("Guardar producto", guardar_desde_formulario),
        ("Buscar", buscar_desde_formulario),
        ("Ver todos", mostrar_filas),
        ("Stock crítico", mostrar_criticos),
        ("Valor total", mostrar_valor),
        ("Generar datos", generar_datos),
        ("Cargar selección", cargar_producto_seleccionado),
        ("Actualizar producto", actualizar_producto_seleccionado),
        ("Eliminar", borrar_producto),
        ("Gráficas", lambda: mostrar_graficas(
            datos["nombres"], datos["precios"], datos["stocks"], len(datos["nombres"])
        )),
    ]
    for posicion, (texto, accion) in enumerate(acciones):
        ttk.Button(botones, text=texto, command=accion).grid(
            row=posicion // 5, column=posicion % 5, padx=4, pady=4, sticky="ew"
        )
    for columna in range(5):
        botones.columnconfigure(columna, weight=1)

    def cerrar_ventana():
        conexion.close()
        ventana.destroy()

    ventana.protocol("WM_DELETE_WINDOW", cerrar_ventana)
    mostrar_filas()
    ventana.mainloop()


if __name__ == "__main__":
    iniciar_interfaz()
