"""Endpoints de productos (por ahora, solo lectura)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.producto_repository import ProductoRepository
from app.schemas.producto import ProductoResponse
from app.services.producto_service import ProductoService

router = APIRouter(prefix="/api/productos", tags=["Productos"])


def get_service(db: Session = Depends(get_db)) -> ProductoService:
    return ProductoService(ProductoRepository(db))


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
