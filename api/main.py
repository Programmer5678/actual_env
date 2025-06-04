# api/main.py

from fastapi import FastAPI
from api.errors.handlers import register_exception_handlers
from api.routes import ids, update

app = FastAPI()

# Register routers
app.include_router(ids.router)
app.include_router(update.router)

# Register custom error handlers
register_exception_handlers(app)
