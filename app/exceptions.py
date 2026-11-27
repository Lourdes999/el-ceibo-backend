"""
Excepciones propias y manejador global de errores
(lo mismo que GlobalExceptionHandler en Red Emprendedora).

Todas las respuestas de error tienen el mismo formato:
    {"timestamp": "...", "status": 400, "mensaje": "...", "errores": {"campo": "..."}}
"""

from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError


class ResourceNotFoundException(Exception):
    """404: el recurso pedido no existe."""


class BusinessRuleException(Exception):
    """400: se intentó algo que las reglas del negocio no permiten."""


# Mensajes en español para los errores de validación más comunes de Pydantic
MENSAJES = {
    "missing": "Es obligatorio",
    "string_too_short": "Tiene que tener al menos {min_length} caracteres",
    "string_too_long": "Puede tener como máximo {max_length} caracteres",
    "string_pattern_mismatch": "Solo puede tener minúsculas, números y guiones",
    "greater_than_equal": "Tiene que ser mayor o igual a {ge}",
    "int_parsing": "Tiene que ser un número entero",
    "bool_parsing": "Tiene que ser verdadero o falso",
    "json_invalid": "El JSON enviado no es válido",
    "value_error": "{error}",
}


def traducir(error: dict) -> str:
    if error["type"] == "string_too_short" and error.get("ctx", {}).get("min_length") == 1:
        return "No puede estar vacío"
    plantilla = MENSAJES.get(error["type"])
    return plantilla.format(**error.get("ctx", {})) if plantilla else error["msg"]


def respuesta_error(status: int, mensaje: str, errores: dict | None = None) -> JSONResponse:
    cuerpo = {"timestamp": datetime.now().isoformat(timespec="seconds"), "status": status, "mensaje": mensaje}
    if errores:
        cuerpo["errores"] = errores
    return JSONResponse(status_code=status, content=cuerpo)


def registrar_manejadores(app: FastAPI) -> None:
    @app.exception_handler(ResourceNotFoundException)
    async def no_encontrado(request: Request, exc: ResourceNotFoundException):
        return respuesta_error(404, str(exc))

    @app.exception_handler(BusinessRuleException)
    async def regla_de_negocio(request: Request, exc: BusinessRuleException):
        return respuesta_error(400, str(exc))

    @app.exception_handler(RequestValidationError)
    async def datos_invalidos(request: Request, exc: RequestValidationError):
        # Un mensaje por campo, como el "errores" de Red Emprendedora
        if any(error["type"] == "json_invalid" for error in exc.errors()):
            return respuesta_error(400, MENSAJES["json_invalid"])
        errores = {}
        for error in exc.errors():
            # "loc" dice dónde estaba el error: ("body", "nombre") o ("query", "idCategoria")
            campo = ".".join(str(parte) for parte in error["loc"][1:])
            errores[campo] = traducir(error)
        return respuesta_error(400, "Hay campos con datos inválidos", errores)

    @app.exception_handler(IntegrityError)
    async def restriccion_de_base(request: Request, exc: IntegrityError):
        return respuesta_error(409, "La operación viola una restricción de la base de datos")
