from sqlalchemy import func, select

from .conexion import Session
from .modelos import Arriendo, Categoria, Equipo


def equipos_disponibles():
    with Session() as session:
        return session.scalars(
            select(Equipo).where(Equipo.stock_disponible > 0).order_by(Equipo.nombre)
        ).all()


def arriendos_activos():
    with Session() as session:
        return session.scalars(
            select(Arriendo)
            .where(Arriendo.estado == "ACTIVO")
            .order_by(Arriendo.fecha_inicio)
        ).all()


def historial_arriendos():
    with Session() as session:
        return session.scalars(
            select(Arriendo).order_by(Arriendo.fecha_inicio.desc())
        ).all()


def arriendos_por_categoria():
    with Session() as session:
        filas = session.execute(
            select(Categoria.nombre, func.count(Arriendo.id))
            .outerjoin(Equipo, Equipo.categoria_id == Categoria.id)
            .outerjoin(Arriendo, Arriendo.equipo_id == Equipo.id)
            .group_by(Categoria.id, Categoria.nombre)
            .order_by(func.count(Arriendo.id).desc())
        ).all()
        return [(nombre, total) for nombre, total in filas]


def equipos_mas_arrendados():
    with Session() as session:
        operaciones = func.count(Arriendo.id)
        filas = session.execute(
            select(Equipo.nombre, operaciones)
            .join(Arriendo, Arriendo.equipo_id == Equipo.id)
            .group_by(Equipo.id, Equipo.nombre)
            .order_by(operaciones.desc())
        ).all()
        return [(nombre, total) for nombre, total in filas]
