# api/errors/handlers.py

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from backend.domain_errors import BaseDomainError

def register_exception_handlers(app: FastAPI):
    
    @app.exception_handler(BaseDomainError)
    async def base_domain_exception_handler(request: Request, exc: BaseDomainError):
        return JSONResponse(
            status_code=getattr(exc, "status_code", 400),
            content={
                "error": exc.__class__.__name__,
                "detail": exc.message if getattr(exc, "expose", True) else "An error occurred",
                "meta": getattr(exc, "details", {}),
                "path": str(request.url.path),
            }
        )
    
    # Optional: catch all for unhandled exceptions
    @app.exception_handler(Exception)
    async def all_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={
                "error": exc.__class__.__name__,
                "detail": "Internal server error",
            }
        )
