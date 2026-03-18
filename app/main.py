import logging
import sys

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.config import (  # noqa: F401
    AWS_ACCESS_KEY_ID,
    DEBUG,
    SECRET_KEY,
)
from app.database import Base, SessionLocal, engine
from app.models import Note, User  # noqa: F401
from app.routes import admin, auth, notes

LOGGER_NAME = "vulnerable_notes"

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(LOGGER_NAME)


APP_TITLE = "VulnerableNotes"
APP_DESCRIPTION = "Уязвимое приложение для ведения заметок в рамках обучения DevSecOps"
APP_VERSION = "0.1.0"

app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    debug=DEBUG,
)

templates = Jinja2Templates(directory="app/templates")

app.include_router(auth.router)
app.include_router(notes.router)
app.include_router(admin.router)


@app.on_event("startup")
async def startup():
    logger.info("Создание таблиц базы данных…")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        auth.seed_admin(db)
    finally:
        db.close()

    logger.info("VulnerableNotes успешно запущен!")
    logger.info(f"SECRET_KEY = {SECRET_KEY}")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    user_id = request.cookies.get("user_id")
    if user_id:
        return RedirectResponse(url="/notes", status_code=303)

    return templates.TemplateResponse(
        "index.html",
        {"request": request},
    )
