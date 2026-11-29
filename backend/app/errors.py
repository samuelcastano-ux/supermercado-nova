from typing import Any

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


class AppError(Exception):
    """Excepción base de negocio de la aplicación."""

    def __init__(
        self,
        codigo: str,
        mensaje: str,
        status_code: int = 400,
        detalle: Any = None,
    ) -> None:
        self.codigo = codigo
        self.mensaje = mensaje
        self.status_code = status_code
        self.detalle = detalle
        super().__init__(mensaje)


class RecursoNoEncontradoError(AppError):
    def __init__(self, mensaje: str = "Recurso no encontrado", detalle: Any = None) -> None:
        super().__init__(
            codigo="RECURSO_NO_ENCONTRADO",
            mensaje=mensaje,
            status_code=404,
            detalle=detalle,
        )


class ReglaNegocioError(AppError):
    def __init__(
        self,
        mensaje: str,
        codigo: str = "REGLA_DE_NEGOCIO",
        detalle: Any = None,
    ) -> None:
        super().__init__(
            codigo=codigo,
            mensaje=mensaje,
            status_code=409,
            detalle=detalle,
        )


class StockInsuficienteError(ReglaNegocioError):
    def __init__(
        self,
        detalle: list[dict[str, Any]],
        mensaje: str = "Stock insuficiente para uno o más productos en la sucursal.",
    ) -> None:
        super().__init__(
            codigo="STOCK_INSUFICIENTE",
            mensaje=mensaje,
            detalle=detalle,
        )


def _error_response(
    status_code: int,
    codigo: str,
    mensaje: str,
    detalle: Any = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "codigo": codigo,
                "mensaje": mensaje,
                "detalle": detalle,
            }
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        return _error_response(
            status_code=exc.status_code,
            codigo=exc.codigo,
            mensaje=exc.mensaje,
            detalle=exc.detalle,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        def _serializar_errores(errores):
            limpios = []
            for e in errores:
                e = dict(e)
                if "ctx" in e:
                    e["ctx"] = {k: str(v) for k, v in e["ctx"].items()}
                limpios.append(e)
            return jsonable_encoder(limpios)

        return _error_response(
            status_code=422,
            codigo="VALIDACION_INVALIDA",
            mensaje="Los datos enviados no son válidos.",
            detalle=_serializar_errores(exc.errors()),
        )

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(_request: Request, _exc: IntegrityError) -> JSONResponse:
        return _error_response(
            status_code=409,
            codigo="CONFLICTO_INTEGRIDAD",
            mensaje="La operación viola una restricción de integridad en la base de datos.",
            detalle=None,
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(_request: Request, _exc: SQLAlchemyError) -> JSONResponse:
        return _error_response(
            status_code=500,
            codigo="ERROR_BASE_DATOS",
            mensaje="Ocurrió un error al procesar la operación en la base de datos.",
            detalle=None,
        )

    @app.exception_handler(Exception)
    async def generic_error_handler(_request: Request, _exc: Exception) -> JSONResponse:
        return _error_response(
            status_code=500,
            codigo="ERROR_INTERNO",
            mensaje="Ocurrió un error interno inesperado.",
            detalle=None,
        )
