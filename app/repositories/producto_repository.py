"""Acceso a datos de productos."""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.models import Categoria, Producto, Variante


class ProductoRepository:
    def __init__(self, db: Session):
        self.db = db

    def _consulta_base(self):
        # Trae categoría, variantes e imágenes en pocas consultas (evita el problema N+1)
        return select(Producto).join(Producto.categoria).options(
            selectinload(Producto.categoria),
            selectinload(Producto.variantes),
            selectinload(Producto.imagenes),
        )

    def listar(
        self,
        id_categoria: int | None = None,
        texto: str | None = None,
        destacado: bool | None = None,
        solo_publicados: bool = True,
    ) -> list[Producto]:
        consulta = self._consulta_base()
        if solo_publicados:
            consulta = consulta.where(Producto.publicado.is_(True))
        if id_categoria is not None:
            consulta = consulta.where(Producto.id_categoria == id_categoria)
        if destacado is not None:
            consulta = consulta.where(Producto.destacado.is_(destacado))
        if texto:
            patron = f"%{texto}%"
            # Busca por nombre, descripción, código propio o código de algún talle
            con_codigo_de_variante = select(Variante.id_producto).where(Variante.codigo.ilike(patron))
            consulta = consulta.where(
                or_(
                    Producto.nombre.ilike(patron),
                    Producto.descripcion.ilike(patron),
                    Producto.codigo.ilike(patron),
                    Producto.id_producto.in_(con_codigo_de_variante),
                )
            )
        consulta = consulta.order_by(Categoria.orden, Producto.nombre)
        return list(self.db.scalars(consulta))

    def buscar_por_id(self, id_producto: int) -> Producto | None:
        return self.db.scalar(self._consulta_base().where(Producto.id_producto == id_producto))

    def existe_slug(self, slug: str, excepto_id: int | None = None) -> bool:
        consulta = select(Producto.id_producto).where(Producto.slug == slug)
        if excepto_id is not None:
            consulta = consulta.where(Producto.id_producto != excepto_id)
        return self.db.scalar(consulta) is not None

    def codigo_en_uso(self, codigo: str, excepto_id: int | None = None) -> bool:
        """True si otro producto ya usa ese código, como código propio o en alguno de sus talles."""
        del_producto = select(Producto.id_producto).where(Producto.codigo == codigo)
        de_variante = select(Variante.id_producto).where(Variante.codigo == codigo)
        if excepto_id is not None:
            del_producto = del_producto.where(Producto.id_producto != excepto_id)
            de_variante = de_variante.where(Variante.id_producto != excepto_id)
        return self.db.scalar(del_producto.limit(1)) is not None or self.db.scalar(de_variante.limit(1)) is not None

    def guardar(self, producto: Producto) -> Producto:
        self.db.add(producto)
        self.db.commit()
        return self.buscar_por_id(producto.id_producto)

    def eliminar(self, producto: Producto) -> None:
        self.db.delete(producto)
        self.db.commit()

    def vaciar_variantes_e_imagenes(self, producto: Producto) -> None:
        """Borra las variantes e imágenes actuales antes de cargar las nuevas (si no, chocan)."""
        producto.variantes.clear()
        producto.imagenes.clear()
        self.db.flush()
