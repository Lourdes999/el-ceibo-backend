from pydantic import Field

from app.schemas.base import Esquema


class CategoriaRequest(Esquema):
    """Lo que se manda para crear o editar una categoría (como CategoriaRequestDTO)."""

    slug: str = Field(min_length=1, max_length=80, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    nombre: str = Field(min_length=1, max_length=80)
    descripcion: str = Field(default="", max_length=200)
    orden: int = Field(default=0, ge=0)


class CategoriaResponse(Esquema):
    """Lo que devuelve la API (como CategoriaResponseDTO)."""

    id_categoria: int
    slug: str
    nombre: str
    descripcion: str
    orden: int
