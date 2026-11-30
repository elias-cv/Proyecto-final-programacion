from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .conexion import Session
from .fabrica import obtener_fabrica
from .modelos import Arriendo, Categoria, Cliente, Equipo


def crear_categoria(cat_nombre: str, cat_descripcion: str):
    if cat_nombre.strip() == "":
        raise ValueError("El campo nombre no puede estar vacio")

    try:
        with Session.begin() as session:
            nueva_categoria = Categoria(nombre = cat_nombre, descripcion = cat_descripcion)
            session.add(nueva_categoria)
            return nueva_categoria
    except IntegrityError as error:
        raise ValueError("Ya existe una categoria con ese nombre") from error

def obtener_categoria():
    with Session() as session:
        categorias = session.scalars(select(Categoria)).all()
        if not categorias:
            raise ValueError("Aun no hay categorias creadas o disponibles")
        return categorias

def obtener_categoria_id(id_categoria):
    with Session() as session:
        categoria = session.get(Categoria, id_categoria)

        if categoria is None:
            raise ValueError("No hay categorias disponibles para entregar")

        return categoria

def actualizar_categoria(id_cat: int, cat_nombre: str, cat_descripcion: str):
    if cat_nombre.strip() == "":
        raise ValueError("El campo nombre debe tener caracteres")

    try:
        with Session.begin() as session:
            categoria = session.get(Categoria, id_cat)

            if categoria is None:
                raise ValueError("Error categoria no existe")

            categoria.nombre = cat_nombre
            categoria.descripcion = cat_descripcion
            return categoria
    except IntegrityError as error:
        raise ValueError("Ya existe una categoria con ese nombre") from error

def eliminar_categoria(id_cat):
    try:
        with Session.begin() as session:
            categoria = session.get(Categoria, id_cat)

            if categoria is None:
                raise ValueError("esta categoria no existe o no esta disponible")

            session.delete(categoria)
    except IntegrityError as error:
        raise ValueError("No se puede eliminar: la categoria tiene equipos asociados") from error

def crear_equipo(eq_nombre: str, id_categoria, eq_precio_dia: float, eq_stock_total: int, eq_tipo: str):
    if eq_nombre.strip() == "":
        raise ValueError("El nombre debe tener caracteres")
    if eq_precio_dia <= 0:
        raise ValueError("El precio diario debe ser > 0")
    if eq_stock_total < 0:
        raise ValueError("El stock total debe ser 0 o mayor a 0")

    fabrica = obtener_fabrica(eq_tipo)
    nuevo_equipo = fabrica.crear(
        eq_nombre,
        id_categoria,
        eq_precio_dia,
        eq_stock_total,
    )

    try:
        with Session.begin() as session:
            if session.get(Categoria, id_categoria) is None:
                raise ValueError("La categoria no existe")
            session.add(nuevo_equipo)
            return nuevo_equipo
    except IntegrityError as error:
        raise ValueError("Ya existe un Equipo con ese nombre") from error

def obtener_todos_equipos():
    with Session() as session:
        obtener_equipos = session.scalars(select(Equipo)).all()
        if not obtener_equipos:
            raise ValueError("No hay equipos disponobles")
        return obtener_equipos

def obtener_equipo_id(id_equipo):
    with Session() as session:
        buscar_equipo_id = session.get(Equipo, id_equipo)
        if buscar_equipo_id is None:
            raise ValueError("No existe un equipo con ese ID")
        return buscar_equipo_id

def actualizar_equipo(id_equipo, eq_nombre: str, id_categoria, eq_precio_dia: float, eq_stock_total: int, eq_tipo: str):
    if eq_nombre.strip() == "":
        raise ValueError("El nombre debe tener caracteres")
    if eq_precio_dia <= 0:
        raise ValueError("El precio diario debe ser > 0")
    if eq_stock_total < 0:
        raise ValueError("El stock total debe ser 0 o mayor a 0")

    try:
        with Session.begin() as session:
            equipo = session.get(Equipo, id_equipo)

            if equipo is None:
                raise ValueError("No existe un equipo con ese ID")

            if session.get(Categoria, id_categoria) is None:
                raise ValueError("La categoria no existe")

            diferencia = eq_stock_total - equipo.stock_total
            nuevo_disponible = equipo.stock_disponible + diferencia
            if nuevo_disponible < 0:
                raise ValueError("No se puede bajar el stock total: hay unidades arrendadas")

            equipo.nombre = eq_nombre
            equipo.categoria_id = id_categoria
            equipo.precio_diario = eq_precio_dia
            equipo.stock_total = eq_stock_total
            equipo.stock_disponible = nuevo_disponible
            equipo.tipo = eq_tipo
            return equipo
    except IntegrityError as error:
        raise ValueError("Ya existe un Equipo con ese nombre") from error


def eliminar_equipo(id_equipo):
    try:
        with Session.begin() as session:
            equipo = session.get(Equipo, id_equipo)

            if equipo is None:
                raise ValueError("Este equipo no existe")

            session.delete(equipo)
    except IntegrityError as error:
        raise ValueError("No se puede eliminar: el equipo tiene arriendos asociados") from error

def crear_cliente(cl_nombre: str, cl_correo: str, cl_telefono: str):
    if cl_nombre.strip() == "":
        raise ValueError("El nombre debe tener caracteres")
    if cl_correo.strip() == "":
        raise ValueError("El correo no puede estar vacío")
    if cl_correo.count("@") != 1:
        raise ValueError("El correo debe tener un solo @")
    if "@gmail.com" not in cl_correo:
        raise ValueError("El correo debe tener una estructura @gmail.com")

    telefono = cl_telefono.replace(" ", "")

    if telefono:
        if not telefono.startswith("+569"):
            raise ValueError("El teléfono debe comenzar con +569")

        if len(telefono) != 12:
            raise ValueError("El teléfono debe contener 11 dígitos y el signo +")

        if not telefono[1:].isdigit():
            raise ValueError("El teléfono no puede contener letras")

    try:
        with Session.begin() as session:
            nuevo_cliente = Cliente(
                nombre = cl_nombre,
                correo = cl_correo,
                telefono = cl_telefono,
            )
            session.add(nuevo_cliente)
            return nuevo_cliente
    except IntegrityError as error:
        raise ValueError("Ya existe un cliente con ese correo") from error


def obtener_clientes():
    with Session() as session:
        obtener_clientes = session.scalars(select(Cliente)).all()
        if not obtener_clientes:
            raise ValueError("No hay clientes disponibles")
        return obtener_clientes


def obtener_cliente_id(id_cliente):
    with Session() as session:
        buscar_cliente_id = session.get(Cliente, id_cliente)
        if buscar_cliente_id is None:
            raise ValueError("No existe un cliente con ese ID")
        return buscar_cliente_id


def actualizar_cliente(id_cliente, cl_nombre: str, cl_correo: str, cl_telefono: str):
    if cl_nombre.strip() == "":
        raise ValueError("El nombre debe tener caracteres")
    if cl_correo.strip() == "":
        raise ValueError("El correo no puede estar vacío")
    if cl_correo.count("@") != 1:
        raise ValueError("El correo debe tener un solo @")

    if "@gmail.com" not in cl_correo:
        raise ValueError("El correo debe tener una estructura @gmail.com")

    telefono = cl_telefono.replace(" ", "")

    if telefono:
        if not telefono.startswith("+569"):
            raise ValueError("El teléfono debe comenzar con +569")

        if len(telefono) != 12:
            raise ValueError("El teléfono debe contener 11 dígitos y el signo +")

        if not telefono[1:].isdigit():
            raise ValueError("El teléfono no puede contener letras")

    try:
        with Session.begin() as session:
            cliente = session.get(Cliente, id_cliente)

            if cliente is None:
                raise ValueError("No existe un cliente con ese ID")

            cliente.nombre = cl_nombre
            cliente.correo = cl_correo
            cliente.telefono = cl_telefono
            return cliente
    except IntegrityError as error:
        raise ValueError("Ya existe un cliente con ese correo") from error


def eliminar_cliente(id_cliente):
    try:
        with Session.begin() as session:
            cliente = session.get(Cliente, id_cliente)

            if cliente is None:
                raise ValueError("Este cliente no existe")

            session.delete(cliente)
    except IntegrityError as error:
        raise ValueError("No se puede eliminar: el cliente tiene arriendos asociados") from error

def registrar_arriendo(id_equipo, id_cliente, fecha_inicio, fecha_fin_prevista, cantidad: int):
    try:
        fecha_inicio = date.fromisoformat(fecha_inicio)
        fecha_fin_prevista = date.fromisoformat(fecha_fin_prevista)
    except ValueError as error:
        raise ValueError("Las fechas deben tener el formato AAAA-MM-DD") from error

    if cantidad <= 0:
        raise ValueError("La cantidad debe ser positiva")
    if fecha_fin_prevista < fecha_inicio:
        raise ValueError("La fecha de termino no puede ser anterior a la fecha de inicio")

    try:
        with Session.begin() as session:
            equipo = session.get(Equipo, id_equipo)

            if equipo is None:
                raise ValueError("El equipo no existe")

            cliente = session.get(Cliente, id_cliente)

            if cliente is None:
                raise ValueError("El cliente no existe")

            if cantidad > equipo.stock_disponible:
                raise ValueError(f"Stock insuficiente: quedan {equipo.stock_disponible} unidades")

            equipo.stock_disponible -= cantidad

            nuevo_arriendo = Arriendo(
                equipo_id = id_equipo,
                cliente_id = id_cliente,
                fecha_inicio = fecha_inicio,
                fecha_fin_prevista = fecha_fin_prevista,
                cantidad = cantidad,
                estado = "ACTIVO",
                fecha_devolucion = None,
            )
            session.add(nuevo_arriendo)
            return nuevo_arriendo
    except IntegrityError as error:
        raise ValueError("No se pudo registrar el arriendo") from error

def registrar_devolucion(id_arriendo):
    try:
        with Session.begin() as session:
            arriendo = session.get(Arriendo, id_arriendo)

            if arriendo is None:
                raise ValueError("El arriendo no existe")

            if arriendo.estado != "ACTIVO":
                raise ValueError("El arriendo ya fue devuelto")

            equipo = session.get(Equipo, arriendo.equipo_id)

            if equipo is None:
                raise ValueError("Error: arriendo de equipo no encontrado")

            equipo.stock_disponible += arriendo.cantidad
            arriendo.estado = "DEVUELTO"
            arriendo.fecha_devolucion = date.today()
            session.add(arriendo)
            return arriendo
    except IntegrityError as error:
        raise ValueError("No se pudo registrar la devolucion") from error