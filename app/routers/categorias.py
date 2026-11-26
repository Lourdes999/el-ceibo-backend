"""Endpoints de categorías (como CategoriaController)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.categoria_repository import CategoriaRepository
from app.schemas.categoria import CategoriaRequest, CategoriaResponse
from app.services.categoria_service import CategoriaService

router = APIRouter(prefix="/api/categorias", tags=["Categorías"])


def get_service(db: Session = Depends(get_db)) -> CategoriaService:
    """Arma el service con su repositorio (lo que en Spring hace la inyección de dependencias)."""
    return CategoriaService(CategoriaRepository(db))


@router.get("", response_model=list[CategoriaResponse])
def listar(service: CategoriaService = Depends(get_service)):
    return service.listar()


@router.get("/{id_categoria}", response_model=CategoriaResponse)
def obtener(id_categoria: int, service: CategoriaService = Depends(get_service)):
    return service.obtener(id_categoria)


@router.post("", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED)
def crear(datos: CategoriaRequest, service: CategoriaService = Depends(get_service)):
    return service.crear(datos)


@router.put("/{id_categoria}", response_model=CategoriaResponse)
def actualizar(id_categoria: int, datos: CategoriaRequest, service: CategoriaService = Depends(get_service)):
    return service.actualizar(id_categoria, datos)


@router.delete("/{id_categoria}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(id_categoria: int, service: CategoriaService = Depends(get_service)):
    service.eliminar(id_categoria)
