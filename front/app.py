import math
import sqlite3
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from app.database import conectar_base_datos
from app.funciones import (
    buscar_codigo, buscar_producto, buscar_stock_critico, calcular_valor_total, crear_indice,
    generar_productos, mostrar_graficas,
)
from app.productos import (
    actualizar_producto, eliminar_producto, guardar_productos,
    leer_productos, leer_repuestos,
)
from app.taller import (
    cerrar_orden, crear_orden, detalle_de_orden, guardar_servicio,
    leer_ordenes, leer_servicios,
)


def iniciar_interfaz():
    conexion = conectar_base_datos()
    ids, nombres, precios, stocks = leer_productos(conexion)
    filas_repuestos = leer_repuestos(conexion)
    datos = {
        "ids": ids, "nombres": nombres, "precios": precios, "stocks": stocks,
        "codigos": [fila[1] for fila in filas_repuestos],
        "compatibilidades": [fila[3] for fila in filas_repuestos],
    }
    indice = crear_indice(nombres)

    ventana = tk.Tk()
    ventana.title("Taller mecánico - inventario y órdenes")
    ventana.geometry("1080x680")
    ventana.minsize(900, 600)
    ttk.Label(ventana, text="Taller mecánico", font=("Arial", 18, "bold")).pack(pady=(12, 2))
    ttk.Label(ventana, text="Repuestos, servicios y órdenes de reparación").pack(pady=(0, 8))

    formulario = ttk.LabelFrame(ventana, text="Repuesto")
    formulario.pack(fill="x", padx=14, pady=4)
    nombre_var, precio_var, stock_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
    codigo_var, compatibilidad_var, busqueda_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
    ttk.Label(formulario, text="Nombre:").grid(row=0, column=0, padx=6, pady=5, sticky="w")
    ttk.Entry(formulario, textvariable=nombre_var, width=25).grid(row=0, column=1, padx=6, pady=5)
    ttk.Label(formulario, text="Precio:").grid(row=0, column=2, padx=6, pady=5, sticky="w")
    ttk.Entry(formulario, textvariable=precio_var, width=15).grid(row=0, column=3, padx=6, pady=5)
    ttk.Label(formulario, text="Stock:").grid(row=0, column=4, padx=6, pady=5, sticky="w")
    ttk.Entry(formulario, textvariable=stock_var, width=10).grid(row=0, column=5, padx=6, pady=5, sticky="w")
    ttk.Label(formulario, text="Código:").grid(row=1, column=0, padx=6, pady=5, sticky="w")
    ttk.Entry(formulario, textvariable=codigo_var, width=25).grid(row=1, column=1, padx=6, pady=5)
    ttk.Label(formulario, text="Compatible con:").grid(row=1, column=2, padx=6, pady=5, sticky="w")
    ttk.Entry(formulario, textvariable=compatibilidad_var, width=45).grid(
        row=1, column=3, columnspan=3, padx=6, pady=5, sticky="ew"
    )
    formulario.columnconfigure(5, weight=1)

    busqueda = ttk.Frame(ventana)
    busqueda.pack(fill="x", padx=14, pady=5)
    ttk.Label(busqueda, text="Buscar nombre o código exacto:").pack(side="left", padx=(0, 8))
    ttk.Entry(busqueda, textvariable=busqueda_var, width=30).pack(side="left")

    tabla_frame = ttk.Frame(ventana)
    tabla_frame.pack(fill="both", expand=True, padx=14, pady=5)
    columnas = ("id", "codigo", "nombre", "compatibilidad", "precio", "stock")
    tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=14)
    for columna, titulo, ancho in [
        ("id", "ID", 45), ("codigo", "Código", 100), ("nombre", "Repuesto", 220),
        ("compatibilidad", "Vehículos compatibles", 260), ("precio", "Precio", 120),
        ("stock", "Stock", 75),
    ]:
        tabla.heading(columna, text=titulo)
        tabla.column(columna, width=ancho, anchor="center" if columna in ("id", "stock") else "w")
    tabla.column("precio", anchor="e")
    barra = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=barra.set)
    tabla.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")
    estado_var = tk.StringVar()
    ttk.Label(ventana, textvariable=estado_var, anchor="w").pack(fill="x", padx=16, pady=(0, 4))

    def mostrar_filas(posiciones=None):
        for elemento in tabla.get_children():
            tabla.delete(elemento)
        if posiciones is None:
            posiciones = range(len(datos["nombres"]))
        for posicion in posiciones:
            identificador = datos["ids"][posicion]
            tabla.insert(
                "", "end", iid=str(identificador),
                values=(identificador, datos["codigos"][posicion], datos["nombres"][posicion],
                        datos["compatibilidades"][posicion], f"${datos['precios'][posicion]:,.0f}",
                        datos["stocks"][posicion]),
            )
        estado_var.set(f"Repuestos mostrados: {len(tabla.get_children())} de {len(datos['nombres'])}")

    def recargar_productos():
        nuevos_ids, nuevos_nombres, nuevos_precios, nuevos_stocks = leer_productos(conexion)
        nuevos_repuestos = leer_repuestos(conexion)
        datos.update({
            "ids": nuevos_ids, "nombres": nuevos_nombres, "precios": nuevos_precios,
            "stocks": nuevos_stocks, "codigos": [fila[1] for fila in nuevos_repuestos],
            "compatibilidades": [fila[3] for fila in nuevos_repuestos],
        })
        indice.clear()
        indice.update(crear_indice(nuevos_nombres))
        mostrar_filas()

    def guardar_desde_formulario():
        nombre, codigo = nombre_var.get().strip(), codigo_var.get().strip()
        if not nombre or not codigo:
            messagebox.showerror("Dato faltante", "Escriba el nombre y el código del repuesto.")
            return
        try:
            precio, stock = float(precio_var.get()), int(stock_var.get())
            if not math.isfinite(precio) or precio < 0 or stock < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos incorrectos", "Revise el precio y las unidades de stock.")
            return
        try:
            guardar_productos(conexion, [nombre], [precio], [stock], [codigo],
                              [compatibilidad_var.get().strip()])
        except sqlite3.IntegrityError:
            messagebox.showerror("Código repetido", "Ya existe un repuesto con ese código.")
            return
        for variable in (nombre_var, precio_var, stock_var, codigo_var, compatibilidad_var):
            variable.set("")
        recargar_productos()
        messagebox.showinfo("Taller", "Repuesto guardado correctamente.")

    def buscar_desde_formulario():
        consulta = busqueda_var.get()
        posiciones = buscar_producto(indice, consulta)
        if not posiciones:
            posiciones = buscar_codigo(datos["codigos"], consulta)
        if not posiciones:
            messagebox.showinfo("Búsqueda", "No se encontró ese repuesto.")
            return
        mostrar_filas(posiciones)

    def mostrar_criticos():
        posiciones = buscar_stock_critico(datos["stocks"], len(datos["nombres"]))
        mostrar_filas(posiciones)
        if not posiciones:
            messagebox.showinfo("Stock crítico", "No hay repuestos con menos de 5 unidades.")

    def mostrar_valor():
        valor = calcular_valor_total(datos["precios"], datos["stocks"], len(datos["nombres"]))
        messagebox.showinfo("Valor del inventario", f"El valor total es ${valor:,.0f}")

    def generar_datos():
        cantidad = simpledialog.askinteger(
            "Repuestos de prueba", "¿Cuántos repuestos desea generar?", minvalue=1
        )
        if cantidad is None:
            return
        ultimo_id = max(datos["ids"], default=0)
        nuevos = generar_productos(cantidad, ultimo_id)
        guardar_productos(conexion, *nuevos)
        recargar_productos()
        messagebox.showinfo("Datos de prueba", f"Se agregaron {cantidad} repuestos para el taller.")

    def cargar_producto_seleccionado():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Editar", "Seleccione un repuesto de la tabla.")
            return
        posicion = datos["ids"].index(int(seleccion[0]))
        nombre_var.set(datos["nombres"][posicion])
        precio_var.set(str(datos["precios"][posicion]))
        stock_var.set(str(datos["stocks"][posicion]))
        codigo_var.set(datos["codigos"][posicion])
        compatibilidad_var.set(datos["compatibilidades"][posicion])

    def actualizar_producto_seleccionado():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Actualizar", "Seleccione un repuesto de la tabla.")
            return
        nombre, codigo = nombre_var.get().strip(), codigo_var.get().strip()
        if not nombre or not codigo:
            messagebox.showerror("Dato faltante", "Escriba el nombre y el código del repuesto.")
            return
        try:
            precio, stock = float(precio_var.get()), int(stock_var.get())
            if not math.isfinite(precio) or precio < 0 or stock < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos incorrectos", "Revise el precio y las unidades de stock.")
            return
        try:
            actualizado = actualizar_producto(
                conexion, int(seleccion[0]), nombre, precio, stock,
                codigo, compatibilidad_var.get().strip(),
            )
        except sqlite3.IntegrityError:
            messagebox.showerror("Código repetido", "Ya existe un repuesto con ese código.")
            return
        if not actualizado:
            messagebox.showerror("Actualizar", "No se encontró el repuesto seleccionado.")
            return
        for variable in (nombre_var, precio_var, stock_var, codigo_var, compatibilidad_var):
            variable.set("")
        recargar_productos()
        messagebox.showinfo("Taller", "Se actualizaron los datos del repuesto.")

    def borrar_producto():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Eliminar", "Seleccione un repuesto de la tabla.")
            return
        if not messagebox.askyesno("Eliminar", "¿Desea eliminar el repuesto seleccionado?"):
            return
        try:
            eliminar_producto(conexion, int(seleccion[0]))
        except sqlite3.IntegrityError:
            messagebox.showerror("No se puede eliminar", "El repuesto aparece en una orden y debe conservarse.")
            return
        recargar_productos()

    def ventana_servicios():
        ventana_servicios = tk.Toplevel(ventana)
        ventana_servicios.title("Servicios y mano de obra")
        ventana_servicios.geometry("720x430")
        ventana_servicios.transient(ventana)
        marco = ttk.Frame(ventana_servicios, padding=10)
        marco.pack(fill="both", expand=True)
        tabla_servicios = ttk.Treeview(marco, columns=("nombre", "descripcion", "precio"),
                                       show="headings", height=10)
        for columna, titulo, ancho in [
            ("nombre", "Servicio", 180), ("descripcion", "Descripción", 330), ("precio", "Precio", 110)
        ]:
            tabla_servicios.heading(columna, text=titulo)
            tabla_servicios.column(columna, width=ancho)
        tabla_servicios.pack(fill="both", expand=True)

        def recargar_servicios():
            for item in tabla_servicios.get_children():
                tabla_servicios.delete(item)
            for identificador, nombre, descripcion, precio in leer_servicios(conexion):
                tabla_servicios.insert("", "end", iid=str(identificador),
                                       values=(nombre, descripcion, f"${precio:,.0f}"))

        campos = ttk.LabelFrame(marco, text="Agregar servicio")
        campos.pack(fill="x", pady=8)
        servicio_nombre, servicio_descripcion, servicio_precio = (
            tk.StringVar(), tk.StringVar(), tk.StringVar()
        )
        ttk.Label(campos, text="Nombre").grid(row=0, column=0, padx=5, pady=5)
        ttk.Entry(campos, textvariable=servicio_nombre, width=23).grid(row=0, column=1, padx=5)
        ttk.Label(campos, text="Descripción").grid(row=0, column=2, padx=5)
        ttk.Entry(campos, textvariable=servicio_descripcion, width=32).grid(row=0, column=3, padx=5)
        ttk.Label(campos, text="Precio").grid(row=0, column=4, padx=5)
        ttk.Entry(campos, textvariable=servicio_precio, width=12).grid(row=0, column=5, padx=5)

        def agregar_servicio():
            nombre = servicio_nombre.get().strip()
            try:
                precio = float(servicio_precio.get())
                if not nombre or not math.isfinite(precio) or precio < 0:
                    raise ValueError
                guardar_servicio(conexion, nombre, servicio_descripcion.get(), precio)
            except ValueError:
                messagebox.showerror("Datos incorrectos", "Escriba nombre y precio válido.")
                return
            except sqlite3.IntegrityError:
                messagebox.showerror("Servicio repetido", "Ya existe un servicio con ese nombre.")
                return
            servicio_nombre.set("")
            servicio_descripcion.set("")
            servicio_precio.set("")
            recargar_servicios()

        ttk.Button(campos, text="Agregar", command=agregar_servicio).grid(row=0, column=6, padx=5)
        recargar_servicios()

    def ventana_nueva_orden():
        catalogo_servicios = leer_servicios(conexion)
        if not catalogo_servicios:
            messagebox.showinfo("Servicios", "Primero agrega servicios y mano de obra del taller.")
            ventana_servicios()
            return
        dialogo = tk.Toplevel(ventana)
        dialogo.title("Nueva orden de reparación")
        dialogo.geometry("850x700")
        dialogo.transient(ventana)
        marco = ttk.Frame(dialogo, padding=12)
        marco.pack(fill="both", expand=True)

        cliente, telefono, vehiculo, placa = (tk.StringVar() for _ in range(4))
        ttk.Label(marco, text="Cliente:").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(marco, textvariable=cliente, width=35).grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Label(marco, text="Teléfono:").grid(row=0, column=2, sticky="w", padx=(12, 0))
        ttk.Entry(marco, textvariable=telefono, width=22).grid(row=0, column=3, sticky="ew", pady=4)
        ttk.Label(marco, text="Vehículo (marca/modelo/año):").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(marco, textvariable=vehiculo, width=35).grid(row=1, column=1, sticky="ew", pady=4)
        ttk.Label(marco, text="Placa:").grid(row=1, column=2, sticky="w", padx=(12, 0))
        ttk.Entry(marco, textvariable=placa, width=22).grid(row=1, column=3, sticky="ew", pady=4)
        ttk.Label(marco, text="Diagnóstico o trabajo solicitado:").grid(
            row=2, column=0, columnspan=4, sticky="w", pady=(8, 3))
        descripcion = tk.Text(marco, height=3, width=80)
        descripcion.grid(row=3, column=0, columnspan=4, sticky="ew")

        ttk.Label(marco, text="Repuestos:").grid(row=4, column=0, columnspan=4,
                                                 sticky="w", pady=(10, 3))
        repuestos_actuales = leer_repuestos(conexion)
        opciones = [f"{codigo} | {nombre} | stock {stock}"
                    for _, codigo, nombre, _, _, stock in repuestos_actuales]
        selector = ttk.Combobox(marco, values=opciones, state="readonly", width=52)
        selector.grid(row=5, column=0, columnspan=2, sticky="ew")
        cantidad_var = tk.StringVar(value="1")
        ttk.Label(marco, text="Cantidad:").grid(row=5, column=2, sticky="e")
        ttk.Entry(marco, textvariable=cantidad_var, width=8).grid(row=5, column=3, sticky="w")
        partes_agregadas = []
        tabla_partes = ttk.Treeview(marco, columns=("codigo", "repuesto", "cantidad"),
                                    show="headings", height=5)
        for columna, titulo, ancho in [
            ("codigo", "Código", 120), ("repuesto", "Repuesto", 400), ("cantidad", "Cantidad", 90)
        ]:
            tabla_partes.heading(columna, text=titulo)
            tabla_partes.column(columna, width=ancho)
        tabla_partes.grid(row=6, column=0, columnspan=4, sticky="nsew", pady=5)

        def agregar_repuesto_a_orden():
            posicion = selector.current()
            if posicion < 0:
                messagebox.showwarning("Repuesto", "Seleccione un repuesto.")
                return
            try:
                cantidad = int(cantidad_var.get())
                if cantidad < 1:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Cantidad", "La cantidad debe ser un entero positivo.")
                return
            fila = repuestos_actuales[posicion]
            existente = next((item for item in partes_agregadas if item[0] == fila[0]), None)
            if existente:
                existente[1] += cantidad
            else:
                partes_agregadas.append([fila[0], cantidad, fila[1], fila[2]])
            for item in tabla_partes.get_children():
                tabla_partes.delete(item)
            for identificador, unidades, codigo, nombre in partes_agregadas:
                tabla_partes.insert("", "end", iid=str(identificador),
                                    values=(codigo, nombre, unidades))

        def quitar_repuesto_de_orden():
            seleccion = tabla_partes.selection()
            if not seleccion:
                return
            identificador = int(seleccion[0])
            partes_agregadas[:] = [item for item in partes_agregadas if item[0] != identificador]
            tabla_partes.delete(seleccion[0])

        marco_botones = ttk.Frame(marco)
        marco_botones.grid(row=7, column=0, columnspan=4, sticky="w")
        ttk.Button(marco_botones, text="Agregar repuesto", command=agregar_repuesto_a_orden).pack(
            side="left", padx=(0, 6))
        ttk.Button(marco_botones, text="Quitar seleccionado", command=quitar_repuesto_de_orden).pack(
            side="left")

        ttk.Label(marco, text="Servicios y mano de obra:").grid(
            row=8, column=0, columnspan=4, sticky="w", pady=(10, 3))
        lista_servicios = tk.Listbox(marco, selectmode="multiple", height=7, exportselection=False)
        for _, nombre, _, precio in catalogo_servicios:
            lista_servicios.insert("end", f"{nombre} — ${precio:,.0f}")
        lista_servicios.grid(row=9, column=0, columnspan=4, sticky="nsew")

        def guardar_orden_desde_formulario():
            servicios_seleccionados = [
                catalogo_servicios[posicion][0] for posicion in lista_servicios.curselection()
            ]
            try:
                orden_id = crear_orden(
                    conexion, cliente.get(), telefono.get(), vehiculo.get(), placa.get(),
                    descripcion.get("1.0", "end").strip(),
                    [(item[0], item[1]) for item in partes_agregadas],
                    servicios_seleccionados,
                )
            except ValueError as error:
                messagebox.showerror("No se pudo crear la orden", str(error))
                return
            total = conexion.execute(
                "SELECT SUM(cantidad * precio_unitario) FROM detalle_orden WHERE orden_id = ?",
                (orden_id,),
            ).fetchone()[0]
            messagebox.showinfo(
                "Orden creada", f"Orden #{orden_id} guardada por ${total:,.0f}. "
                "Los repuestos se descuentan al cerrar la orden.")
            dialogo.destroy()

        ttk.Button(marco, text="Crear orden", command=guardar_orden_desde_formulario).grid(
            row=10, column=0, pady=10, sticky="w")
        ttk.Button(marco, text="Cerrar", command=dialogo.destroy).grid(
            row=10, column=1, pady=10, sticky="w")
        marco.columnconfigure(1, weight=1)
        marco.columnconfigure(3, weight=1)
        marco.rowconfigure(6, weight=1)
        marco.rowconfigure(9, weight=1)

    def ventana_ordenes():
        dialogo = tk.Toplevel(ventana)
        dialogo.title("Órdenes de reparación")
        dialogo.geometry("900x500")
        dialogo.transient(ventana)
        marco = ttk.Frame(dialogo, padding=10)
        marco.pack(fill="both", expand=True)
        columnas = ("id", "fecha", "cliente", "vehiculo", "placa", "estado", "total")
        tabla_ordenes = ttk.Treeview(marco, columns=columnas, show="headings", height=16)
        for columna, titulo, ancho in [
            ("id", "Orden", 55), ("fecha", "Fecha", 145), ("cliente", "Cliente", 150),
            ("vehiculo", "Vehículo", 180), ("placa", "Placa", 90),
            ("estado", "Estado", 85), ("total", "Total", 100),
        ]:
            tabla_ordenes.heading(columna, text=titulo)
            tabla_ordenes.column(columna, width=ancho)
        tabla_ordenes.pack(fill="both", expand=True)

        def recargar_ordenes():
            for item in tabla_ordenes.get_children():
                tabla_ordenes.delete(item)
            for fila in leer_ordenes(conexion):
                identificador, fecha, nombre_cliente, auto, placa_auto, estado, total = fila
                tabla_ordenes.insert("", "end", iid=str(identificador),
                                     values=(identificador, fecha, nombre_cliente, auto,
                                             placa_auto, estado, f"${total:,.0f}"))

        def mostrar_detalle():
            seleccion = tabla_ordenes.selection()
            if not seleccion:
                messagebox.showwarning("Orden", "Seleccione una orden.")
                return
            identificador = int(seleccion[0])
            orden = conexion.execute(
                "SELECT descripcion, telefono FROM ordenes WHERE id = ?", (identificador,)
            ).fetchone()
            lineas = [f"Teléfono: {orden[1] or 'No registrado'}",
                      f"Diagnóstico: {orden[0]}", ""]
            for tipo, nombre, cantidad, precio in detalle_de_orden(conexion, identificador):
                lineas.append(f"{tipo}: {nombre} x {cantidad} — ${precio*cantidad:,.0f}")
            messagebox.showinfo(f"Detalle orden #{identificador}", "\n".join(lineas))

        def cerrar_seleccionada():
            seleccion = tabla_ordenes.selection()
            if not seleccion:
                messagebox.showwarning("Cerrar orden", "Seleccione una orden.")
                return
            identificador = int(seleccion[0])
            if not messagebox.askyesno(
                "Cerrar orden", "Se descontarán los repuestos usados del inventario. ¿Continuar?"):
                return
            try:
                cerrar_orden(conexion, identificador)
            except ValueError as error:
                messagebox.showerror("No se pudo cerrar", str(error))
                return
            recargar_ordenes()
            recargar_productos()
            messagebox.showinfo("Orden", "Orden cerrada y repuestos descontados.")

        acciones_orden = ttk.Frame(marco)
        acciones_orden.pack(fill="x", pady=8)
        ttk.Button(acciones_orden, text="Ver detalle", command=mostrar_detalle).pack(side="left", padx=4)
        ttk.Button(acciones_orden, text="Cerrar orden", command=cerrar_seleccionada).pack(side="left", padx=4)
        ttk.Button(acciones_orden, text="Actualizar lista", command=recargar_ordenes).pack(
            side="left", padx=4)
        recargar_ordenes()

    botones = ttk.Frame(ventana)
    botones.pack(fill="x", padx=14, pady=5)
    acciones = [
        ("Guardar repuesto", guardar_desde_formulario),
        ("Buscar", buscar_desde_formulario),
        ("Ver todos", mostrar_filas),
        ("Stock bajo", mostrar_criticos),
        ("Valor total", mostrar_valor),
        ("Generar repuestos", generar_datos),
        ("Cargar selección", cargar_producto_seleccionado),
        ("Actualizar repuesto", actualizar_producto_seleccionado),
        ("Eliminar", borrar_producto),
        ("Gráficas", lambda: mostrar_graficas(
            datos["nombres"], datos["precios"], datos["stocks"], len(datos["nombres"])
        )),
        ("Servicios", ventana_servicios),
        ("Nueva orden", ventana_nueva_orden),
        ("Ver órdenes", ventana_ordenes),
    ]
    for posicion, (texto, accion) in enumerate(acciones):
        ttk.Button(botones, text=texto, command=accion).grid(
            row=posicion // 5, column=posicion % 5, padx=4, pady=4, sticky="ew")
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
