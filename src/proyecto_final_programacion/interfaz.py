"""Interfaz gráfica del sistema de arriendo de equipamiento deportivo."""

import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

from matplotlib import pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from proyecto_final_programacion import consultas, graficos, servicios
from proyecto_final_programacion.crear_tablas import crear_tablas


def mostrar_error(error):
    """Muestra un mensaje de error al usuario."""
    messagebox.showerror("Error", str(error))



def crear_pestana(notebook, titulo):
    tab = ttk.Frame(notebook)
    notebook.add(tab, text=titulo)
    return tab


def crear_marco(parent, titulo, expandir=False):
    marco = ttk.LabelFrame(parent, text=titulo)
    marco.pack(fill="both" if expandir else "x", expand=expandir, padx=8, pady=8)
    return marco


def crear_formulario(tab, titulo):
    marco = crear_marco(tab, titulo)
    marco.columnconfigure(1, weight=1)
    return marco


def crear_campo(marco, texto, fila, valor=""):
    ttk.Label(marco, text=texto).grid(
        row=fila,
        column=0,
        sticky="w",
        padx=4,
        pady=4)

    variable = tk.StringVar(value=valor)
    entrada = ttk.Entry(marco, textvariable=variable)
    entrada.grid(row=fila, column=1, sticky="ew", padx=4, pady=4)
    return variable, entrada


def crear_combo(marco, texto, fila, opciones=()):
    ttk.Label(marco, text=texto).grid(
        row=fila,
        column=0,
        sticky="w",
        padx=4,
        pady=4)

    combo = ttk.Combobox(marco, values=opciones, state="readonly")
    combo.grid(row=fila, column=1, sticky="ew", padx=4, pady=4)
    if opciones:
        combo.current(0)
    return combo


def recargar_combo(combo, opciones):
    seleccion = combo.get()
    combo["values"] = tuple(opciones)
    if seleccion in opciones:
        combo.set(seleccion)
    elif opciones:
        combo.current(0)
    else:
        combo.set("")


def crear_botones(marco, fila, botones):
    for columna, (texto, funcion) in enumerate(botones):
        ttk.Button(marco, text=texto, command=funcion).grid(
            row=fila, column=columna, padx=4, pady=8
        )


def crear_tabla(tab, titulo, columnas, centradas=("id",), resto=None):
    marco = crear_marco(tab, titulo, expandir=True)
    tree = ttk.Treeview(marco, columns=tuple(columnas), show="headings")
    for columna, (texto, ancho) in columnas.items():
        tree.heading(columna, text=texto)
        tree.column(columna, width=ancho)
        if columna in centradas:
            tree.column(columna, anchor="center")
        elif resto is not None:
            tree.column(columna, anchor=resto)
    scroll = ttk.Scrollbar(marco, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return tree


def llenar_tabla(tree, filas):
    for item in tree.get_children():
        tree.delete(item)
    for fila in filas:
        tree.insert("", "end", values=fila)


def obtener_id_seleccionado(tree):
    seleccion = tree.selection()
    if not seleccion:
        raise ValueError("Selecciona un registro de la tabla")
    return int(tree.item(seleccion[0], "values")[0])


def confirmar_operacion(tree, mensaje, operacion, refrescar):
    try:
        identificador = obtener_id_seleccionado(tree)
        if not messagebox.askyesno("Confirmar", mensaje):
            return
        operacion(identificador)
    except ValueError as error:
        mostrar_error(error)
        return
    refrescar()


def actualizar_al_entrar(notebook, tab, refrescar):
    def al_cambiar_pestana(_evento):
        if notebook.select() == str(tab):
            tab.after_idle(refrescar)

    notebook.bind("<<NotebookTabChanged>>", al_cambiar_pestana, add="+")


def configurar_placeholder(entry, variable, texto):
    restablecer_placeholder(entry, variable, texto)

    def al_enfocar(_evento):
        if variable.get() == texto:
            variable.set("")
            entry.configure(foreground="black")

    def al_desenfocar(_evento):
        if not variable.get().strip():
            restablecer_placeholder(entry, variable, texto)

    entry.bind("<FocusIn>", al_enfocar)
    entry.bind("<FocusOut>", al_desenfocar)


def valor_campo(variable, placeholder):
    valor = variable.get().strip()
    return "" if valor == placeholder else valor


def restablecer_placeholder(entry, variable, texto):
    variable.set(texto)
    entry.configure(foreground="grey")


def crear_marco_con_scroll(parent):
    canvas = tk.Canvas(parent, highlightthickness=0)
    scroll = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    contenido = ttk.Frame(canvas)
    ventana = canvas.create_window((0, 0), window=contenido, anchor="nw")

    def al_configurar_contenido(_evento):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def al_configurar_canvas(evento):
        canvas.itemconfig(ventana, width=evento.width)

    def al_usar_rueda(evento):
        canvas.yview_scroll(int(-evento.delta / 120), "units")

    contenido.bind("<Configure>", al_configurar_contenido)
    canvas.bind("<Configure>", al_configurar_canvas)
    canvas.bind("<MouseWheel>", al_usar_rueda)
    canvas.configure(yscrollcommand=scroll.set)
    canvas.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return contenido


def construir_tab_categorias(notebook):
    tab = crear_pestana(notebook, "Categorias")
    form = crear_formulario(tab, "Datos de la categoria")
    nombre, _ = crear_campo(form, "Nombre:", 0)
    descripcion, _ = crear_campo(form, "Descripcion:", 1)
    tree = crear_tabla(tab, "Categorías registradas", {
        "id": ("ID", 50), "nombre": ("Nombre", 180),
        "descripcion": ("Descripción", 260),
    })

    def refrescar():
        try:
            categorias = servicios.obtener_categoria()
        except ValueError:
            categorias = []
        filas = [(c.id, c.nombre, c.descripcion or "") for c in categorias]
        llenar_tabla(tree, filas)

    def crear():
        try:
            servicios.crear_categoria(nombre.get(), descripcion.get())
        except ValueError as error:
            mostrar_error(error)
            return
        nombre.set("")
        descripcion.set("")
        refrescar()

    def actualizar():
        try:
            servicios.actualizar_categoria(
                obtener_id_seleccionado(tree), nombre.get(), descripcion.get()
            )
        except ValueError as error:
            mostrar_error(error)
            return
        refrescar()

    def eliminar():
        confirmar_operacion(tree, "¿Eliminar la categoría seleccionada?", servicios.eliminar_categoria, refrescar)

    crear_botones(form, 2, [("Crear", crear), ("Actualizar", actualizar), ("Eliminar", eliminar)])
    refrescar()
    return tab


def construir_tab_equipos(notebook):
    tab = crear_pestana(notebook, "Equipos")
    form = crear_formulario(tab, "Datos del equipo")
    nombre, _ = crear_campo(form, "Nombre:", 0)
    combo_categoria = crear_combo(form, "Categoria:", 1)
    precio, _ = crear_campo(form, "Precio diario:", 2)
    stock_total, _ = crear_campo(form, "Stock total:", 3)
    combo_tipo = crear_combo(form, "Tipo:", 4, ("futbol", "tenis", "golf", "fitness"))
    ids_por_nombre = {}
    nombres_por_id = {}
    tree = crear_tabla(tab, "Equipos registrados", {
        "id": ("ID", 45), "nombre": ("Nombre", 140), "categoria": ("Categoría", 120),
        "precio": ("Precio/día", 90), "total": ("Stock total", 90),
        "disponible": ("Disponible", 90), "tipo": ("Tipo", 100),
    })

    def recargar_categorias():
        try:
            categorias = servicios.obtener_categoria()
        except ValueError:
            categorias = []
        ids_por_nombre.clear()
        nombres_por_id.clear()
        for categoria in categorias:
            ids_por_nombre[categoria.nombre] = categoria.id
            nombres_por_id[categoria.id] = categoria.nombre
        recargar_combo(combo_categoria, ids_por_nombre)

    def refrescar():
        recargar_categorias()
        try:
            equipos = servicios.obtener_todos_equipos()
        except ValueError:
            equipos = []
        filas = []
        for equipo in equipos:
            filas.append((equipo.id, equipo.nombre,
        nombres_por_id.get(equipo.categoria_id, equipo.categoria_id),
        equipo.precio_diario, equipo.stock_total,
        equipo.stock_disponible, equipo.tipo))
        llenar_tabla(tree, filas)

    def datos_equipo():
        if not ids_por_nombre:
            raise ValueError("Primero crea una categoría")
        return (nombre.get(), ids_por_nombre[combo_categoria.get()],
                float(precio.get()), int(stock_total.get()), combo_tipo.get())

    def crear():
        try:
            servicios.crear_equipo(*datos_equipo())
        except (ValueError, KeyError) as error:
            mostrar_error(error)
            return
        nombre.set("")
        precio.set("")
        stock_total.set("")
        refrescar()

    def actualizar():
        try:
            servicios.actualizar_equipo(obtener_id_seleccionado(tree), *datos_equipo())
        except (ValueError, KeyError) as error:
            mostrar_error(error)
            return
        refrescar()

    def eliminar():
        confirmar_operacion(tree, "¿Eliminar el equipo seleccionado?", servicios.eliminar_equipo, refrescar)

    crear_botones(form, 5, [("Crear", crear), ("Actualizar", actualizar), ("Eliminar", eliminar)])
    ttk.Button(form, text="Actualizar categorías", command=recargar_categorias).grid(
        row=6, column=0, columnspan=3, sticky="ew", padx=4, pady=8
    )
    actualizar_al_entrar(notebook, tab, refrescar)
    refrescar()
    return tab


def construir_tab_clientes(notebook):
    tab = crear_pestana(notebook, "Clientes")
    form = crear_formulario(tab, "Datos del cliente")
    nombre, _ = crear_campo(form, "Nombre:", 0)
    correo, entrada_correo = crear_campo(form, "Correo:", 1)
    telefono, entrada_telefono = crear_campo(form, "Teléfono:", 2)
    placeholder_correo = "ejemplo@correo.com"
    placeholder_telefono = "+56 9 1234 5678"
    configurar_placeholder(entrada_correo, correo, placeholder_correo)
    configurar_placeholder(entrada_telefono, telefono, placeholder_telefono)
    tree = crear_tabla(tab, "Clientes registrados", {
        "id": ("ID", 50), "nombre": ("Nombre", 180),
        "correo": ("Correo", 220), "telefono": ("Teléfono", 140),
    })

    def refrescar():
        try:
            clientes = servicios.obtener_clientes()
        except ValueError:
            clientes = []
        filas = [(c.id, c.nombre, c.correo, c.telefono or "") for c in clientes]
        llenar_tabla(tree, filas)

    def datos_cliente():
        return (nombre.get(), valor_campo(correo, placeholder_correo),
                valor_campo(telefono, placeholder_telefono))

    def limpiar_formulario():
        nombre.set("")
        restablecer_placeholder(entrada_correo, correo, placeholder_correo)
        restablecer_placeholder(entrada_telefono, telefono, placeholder_telefono)

    def crear():
        try:
            servicios.crear_cliente(*datos_cliente())
        except ValueError as error:
            mostrar_error(error)
            return
        limpiar_formulario()
        refrescar()

    def actualizar():
        try:
            servicios.actualizar_cliente(obtener_id_seleccionado(tree), *datos_cliente())
        except ValueError as error:
            mostrar_error(error)
            return
        limpiar_formulario()
        refrescar()

    def eliminar():
        confirmar_operacion(tree, "¿Eliminar el cliente seleccionado?", servicios.eliminar_cliente, refrescar)

    crear_botones(form, 3, [("Crear", crear), 
                            ("Actualizar", actualizar), 
                            ("Eliminar", eliminar)])
    refrescar()
    return tab


def construir_tab_arriendos(notebook):
    tab = crear_pestana(notebook, "Arriendos")
    form = crear_formulario(tab, "Registrar arriendo")
    combo_equipo = crear_combo(form, "Equipo:", 0)
    combo_cliente = crear_combo(form, "Cliente:", 1)
    fecha_inicio, _ = crear_campo(form, "Fecha inicio:", 2, date.today().isoformat())
    fecha_fin, _ = crear_campo(form, "Fecha fin prevista:", 3, (date.today() + timedelta(days=7)).isoformat())
    cantidad, _ = crear_campo(form, "Cantidad:", 4, "1")
    ids_equipo_por_nombre = {}
    ids_cliente_por_texto = {}
    columnas = {
        "id": ("ID", 45), "equipo_id": ("Equipo ID", 80), "cliente_id": ("Cliente ID", 85),
        "inicio": ("Inicio", 100), "fin_prevista": ("Fin prevista", 105),
        "cantidad": ("Cantidad", 80), "estado": ("Estado", 90), "devolucion": ("Devolución", 105),
    }
    centradas = ("id", "cantidad", "estado")
    tree_activos = crear_tabla(tab, "Arriendos activos", columnas, centradas, "w")
    tree_historial = crear_tabla(tab, "Historial de arriendos", columnas, centradas, "w")

    def recargar_listas():
        equipos = consultas.equipos_disponibles()
        try:
            clientes = servicios.obtener_clientes()
        except ValueError:
            clientes = []
        ids_equipo_por_nombre.clear()
        ids_cliente_por_texto.clear()
        for equipo in equipos:
            ids_equipo_por_nombre[equipo.nombre] = equipo.id
        for cliente in clientes:
            texto = f"{cliente.nombre} ({cliente.correo})"
            ids_cliente_por_texto[texto] = cliente.id
        recargar_combo(combo_equipo, ids_equipo_por_nombre)
        recargar_combo(combo_cliente, ids_cliente_por_texto)

    def valores_arriendo(arriendo):
        devolucion = arriendo.fecha_devolucion.isoformat() if arriendo.fecha_devolucion else ""
        return (arriendo.id, arriendo.equipo_id, arriendo.cliente_id,
                arriendo.fecha_inicio.isoformat(), arriendo.fecha_fin_prevista.isoformat(),
                arriendo.cantidad, arriendo.estado, devolucion)

    def refrescar():
        recargar_listas()
        llenar_tabla(tree_activos, [valores_arriendo(a) for a in consultas.arriendos_activos()])
        llenar_tabla(tree_historial, [valores_arriendo(a) for a in consultas.historial_arriendos()])

    def refrescar_y_graficos():
        refrescar()
        notebook.event_generate("<<GraficosActualizar>>")

    def registrar():
        try:
            if not ids_equipo_por_nombre or not ids_cliente_por_texto:
                raise ValueError("Primero crea equipos y clientes")
            servicios.registrar_arriendo(
                ids_equipo_por_nombre[combo_equipo.get()], ids_cliente_por_texto[combo_cliente.get()],
                fecha_inicio.get(), fecha_fin.get(), int(cantidad.get())
            )
        except (ValueError, KeyError) as error:
            mostrar_error(error)
            return
        cantidad.set("1")
        refrescar_y_graficos()

    def devolver():
        confirmar_operacion(tree_activos, 
                            "¿Registrar la devolución del arriendo seleccionado?", 
                            servicios.registrar_devolucion, refrescar_y_graficos)

    crear_botones(form, 5, [("Registrar arriendo", registrar),
                            ("Devolver seleccionado", devolver), 
                            ("Actualizar listas", recargar_listas)])
    actualizar_al_entrar(notebook, tab, refrescar)
    refrescar()
    return tab


def construir_tab_graficos(notebook):
    tab = crear_pestana(notebook, "Gráficos")
    contenido = crear_marco_con_scroll(tab)
    marco_categorias = crear_marco(contenido, "Arriendos por categoría")
    marco_equipos = crear_marco(contenido, "Equipos con más arriendos")
    graficos_config = [
        (marco_categorias, graficos.grafico_arriendos_por_categoria, consultas.arriendos_por_categoria),
        (marco_equipos, graficos.grafico_equipos_mas_arrendados, consultas.equipos_mas_arrendados),
    ]
    figuras = []

    def refrescar():
        for figura, canvas in figuras:
            canvas.get_tk_widget().destroy()
            plt.close(figura)
        figuras.clear()
        for marco, crear_grafico, consultar in graficos_config:
            figura = crear_grafico(consultar())
            canvas = FigureCanvasTkAgg(figura, master=marco)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            figuras.append((figura, canvas))

    boton = ttk.Button(contenido, text="Actualizar gráficos", command=refrescar)
    boton.pack(before=marco_categorias, anchor="ne", padx=8, pady=(8, 0))

    def al_actualizar_graficos(_evento):
        tab.after_idle(refrescar)

    actualizar_al_entrar(notebook, tab, refrescar)
    notebook.bind("<<GraficosActualizar>>", al_actualizar_graficos, add="+")
    refrescar()
    return tab


def main():
    crear_tablas()
    app = tk.Tk()
    app.title("Arriendo de equipamiento deportivo")
    app.geometry("900x650")
    notebook = ttk.Notebook(app)
    notebook.pack(fill="both", expand=True)

    construir_tab_graficos(notebook)
    construir_tab_categorias(notebook)
    construir_tab_equipos(notebook)
    construir_tab_clientes(notebook)
    construir_tab_arriendos(notebook)
    app.mainloop()


if __name__ == "__main__":
    main()