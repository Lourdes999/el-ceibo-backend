"""Reglas de negocio de las categorías (como CategoriaService)."""

from app.exceptions import BusinessRuleException, ResourceNotFoundException
from app.models import Categoria
from app.repositories.categoria_repository import CategoriaRepository
from app.schemas.categoria import CategoriaRequest


class CategoriaService:
    def __init__(self, repositorio: CategoriaRepository):
        self.repositorio = repositorio

    def listar(self) -> list[Categoria]:
        return self.repositorio.listar()

    def obtener(self, id_categoria: int) -> Categoria:
        categoria = self.repositorio.buscar_por_id(id_categoria)
        if categoria is None:
            raise ResourceNotFoundException(f"No existe la categoría {id_categoria}")
        return categoria

    def crear(self, datos: CategoriaRequest) -> Categoria:
        if self.repositorio.existe_slug(datos.slug):
            raise BusinessRuleException(f"Ya existe una categoría con el identificador '{datos.slug}'")
        return self.repositorio.guardar(Categoria(**datos.model_dump()))

    def actualizar(self, id_categoria: int, datos: CategoriaRequest) -> Categoria:
        categoria = self.obtener(id_categoria)
        if self.repositorio.existe_slug(datos.slug, excepto_id=id_categoria):
            raise BusinessRuleException(f"Ya existe una categoría con el identificador '{datos.slug}'")
        for campo, valor in datos.model_dump().items():
            setattr(categoria, campo, valor)
        return self.repositorio.guardar(categoria)

    def eliminar(self, id_categoria: int) -> None:
        categoria = self.obtener(id_categoria)
        cantidad = self.repositorio.contar_productos(id_categoria)
        if cantidad > 0:
            raise BusinessRuleException(
                f"No se puede eliminar '{categoria.nombre}': tiene {cantidad} productos. Movelos a otra categoría primero."
            )
        self.repositorio.eliminar(categoria)
