"""Entry point. Layers: static frontend -> routers (controllers) -> ml_service / models -> SQL Server."""
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import models  # noqa: F401  (registers the tables)
from .database import Base, SessionLocal, engine
from .routers import admin, auth, expert, farmer
from .seed import seed

STATIC = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # creates the tables in SQL Server if they do not exist
    with SessionLocal() as db:
        seed(db)
    from .ml_service import get_model
    get_model()  # load the trained model once at startup
    yield


app = FastAPI(title="Crop Recommendation System", lifespan=lifespan)

for r in (auth.router, farmer.router, expert.router, admin.router):
    app.include_router(r)


@app.middleware("http")
async def timing(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Response-Time-ms"] = str(round((time.perf_counter() - start) * 1000, 1))
    return response


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    detail = exc.detail if isinstance(exc.detail, list) else [str(exc.detail)]
    return JSONResponse({"errors": detail}, status_code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def bad_body(request: Request, exc: RequestValidationError):  # NFR-6: bad input never crashes
    return JSONResponse({"errors": ["Invalid request data."]}, status_code=400)


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")
