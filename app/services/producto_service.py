"""Reglas de negocio de los productos."""

from app.exceptions import ResourceNotFoundException
from app.models import Producto
from app.repositories.producto_repository import ProductoRepository


class ProductoService:
    def __init__(self, repositorio: ProductoRepository):
        self.repositorio = repositorio

    def listar(self, id_categoria: int | None, texto: str | None, destacado: bool | None) -> list[Producto]:
        return self.repositorio.listar(id_categoria=id_categoria, texto=texto, destacado=destacado)

    def obtener(self, id_producto: int) -> Producto:
        producto = self.repositorio.buscar_por_id(id_producto)
        if producto is None:
            raise ResourceNotFoundException(f"No existe el producto {id_producto}")
        return producto
