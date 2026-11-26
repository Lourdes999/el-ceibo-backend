from app.schemas.base import Esquema
from app.schemas.categoria import CategoriaResponse


class VarianteResponse(Esquema):
    id_variante: int
    nombre: str
    codigo: str | None
    precio: int | None
    orden: int


class ImagenResponse(Esquema):
    id_imagen: int
    url: str
    orden: int


class ProductoResponse(Esquema):
    id_producto: int
    slug: str
    codigo: str | None
    nombre: str
    descripcion: str
    precio: int | None
    titulo_variantes: str
    destacado: bool
    disponible: bool
    publicado: bool
    categoria: CategoriaResponse
    variantes: list[VarianteResponse]
    imagenes: list[ImagenResponse]
