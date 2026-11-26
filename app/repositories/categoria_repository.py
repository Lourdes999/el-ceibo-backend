"""Acceso a datos de categorías (como CategoriaRepository de Spring Data)."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Categoria, Producto


class CategoriaRepository:
    def __init__(self, db: Session):
        self.db = db

    def listar(self) -> list[Categoria]:
        return list(self.db.scalars(select(Categoria).order_by(Categoria.orden, Categoria.nombre)))

    def buscar_por_id(self, id_categoria: int) -> Categoria | None:
        return self.db.get(Categoria, id_categoria)

    def existe_slug(self, slug: str, excepto_id: int | None = None) -> bool:
        consulta = select(Categoria.id_categoria).where(Categoria.slug == slug)
        if excepto_id is not None:
            consulta = consulta.where(Categoria.id_categoria != excepto_id)
        return self.db.scalar(consulta) is not None

    def contar_productos(self, id_categoria: int) -> int:
        return self.db.scalar(select(func.count()).where(Producto.id_categoria == id_categoria))

    def guardar(self, categoria: Categoria) -> Categoria:
        self.db.add(categoria)
        self.db.commit()
        self.db.refresh(categoria)
        return categoria

    def eliminar(self, categoria: Categoria) -> None:
        self.db.delete(categoria)
        self.db.commit()
