from abc import ABC, abstractmethod

from .modelos import Equipo


class EquipoFactory(ABC):
    tipo = "general"

    def _construir(self, nombre, categoria_id, precio_diario, stock_total):
        return Equipo(
            nombre=nombre,
            categoria_id=categoria_id,
            precio_diario=precio_diario,
            stock_total=stock_total,
            stock_disponible=stock_total,
            tipo=self.tipo,
        )


    @abstractmethod
    def crear(self, nombre, categoria_id, precio_diario, stock_total):
        pass


class CardioFactory(EquipoFactory):
    tipo = "cardio"

    def crear(self, nombre, categoria_id, precio_diario, stock_total):
        return self._construir(nombre, categoria_id, precio_diario, stock_total)


class FuerzaFactory(EquipoFactory):
    tipo  = "fuerza"

    def crear(self, nombre, categoria_id, precio_diario, stock_total):
        return self._construir(nombre, categoria_id, precio_diario, stock_total)


class FuncionalFactory(EquipoFactory):
    tipo = "funcional"

    def crear(self, nombre, categoria_id, precio_diario, stock_total):
        return self._construir(nombre, categoria_id, precio_diario, stock_total)


def obtener_fabrica(tipo):
    fabricas = {
        "cardio": CardioFactory,
        "fuerza": FuerzaFactory,
        "funcional": FuncionalFactory,
    }
    fabrica = fabricas.get(tipo)
    if fabrica is None:
        raise ValueError("Tipo de equipo no compatible")
    return fabrica()