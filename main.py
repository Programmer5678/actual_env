# api/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.errors.handlers import register_exception_handlers
from api.routes import get_all_views, ids, update, sql_queries, cols, new_views, delete_views

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, PUT, etc.)
    allow_headers=["*"],  # Allows all headers
)

# Register routers
app.include_router(ids.router)
app.include_router(cols.router)
app.include_router(update.router)
app.include_router(sql_queries.router)
app.include_router(get_all_views.router)
app.include_router(new_views.router)
app.include_router(delete_views.router)


# Register custom error handlers
# register_exception_handlers(app)
