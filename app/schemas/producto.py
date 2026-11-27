from pydantic import Field, field_validator

from app.schemas.base import Esquema
from app.schemas.categoria import CategoriaResponse

SLUG = r"^[a-z0-9]+(-[a-z0-9]+)*$"
CODIGO = r"^[0-9]+$"


# ---------- Lo que se manda (Request) ----------

class VarianteRequest(Esquema):
    nombre: str = Field(min_length=1, max_length=40)
    codigo: str | None = Field(default=None, pattern=CODIGO, max_length=10)
    precio: int | None = Field(default=None, ge=0)  # vacío = usa el precio del producto


class ImagenRequest(Esquema):
    url: str = Field(min_length=1, max_length=500)


class ProductoRequest(Esquema):
    """Para crear o editar un producto. Variantes e imágenes van en el orden en que se muestran."""

    slug: str = Field(min_length=1, max_length=120, pattern=SLUG)
    codigo: str | None = Field(default=None, pattern=CODIGO, max_length=10)
    nombre: str = Field(min_length=1, max_length=120)
    descripcion: str = ""
    precio: int | None = Field(default=None, ge=0)  # vacío = a consultar
    titulo_variantes: str = Field(default="Opción", min_length=1, max_length=30)
    destacado: bool = False
    disponible: bool = True
    publicado: bool = True
    id_categoria: int
    variantes: list[VarianteRequest] = []
    imagenes: list[ImagenRequest] = []

    @field_validator("variantes")
    @classmethod
    def sin_variantes_repetidas(cls, variantes: list[VarianteRequest]) -> list[VarianteRequest]:
        nombres = [v.nombre.strip().lower() for v in variantes]
        if len(nombres) != len(set(nombres)):
            raise ValueError("Hay variantes con el mismo nombre")
        return variantes


# ---------- Lo que devuelve la API (Response) ----------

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
