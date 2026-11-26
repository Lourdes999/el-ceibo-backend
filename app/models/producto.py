from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Producto(Base):
    __tablename__ = "producto"

    id_producto: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True)
    codigo: Mapped[str | None] = mapped_column(String(10), unique=True)  # código de la lista de precios
    nombre: Mapped[str] = mapped_column(String(120))
    descripcion: Mapped[str] = mapped_column(Text, default="")
    precio: Mapped[int | None]  # en pesos; None = a consultar
    titulo_variantes: Mapped[str] = mapped_column(String(30), default="Opción")  # "Talle", "Material"...
    destacado: Mapped[bool] = mapped_column(default=False)
    disponible: Mapped[bool] = mapped_column(default=True)  # False = "Sin stock"
    publicado: Mapped[bool] = mapped_column(default=True)  # False = no se muestra en la página

    id_categoria: Mapped[int] = mapped_column(ForeignKey("categoria.id_categoria"))
    categoria: Mapped["Categoria"] = relationship(back_populates="productos")  # noqa: F821

    # cascade: al borrar el producto se borran sus variantes e imágenes
    variantes: Mapped[list["Variante"]] = relationship(
        back_populates="producto", cascade="all, delete-orphan", order_by="Variante.orden"
    )
    imagenes: Mapped[list["Imagen"]] = relationship(
        back_populates="producto", cascade="all, delete-orphan", order_by="Imagen.orden"
    )


class Variante(Base):
    """Un talle, tamaño o material de un producto, con precio y código propios opcionales."""

    __tablename__ = "variante"
    __table_args__ = (UniqueConstraint("id_producto", "nombre"),)

    id_variante: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(40))
    codigo: Mapped[str | None] = mapped_column(String(10))
    precio: Mapped[int | None]  # None = usa el precio del producto
    orden: Mapped[int] = mapped_column(default=0)

    id_producto: Mapped[int] = mapped_column(ForeignKey("producto.id_producto", ondelete="CASCADE"))
    producto: Mapped[Producto] = relationship(back_populates="variantes")


class Imagen(Base):
    __tablename__ = "imagen"

    id_imagen: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String(500))
    orden: Mapped[int] = mapped_column(default=0)  # la de menor orden es la principal

    id_producto: Mapped[int] = mapped_column(ForeignKey("producto.id_producto", ondelete="CASCADE"))
    producto: Mapped[Producto] = relationship(back_populates="imagenes")
