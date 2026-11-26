from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Categoria(Base):
    __tablename__ = "categoria"

    id_categoria: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True)  # se usa en la URL: /catalogo/mates
    nombre: Mapped[str] = mapped_column(String(80), unique=True)
    descripcion: Mapped[str] = mapped_column(String(200), default="")
    orden: Mapped[int] = mapped_column(default=0)

    productos: Mapped[list["Producto"]] = relationship(back_populates="categoria")  # noqa: F821
