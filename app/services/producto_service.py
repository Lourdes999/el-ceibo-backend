"""Reglas de negocio de los productos."""

from app.exceptions import BusinessRuleException, ResourceNotFoundException
from app.models import Imagen, Producto, Variante
from app.repositories.categoria_repository import CategoriaRepository
from app.repositories.producto_repository import ProductoRepository
from app.schemas.producto import ProductoRequest


class ProductoService:
    def __init__(self, repositorio: ProductoRepository, categorias: CategoriaRepository):
        self.repositorio = repositorio
        self.categorias = categorias

    def listar(self, id_categoria: int | None, texto: str | None, destacado: bool | None) -> list[Producto]:
        return self.repositorio.listar(id_categoria=id_categoria, texto=texto, destacado=destacado)

    def obtener(self, id_producto: int) -> Producto:
        producto = self.repositorio.buscar_por_id(id_producto)
        if producto is None:
            raise ResourceNotFoundException(f"No existe el producto {id_producto}")
        return producto

    def crear(self, datos: ProductoRequest) -> Producto:
        self._validar(datos)
        producto = Producto()
        self._copiar_datos(producto, datos)
        return self.repositorio.guardar(producto)

    def actualizar(self, id_producto: int, datos: ProductoRequest) -> Producto:
        producto = self.obtener(id_producto)
        self._validar(datos, excepto_id=id_producto)
        self.repositorio.vaciar_variantes_e_imagenes(producto)
        self._copiar_datos(producto, datos)
        return self.repositorio.guardar(producto)

    def eliminar(self, id_producto: int) -> None:
        self.repositorio.eliminar(self.obtener(id_producto))

    # ---------- Auxiliares ----------

    def _validar(self, datos: ProductoRequest, excepto_id: int | None = None) -> None:
        if self.categorias.buscar_por_id(datos.id_categoria) is None:
            raise BusinessRuleException(f"No existe la categoría {datos.id_categoria}")
        if self.repositorio.existe_slug(datos.slug, excepto_id):
            raise BusinessRuleException(f"Ya existe un producto con el identificador '{datos.slug}'")
        # Los códigos de la lista de precios no se pueden repetir entre productos distintos
        # (sí dentro del mismo: varios talles pueden compartir código, como en la boina de hilo)
        codigos = {datos.codigo} | {v.codigo for v in datos.variantes}
        for codigo in sorted(codigos - {None}):
            if self.repositorio.codigo_en_uso(codigo, excepto_id):
                raise BusinessRuleException(f"El código {codigo} ya lo usa otro producto")

    def _copiar_datos(self, producto: Producto, datos: ProductoRequest) -> None:
        """Pasa los datos del DTO a la entidad. El orden de variantes e imágenes es el de la lista."""
        campos = datos.model_dump(exclude={"variantes", "imagenes"})
        for campo, valor in campos.items():
            setattr(producto, campo, valor)
        producto.variantes = [
            Variante(nombre=v.nombre.strip(), codigo=v.codigo, precio=v.precio, orden=i)
            for i, v in enumerate(datos.variantes, start=1)
        ]
        producto.imagenes = [Imagen(url=img.url, orden=i) for i, img in enumerate(datos.imagenes, start=1)]
