from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import APP_NAME, UPLOAD_DIR
from app.db import create_db_and_tables
from app.routes.pages import router as pages_router
from app.routes.cases import router as cases_router

app = FastAPI(title=APP_NAME)

Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

app.include_router(pages_router)
app.include_router(cases_router)


@app.on_event("startup")
def on_startup():
    create_db_and_tables()