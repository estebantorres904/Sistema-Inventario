import math
import sqlite3
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from app.database import conectar_base_datos
from app.funciones import (
    buscar_codigo, calcular_valor_total, crear_indice,
    generar_productos, mostrar_graficas,
)
from app.productos import (
    TAMANO_PAGINA,
    actualizar_producto,
    leer_repuestos,
    contar_productos,
    contar_stock_bajo,
    datos_graficas,
    eliminar_producto,
    guardar_productos,
    leer_pagina_repuestos,
    leer_pagina_stock_bajo,
    obtener_repuesto,
)
from app.taller import (
    cancelar_orden,
    cerrar_orden,
    contar_ordenes,
    crear_cola_ordenes_abiertas,
    crear_orden,
    detalle_de_orden,
    guardar_servicio,
    leer_ordenes,
    leer_servicios,
)


def iniciar_interfaz():
    conexion = conectar_base_datos()
    cola_ordenes = crear_cola_ordenes_abiertas(conexion)
    pagina_productos = 0
    busqueda_actual = ""
    ver_stock_bajo = False

    ventana = tk.Tk()
    ventana.title("Taller mecánico - inventario y órdenes")
    ventana.geometry("1080x680")
    ventana.minsize(900, 600)
    ttk.Label(ventana, text="Taller mecánico", font=("Arial", 18, "bold")).pack(pady=(10, 2))
    ttk.Label(ventana, text="Repuestos, servicios y órdenes de reparación").pack(pady=(0, 6))

    formulario = ttk.LabelFrame(ventana, text="Repuesto")
    formulario.pack(fill="x", padx=12, pady=3)
    nombre_var, precio_var, stock_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
    codigo_var, compatibilidad_var, busqueda_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
    ttk.Label(formulario, text="Nombre:").grid(row=0, column=0, padx=5, pady=4, sticky="w")
    ttk.Entry(formulario, textvariable=nombre_var, width=25).grid(row=0, column=1, padx=5, pady=4)
    ttk.Label(formulario, text="Precio:").grid(row=0, column=2, padx=5, pady=4)
    ttk.Entry(formulario, textvariable=precio_var, width=14).grid(row=0, column=3, padx=5, pady=4, sticky="w")
    ttk.Label(formulario, text="Stock:").grid(row=0, column=4, padx=5, pady=4)
    ttk.Entry(formulario, textvariable=stock_var, width=9).grid(row=0, column=5, padx=5, pady=4, sticky="w")
    ttk.Label(formulario, text="Código:").grid(row=1, column=0, padx=5, pady=4, sticky="w")
    ttk.Entry(formulario, textvariable=codigo_var, width=25).grid(row=1, column=1, padx=5, pady=4)
    ttk.Label(formulario, text="Compatible con:").grid(row=1, column=2, padx=5, pady=4)
    ttk.Entry(formulario, textvariable=compatibilidad_var, width=50).grid(
        row=1, column=3, columnspan=3, padx=5, pady=4, sticky="ew")
    formulario.columnconfigure(5, weight=1)

    busqueda = ttk.Frame(ventana)
    busqueda.pack(fill="x", padx=12, pady=4)
    ttk.Label(busqueda, text="Buscar nombre, código o compatibilidad:").pack(side="left", padx=(0, 6))
    ttk.Entry(busqueda, textvariable=busqueda_var, width=32).pack(side="left")

    marco_tabla = ttk.Frame(ventana)
    marco_tabla.pack(fill="both", expand=True, padx=12, pady=4)
    columnas = ("id", "codigo", "nombre", "compatibilidad", "precio", "stock")
    tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings", height=12)
    for columna, titulo, ancho in [
        ("id", "ID", 45), ("codigo", "Código", 100), ("nombre", "Repuesto", 200),
        ("compatibilidad", "Vehículos compatibles", 260), ("precio", "Precio", 110),
        ("stock", "Stock", 70),
    ]:
        tabla.heading(columna, text=titulo)
        tabla.column(columna, width=ancho, anchor="center" if columna in ("id", "stock") else "w")
    tabla.column("precio", anchor="e")
    scroll = ttk.Scrollbar(marco_tabla, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scroll.set)
    tabla.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    estado_var = tk.StringVar()
    ttk.Label(ventana, textvariable=estado_var, anchor="w").pack(fill="x", padx=14)
    siguiente_orden_var = tk.StringVar()
    ttk.Label(ventana, textvariable=siguiente_orden_var, anchor="w").pack(fill="x", padx=14)

    def actualizar_siguiente_orden():
        if cola_ordenes:
            siguiente_orden_var.set(f"Siguiente orden por atender: #{cola_ordenes[0]}")
        else:
            siguiente_orden_var.set("Siguiente orden por atender: ninguna")

    marco_paginas = ttk.Frame(ventana)
    marco_paginas.pack(fill="x", padx=12)
    pagina_texto = tk.StringVar()
    etiqueta_pagina = ttk.Label(marco_paginas, textvariable=pagina_texto)
    etiqueta_pagina.pack(side="left", padx=5)

    def total_productos():
        if ver_stock_bajo:
            return contar_stock_bajo(conexion)
        return contar_productos(conexion, busqueda_actual)

    def mostrar_filas():
        nonlocal pagina_productos
        total = total_productos()
        paginas = max(1, (total + TAMANO_PAGINA - 1) // TAMANO_PAGINA)
        pagina_productos = min(max(pagina_productos, 0), paginas - 1)
        desplazamiento = pagina_productos * TAMANO_PAGINA
        if ver_stock_bajo:
            filas = leer_pagina_stock_bajo(conexion, TAMANO_PAGINA, desplazamiento)
        else:
            filas = leer_pagina_repuestos(
                conexion, TAMANO_PAGINA, desplazamiento, busqueda_actual
            )
        for elemento in tabla.get_children():
            tabla.delete(elemento)
        for identificador, codigo, nombre, compatibilidad, precio, stock in filas:
            tabla.insert(
                "", "end", iid=str(identificador),
                values=(identificador, codigo, nombre, compatibilidad, f"${precio:,.0f}", stock),
            )
        pagina_texto.set(f"Página {pagina_productos + 1} de {paginas} | {total} repuestos")
        modo = "Stock bajo" if ver_stock_bajo else "Inventario"
        estado_var.set(f"{modo}: mostrando {len(filas)} repuestos")

    def anterior():
        nonlocal pagina_productos
        pagina_productos -= 1
        mostrar_filas()

    def siguiente():
        nonlocal pagina_productos
        pagina_productos += 1
        mostrar_filas()

    ttk.Button(marco_paginas, text="Anterior", command=anterior).pack(side="right", padx=3)
    ttk.Button(marco_paginas, text="Siguiente", command=siguiente).pack(side="right", padx=3)

    def recargar_productos():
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
            messagebox.showerror("Datos incorrectos", "Revise precio y stock.")
            return
        try:
            guardar_productos(
                conexion, [nombre], [precio], [stock], [codigo],
                [compatibilidad_var.get().strip()],
            )
        except sqlite3.IntegrityError:
            messagebox.showerror("Código repetido", "Ya existe un repuesto con ese código.")
            return
        for variable in (nombre_var, precio_var, stock_var, codigo_var, compatibilidad_var):
            variable.set("")
        recargar_productos()
        messagebox.showinfo("Taller", "Repuesto guardado.")

    def buscar():
        nonlocal busqueda_actual, pagina_productos, ver_stock_bajo
        busqueda_actual = busqueda_var.get().strip()
        pagina_productos = 0
        ver_stock_bajo = False
        mostrar_filas()

    def mostrar_todos():
        nonlocal busqueda_actual, pagina_productos, ver_stock_bajo
        busqueda_actual = ""
        busqueda_var.set("")
        pagina_productos = 0
        ver_stock_bajo = False
        mostrar_filas()

    def mostrar_criticos():
        nonlocal busqueda_actual, pagina_productos, ver_stock_bajo
        busqueda_actual = ""
        pagina_productos = 0
        ver_stock_bajo = True
        mostrar_filas()
        if contar_stock_bajo(conexion) == 0:
            messagebox.showinfo("Stock bajo", "No hay repuestos con menos de 5 unidades.")

    def mostrar_valor():
        filas = datos_graficas(conexion)
        precios = [fila[1] for fila in filas]
        stocks = [fila[2] for fila in filas]
        valor = calcular_valor_total(precios, stocks, len(filas))
        # Con muchos registros convendría calcular el total con SUM en SQL.
        messagebox.showinfo(
            "Inventario",
            f"Repuestos registrados: {len(filas)}\nValor total: ${valor:,.0f}",
        )

    def generar_datos():
        cantidad = simpledialog.askinteger(
            "Datos de prueba", "¿Cuántos repuestos desea generar?", minvalue=1
        )
        if cantidad is None:
            return
        ultimo_id = conexion.execute("SELECT COALESCE(MAX(id), 0) FROM productos").fetchone()[0]
        nuevos = generar_productos(cantidad, ultimo_id)
        guardar_productos(conexion, *nuevos)
        mostrar_todos()
        messagebox.showinfo("Datos de prueba", f"Se agregaron {cantidad} repuestos.")

    def cargar_seleccion():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Editar", "Seleccione un repuesto de la tabla.")
            return
        fila = obtener_repuesto(conexion, int(seleccion[0]))
        if fila is None:
            return
        _, codigo, nombre, compatibilidad, precio, stock = fila
        nombre_var.set(nombre)
        precio_var.set(str(precio))
        stock_var.set(str(stock))
        codigo_var.set(codigo)
        compatibilidad_var.set(compatibilidad)

    def actualizar_seleccion():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Actualizar", "Seleccione un repuesto de la tabla.")
            return
        nombre, codigo = nombre_var.get().strip(), codigo_var.get().strip()
        if not nombre or not codigo:
            messagebox.showerror("Dato faltante", "Escriba el nombre y código.")
            return
        try:
            precio, stock = float(precio_var.get()), int(stock_var.get())
            if not math.isfinite(precio) or precio < 0 or stock < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos incorrectos", "Revise precio y stock.")
            return
        try:
            actualizar_producto(
                conexion, int(seleccion[0]), nombre, precio, stock, codigo,
                compatibilidad_var.get().strip(),
            )
        except sqlite3.IntegrityError:
            messagebox.showerror("Código repetido", "Ya existe un repuesto con ese código.")
            return
        recargar_productos()
        messagebox.showinfo("Taller", "Repuesto actualizado.")

    def borrar_seleccion():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Eliminar", "Seleccione un repuesto.")
            return
        if not messagebox.askyesno("Eliminar", "¿Desea eliminar el repuesto seleccionado?"):
            return
        try:
            eliminar_producto(conexion, int(seleccion[0]))
        except sqlite3.IntegrityError:
            messagebox.showerror("No se puede eliminar", "El repuesto aparece en una orden.")
            return
        recargar_productos()

    def ventana_servicios():
        dialogo = tk.Toplevel(ventana)
        dialogo.title("Servicios y mano de obra")
        dialogo.geometry("720x430")
        dialogo.transient(ventana)
        marco = ttk.Frame(dialogo, padding=10)
        marco.pack(fill="both", expand=True)
        tabla_servicios = ttk.Treeview(
            marco, columns=("nombre", "descripcion", "precio"), show="headings", height=10
        )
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
                tabla_servicios.insert(
                    "", "end", iid=str(identificador),
                    values=(nombre, descripcion, f"${precio:,.0f}"),
                )

        campos = ttk.LabelFrame(marco, text="Agregar servicio")
        campos.pack(fill="x", pady=8)
        nombre_servicio, descripcion_servicio, precio_servicio = (
            tk.StringVar(), tk.StringVar(), tk.StringVar()
        )
        ttk.Label(campos, text="Nombre").grid(row=0, column=0, padx=4, pady=5)
        ttk.Entry(campos, textvariable=nombre_servicio, width=22).grid(row=0, column=1, padx=4)
        ttk.Label(campos, text="Descripción").grid(row=0, column=2, padx=4)
        ttk.Entry(campos, textvariable=descripcion_servicio, width=28).grid(row=0, column=3, padx=4)
        ttk.Label(campos, text="Precio").grid(row=0, column=4, padx=4)
        ttk.Entry(campos, textvariable=precio_servicio, width=10).grid(row=0, column=5, padx=4)

        def agregar_servicio():
            try:
                precio = float(precio_servicio.get())
                if not nombre_servicio.get().strip() or not math.isfinite(precio) or precio < 0:
                    raise ValueError
                guardar_servicio(
                    conexion, nombre_servicio.get(), descripcion_servicio.get(), precio
                )
            except ValueError:
                messagebox.showerror("Datos incorrectos", "Escriba un nombre y precio válido.")
                return
            except sqlite3.IntegrityError:
                messagebox.showerror("Servicio repetido", "Ya existe un servicio con ese nombre.")
                return
            nombre_servicio.set("")
            descripcion_servicio.set("")
            precio_servicio.set("")
            recargar_servicios()

        ttk.Button(campos, text="Agregar", command=agregar_servicio).grid(row=0, column=6, padx=4)
        recargar_servicios()

    def ventana_nueva_orden():
        servicios = leer_servicios(conexion)
        indice_codigos = crear_indice(leer_repuestos(conexion))
        if not servicios:
            messagebox.showinfo("Servicios", "Agrega servicios y mano de obra primero.")
            ventana_servicios()
            return
        dialogo = tk.Toplevel(ventana)
        dialogo.title("Nueva orden de reparación")
        dialogo.geometry("820x680")
        dialogo.transient(ventana)
        marco = ttk.Frame(dialogo, padding=10)
        marco.pack(fill="both", expand=True)

        cliente, telefono, vehiculo, placa = (tk.StringVar() for _ in range(4))
        for fila, etiqueta, variable in [
            (0, "Cliente:", cliente), (1, "Teléfono:", telefono),
            (2, "Vehículo (marca/modelo/año):", vehiculo), (3, "Placa:", placa),
        ]:
            ttk.Label(marco, text=etiqueta).grid(row=fila, column=0, sticky="w", pady=3)
            ttk.Entry(marco, textvariable=variable, width=55).grid(
                row=fila, column=1, columnspan=2, sticky="ew", pady=3
            )
        ttk.Label(marco, text="Diagnóstico o trabajo solicitado:").grid(
            row=4, column=0, columnspan=3, sticky="w", pady=(6, 2)
        )
        descripcion = tk.Text(marco, height=3)
        descripcion.grid(row=5, column=0, columnspan=3, sticky="ew")

        ttk.Label(marco, text="Código del repuesto y cantidad:").grid(
            row=6, column=0, columnspan=3, sticky="w", pady=(8, 2)
        )
        codigo_repuesto = tk.StringVar()
        cantidad_repuesto = tk.StringVar(value="1")
        ttk.Entry(marco, textvariable=codigo_repuesto, width=22).grid(row=7, column=0, sticky="w")
        ttk.Label(marco, text="Cantidad").grid(row=7, column=1, sticky="w")
        ttk.Entry(marco, textvariable=cantidad_repuesto, width=8).grid(row=7, column=1, padx=(65, 0), sticky="w")
        partes = []
        historial_agregados = []
        tabla_partes = ttk.Treeview(
            marco, columns=("codigo", "nombre", "cantidad", "precio"),
            show="headings", height=5
        )
        for columna, titulo, ancho in [
            ("codigo", "Código", 110), ("nombre", "Repuesto", 330),
            ("cantidad", "Cantidad", 80), ("precio", "Precio", 100),
        ]:
            tabla_partes.heading(columna, text=titulo)
            tabla_partes.column(columna, width=ancho)
        tabla_partes.grid(row=8, column=0, columnspan=3, sticky="nsew", pady=4)

        def mostrar_partes():
            for item in tabla_partes.get_children():
                tabla_partes.delete(item)
            for identificador, unidades, codigo, nombre, precio in partes:
                tabla_partes.insert(
                    "", "end", iid=str(identificador),
                    values=(codigo, nombre, unidades, f"${precio:,.0f}"),
                )

        def agregar_parte():
            nonlocal indice_codigos
            fila = buscar_codigo(indice_codigos, codigo_repuesto.get())
            if fila is None:
                indice_codigos = crear_indice(leer_repuestos(conexion))
                fila = buscar_codigo(indice_codigos, codigo_repuesto.get())
            if fila is None:
                messagebox.showerror("Repuesto", "No se encontró ese código.")
                return
            try:
                cantidad = int(cantidad_repuesto.get())
                if cantidad < 1:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Cantidad", "Escriba un entero positivo.")
                return
            existente = next((parte for parte in partes if parte[0] == fila[0]), None)
            cantidad_total = cantidad + existente[1] if existente else cantidad
            if cantidad_total > fila[5]:
                messagebox.showerror(
                    "Stock",
                    f"Solo hay {fila[5]} unidades disponibles y ya agregaste "
                    f"{existente[1] if existente else 0}.",
                )
                return
            if existente:
                existente[1] = cantidad_total
            else:
                partes.append([fila[0], cantidad, fila[1], fila[2], fila[4]])
            historial_agregados.append((fila[0], cantidad))
            mostrar_partes()

        def quitar_parte():
            seleccion = tabla_partes.selection()
            if not seleccion:
                return
            identificador = int(seleccion[0])
            partes[:] = [parte for parte in partes if parte[0] != identificador]
            historial_agregados[:] = [
                agregado for agregado in historial_agregados if agregado[0] != identificador
            ]
            tabla_partes.delete(seleccion[0])

        def deshacer_ultimo_agregado():
            if not historial_agregados:
                messagebox.showinfo("Deshacer", "No hay repuestos agregados para deshacer.")
                return
            identificador, cantidad = historial_agregados.pop()
            for parte in partes:
                if parte[0] == identificador:
                    parte[1] -= cantidad
                    if parte[1] <= 0:
                        partes.remove(parte)
                    break
            mostrar_partes()

        fila_botones = ttk.Frame(marco)
        fila_botones.grid(row=9, column=0, columnspan=3, sticky="w")
        ttk.Button(fila_botones, text="Agregar repuesto", command=agregar_parte).pack(
            side="left", padx=3)
        ttk.Button(fila_botones, text="Quitar seleccionado", command=quitar_parte).pack(
            side="left", padx=3)
        ttk.Button(fila_botones, text="Deshacer último", command=deshacer_ultimo_agregado).pack(
            side="left", padx=3)

        ttk.Label(marco, text="Servicios y mano de obra:").grid(
            row=10, column=0, columnspan=3, sticky="w", pady=(7, 2)
        )
        lista_servicios = tk.Listbox(marco, selectmode="multiple", height=6, exportselection=False)
        for _, nombre, _, precio in servicios:
            lista_servicios.insert("end", f"{nombre} — ${precio:,.0f}")
        lista_servicios.grid(row=11, column=0, columnspan=3, sticky="nsew")

        def crear_desde_formulario():
            servicios_ids = [servicios[pos][0] for pos in lista_servicios.curselection()]
            try:
                orden_id = crear_orden(
                    conexion, cliente.get(), telefono.get(), vehiculo.get(), placa.get(),
                    descripcion.get("1.0", "end").strip(),
                    [(parte[0], parte[1]) for parte in partes], servicios_ids,
                    cola=cola_ordenes,
                )
            except ValueError as error:
                messagebox.showerror("Orden", str(error))
                return
            total = conexion.execute(
                "SELECT SUM(cantidad * precio_unitario) FROM detalle_orden WHERE orden_id = ?",
                (orden_id,),
            ).fetchone()[0]
            recargar_productos()
            actualizar_siguiente_orden()
            messagebox.showinfo(
                "Orden creada",
                f"Orden #{orden_id}, total ${total:,.0f}. "
                "Los repuestos ya se descontaron del stock.",
            )
            dialogo.destroy()

        ttk.Button(marco, text="Crear orden", command=crear_desde_formulario).grid(
            row=12, column=0, pady=8, sticky="w"
        )
        marco.columnconfigure(1, weight=1)
        marco.columnconfigure(2, weight=1)
        marco.rowconfigure(8, weight=1)
        marco.rowconfigure(11, weight=1)

    def ventana_ordenes():
        pagina_orden = 0
        dialogo = tk.Toplevel(ventana)
        dialogo.title("Órdenes de reparación")
        dialogo.geometry("900x500")
        dialogo.transient(ventana)
        marco = ttk.Frame(dialogo, padding=8)
        marco.pack(fill="both", expand=True)
        columnas = ("id", "fecha", "cliente", "vehiculo", "placa", "estado", "total")
        tabla_ordenes = ttk.Treeview(marco, columns=columnas, show="headings", height=13)
        for columna, titulo, ancho in [
            ("id", "Orden", 55), ("fecha", "Fecha", 145), ("cliente", "Cliente", 145),
            ("vehiculo", "Vehículo", 170), ("placa", "Placa", 80),
            ("estado", "Estado", 85), ("total", "Total", 90),
        ]:
            tabla_ordenes.heading(columna, text=titulo)
            tabla_ordenes.column(columna, width=ancho)
        tabla_ordenes.pack(fill="both", expand=True)
        pagina_orden_texto = tk.StringVar()
        ttk.Label(marco, textvariable=pagina_orden_texto).pack(side="left")

        def recargar_ordenes():
            nonlocal pagina_orden
            total = contar_ordenes(conexion)
            paginas = max(1, (total + TAMANO_PAGINA - 1) // TAMANO_PAGINA)
            pagina_orden = min(max(pagina_orden, 0), paginas - 1)
            for item in tabla_ordenes.get_children():
                tabla_ordenes.delete(item)
            filas = leer_ordenes(conexion, TAMANO_PAGINA, pagina_orden * TAMANO_PAGINA)
            for fila in filas:
                identificador, fecha, nombre_cliente, auto, placa_auto, estado, total_orden = fila
                tabla_ordenes.insert(
                    "", "end", iid=str(identificador),
                    values=(identificador, fecha, nombre_cliente, auto, placa_auto,
                            estado, f"${total_orden:,.0f}"),
                )
            pagina_orden_texto.set(f"Página {pagina_orden + 1} de {paginas} | {total} órdenes")

        def anterior_orden():
            nonlocal pagina_orden
            pagina_orden -= 1
            recargar_ordenes()

        def siguiente_orden():
            nonlocal pagina_orden
            pagina_orden += 1
            recargar_ordenes()

        def mostrar_detalle():
            seleccion = tabla_ordenes.selection()
            if not seleccion:
                messagebox.showwarning("Orden", "Seleccione una orden.")
                return
            orden_id = int(seleccion[0])
            orden = conexion.execute(
                "SELECT descripcion, telefono FROM ordenes WHERE id = ?", (orden_id,)
            ).fetchone()
            lineas = [f"Teléfono: {orden[1] or 'No registrado'}",
                      f"Diagnóstico: {orden[0]}", ""]
            for tipo, nombre, cantidad, precio in detalle_de_orden(conexion, orden_id):
                lineas.append(f"{tipo}: {nombre} x {cantidad} — ${precio*cantidad:,.0f}")
            messagebox.showinfo(f"Orden #{orden_id}", "\n".join(lineas))

        def finalizar_orden():
            seleccion = tabla_ordenes.selection()
            if not seleccion:
                messagebox.showwarning("Orden", "Seleccione una orden.")
                return
            try:
                cerrar_orden(conexion, int(seleccion[0]), cola_ordenes)
            except ValueError as error:
                messagebox.showerror("Orden", str(error))
                return
            actualizar_siguiente_orden()
            recargar_ordenes()

        def cancelar_orden_ui():
            seleccion = tabla_ordenes.selection()
            if not seleccion:
                messagebox.showwarning("Orden", "Seleccione una orden.")
                return
            if not messagebox.askyesno(
                "Cancelar orden", "Se devolverán al inventario los repuestos de esta orden. ¿Continuar?"
            ):
                return
            try:
                cancelar_orden(conexion, int(seleccion[0]), cola_ordenes)
            except ValueError as error:
                messagebox.showerror("Orden", str(error))
                return
            actualizar_siguiente_orden()
            recargar_ordenes()
            recargar_productos()

        acciones = ttk.Frame(marco)
        acciones.pack(fill="x", pady=6)
        ttk.Button(acciones, text="Anterior", command=anterior_orden).pack(side="left", padx=3)
        ttk.Button(acciones, text="Siguiente", command=siguiente_orden).pack(side="left", padx=3)
        ttk.Button(acciones, text="Ver detalle", command=mostrar_detalle).pack(side="left", padx=3)
        ttk.Button(acciones, text="Cerrar orden", command=finalizar_orden).pack(side="left", padx=3)
        ttk.Button(acciones, text="Cancelar orden", command=cancelar_orden_ui).pack(side="left", padx=3)
        recargar_ordenes()

    def abrir_graficas():
        filas_grafica = datos_graficas(conexion)
        mostrar_graficas(
            [fila[0] for fila in filas_grafica],
            [fila[1] for fila in filas_grafica],
            [fila[2] for fila in filas_grafica],
            len(filas_grafica),
        )

    acciones = [
        ("Guardar repuesto", guardar_desde_formulario),
        ("Buscar", buscar),
        ("Ver todos", mostrar_todos),
        ("Stock bajo", mostrar_criticos),
        ("Valor total", mostrar_valor),
        ("Generar repuestos", generar_datos),
        ("Cargar selección", cargar_seleccion),
        ("Actualizar repuesto", actualizar_seleccion),
        ("Eliminar", borrar_seleccion),
        ("Gráficas", abrir_graficas),
        ("Servicios", ventana_servicios),
        ("Nueva orden", ventana_nueva_orden),
        ("Ver órdenes", ventana_ordenes),
    ]
    marco_botones = ttk.Frame(ventana)
    marco_botones.pack(fill="x", padx=12, pady=4)
    for posicion, (texto, accion) in enumerate(acciones):
        ttk.Button(marco_botones, text=texto, command=accion).grid(
            row=posicion // 5, column=posicion % 5, padx=3, pady=3, sticky="ew"
        )
    for columna in range(5):
        marco_botones.columnconfigure(columna, weight=1)

    def cerrar_ventana():
        conexion.close()
        ventana.destroy()

    ventana.protocol("WM_DELETE_WINDOW", cerrar_ventana)
    mostrar_filas()
    actualizar_siguiente_orden()
    ventana.mainloop()


if __name__ == "__main__":
    iniciar_interfaz()
