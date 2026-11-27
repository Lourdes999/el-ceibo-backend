"""Endpoints de productos (como ProductoController)."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.categoria_repository import CategoriaRepository
from app.repositories.producto_repository import ProductoRepository
from app.schemas.producto import ProductoRequest, ProductoResponse
from app.services.producto_service import ProductoService

router = APIRouter(prefix="/api/productos", tags=["Productos"])


def get_service(db: Session = Depends(get_db)) -> ProductoService:
    return ProductoService(ProductoRepository(db), CategoriaRepository(db))


@router.get("", response_model=list[ProductoResponse])
def listar(
    id_categoria: int | None = Query(default=None, alias="idCategoria"),
    texto: str | None = Query(default=None, description="Busca por nombre, descripción o código"),
    destacado: bool | None = None,
    service: ProductoService = Depends(get_service),
):
    return service.listar(id_categoria, texto, destacado)


@router.get("/{id_producto}", response_model=ProductoResponse)
def obtener(id_producto: int, service: ProductoService = Depends(get_service)):
    return service.obtener(id_producto)


@router.post("", response_model=ProductoResponse, status_code=status.HTTP_201_CREATED)
def crear(datos: ProductoRequest, service: ProductoService = Depends(get_service)):
    return service.crear(datos)


@router.put("/{id_producto}", response_model=ProductoResponse)
def actualizar(id_producto: int, datos: ProductoRequest, service: ProductoService = Depends(get_service)):
    return service.actualizar(id_producto, datos)


@router.delete("/{id_producto}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(id_producto: int, service: ProductoService = Depends(get_service)):
    service.eliminar(id_producto)
