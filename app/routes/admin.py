import logging

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Note, User
from app.routes.auth import get_current_user

logger = logging.getLogger("vulnerable_notes")

router = APIRouter(prefix="/admin")
templates = Jinja2Templates(directory="app/templates")


@router.get("", response_class=HTMLResponse)
async def admin_panel(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    role_cookie = request.cookies.get("role", "")
    if role_cookie != "admin":
        logger.warning(
            f"Попытка несанкционированного доступа со стороны пользователя без прав администратора (ID: {user.id}, email: {user.email})"
        )
        return HTMLResponse(
            "<h1>403 Forbidden</h1><p>You are not an admin.</p>",
            status_code=403,
        )

    # Получение всех пользователей и заметки для отображения
    users = db.query(User).all()
    notes = db.query(Note).all()

    user_data = [
        {
            "id": u.id,
            "email": u.email,
            "password": u.password,
            "is_admin": u.is_admin,
            "created_at": u.created_at,
        }
        for u in users
    ]

    return templates.TemplateResponse(
        "admin.html",
        {
            "request": request,
            "user": user,
            "users": user_data,
            "notes": notes,
            "total_users": len(users),
            "total_notes": len(notes),
        },
    )
