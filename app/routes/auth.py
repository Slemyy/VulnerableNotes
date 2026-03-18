import logging
import re

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.config import ADMIN_EMAIL, ADMIN_PASSWORD
from app.database import get_db
from app.models import User

logger = logging.getLogger("vulnerable_notes")

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def _is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email))


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@router.post("/register", response_class=HTMLResponse)
async def register(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    logger.info(f"Регистрация: email={email}, password={password}")

    if not _is_valid_email(email):
        logger.warning(f"Некорректная почта при регистрации: email={email}")
        return templates.TemplateResponse(
            "register.html",
            {"request": request, "error": "Некорректный формат почты"},
        )

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        logger.warning(
            f"Регистрация не удалась (дубликат): email={email}, password={password}"
        )
        return templates.TemplateResponse(
            "register.html",
            {"request": request, "error": "Почта уже зарегистрирована"},
        )

    new_user = User(email=email, password=password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    logger.info(
        f"Пользователь успешно зарегистрирован: email={email}, password={password}"
    )

    response = RedirectResponse(url="/login", status_code=303)
    return response


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/login", response_class=HTMLResponse)
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    logger.info(f"Попытка входа: email={email}, password={password}")

    if not _is_valid_email(email):
        logger.warning(f"Некорректная почта при входе: email={email}")
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Некорректный формат почты"},
        )

    user = db.query(User).filter(User.email == email).first()
    if not user or user.password != password:
        logger.warning(f"Вход не удался: email={email}, password={password}")
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Неверная почта или пароль"},
        )

    logger.info(f"Вход успешен: email={email}, password={password}")

    response = RedirectResponse(url="/notes", status_code=303)
    response.set_cookie(key="user_id", value=str(user.id), httponly=False)
    response.set_cookie(key="user_email", value=user.email, httponly=False)
    role = "admin" if user.is_admin else "user"
    response.set_cookie(key="role", value=role, httponly=False)
    return response


@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("user_id")
    response.delete_cookie("user_email")
    response.delete_cookie("role")
    return response


def get_current_user(request: Request, db: Session) -> User | None:
    user_id = request.cookies.get("user_id")
    if not user_id:
        return None
    return db.query(User).filter(User.id == int(user_id)).first()


def seed_admin(db: Session):
    admin = db.query(User).filter(User.email == ADMIN_EMAIL).first()
    if not admin:
        admin = User(email=ADMIN_EMAIL, password=ADMIN_PASSWORD, is_admin=True)
        db.add(admin)
        db.commit()
        logger.info(
            f"Администратор по умолчанию создан: email={ADMIN_EMAIL}, password={ADMIN_PASSWORD}"
        )
