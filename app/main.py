import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import or_, select, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from .config import settings
from .database import Base, engine, get_db
from .models import Resource
from .schemas import ResourceCreate, ResourceOut

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("devops-links")

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def init_db(retries: int = 10, delay: float = 2.0) -> None:
    """Tạo bảng. Thử lại vài lần phòng khi DB khởi động chậm hơn app."""
    for attempt in range(1, retries + 1):
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("Database ready")
            return
        except OperationalError as exc:
            logger.warning("DB not ready (%d/%d): %s", attempt, retries, exc.orig)
            time.sleep(delay)
    # Fail fast: để systemd / Docker restart policy xử lý
    raise RuntimeError("Cannot connect to PostgreSQL. Check your .env settings.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="DevOps Links & Docs", lifespan=lifespan)


# ---------- Health ----------
@app.get("/health")
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception:
        logger.exception("Health check failed")
        return JSONResponse(
            status_code=503,
            content={"status": "error", "database": "disconnected"},
        )


# ---------- API ----------
@app.get("/api/resources", response_model=list[ResourceOut])
def list_resources(
    q: str | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(Resource).order_by(Resource.created_at.desc(), Resource.id.desc())
    if category:
        stmt = stmt.where(Resource.category == category.lower())
    if q:
        stmt = stmt.where(
            or_(
                Resource.title.icontains(q, autoescape=True),
                Resource.description.icontains(q, autoescape=True),
                Resource.url.icontains(q, autoescape=True),
            )
        )
    return db.scalars(stmt).all()


@app.get("/api/categories", response_model=list[str])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(
        select(Resource.category).distinct().order_by(Resource.category)
    ).all()


@app.post("/api/resources", response_model=ResourceOut, status_code=201)
def create_resource(payload: ResourceCreate, db: Session = Depends(get_db)):
    item = Resource(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.delete("/api/resources/{resource_id}", status_code=204)
def delete_resource(resource_id: int, db: Session = Depends(get_db)):
    item = db.get(Resource, resource_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Resource not found")
    db.delete(item)
    db.commit()


# ---------- Frontend ----------
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC_DIR / "index.html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host=settings.app_host, port=settings.app_port)