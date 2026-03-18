import logging
from datetime import datetime

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import (
    HTMLResponse,
    RedirectResponse,
)
from fastapi.templating import Jinja2Templates
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Note
from app.routes.auth import get_current_user

logger = logging.getLogger("vulnerable_notes")

router = APIRouter(prefix="/notes")
templates = Jinja2Templates(directory="app/templates")


def _require_login(request: Request, db: Session):
    user = get_current_user(request, db)
    if not user:
        return None
    return user


@router.get("", response_class=HTMLResponse)
async def list_notes(request: Request, db: Session = Depends(get_db)):
    user = _require_login(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    notes = (
        db.query(Note)
        .filter(Note.owner_id == user.id)
        .order_by(Note.created_at.desc())
        .all()
    )
    return templates.TemplateResponse(
        "notes.html",
        {"request": request, "notes": notes, "user": user},
    )


@router.get("/{note_id}", response_class=HTMLResponse)
async def view_note(note_id: int, request: Request, db: Session = Depends(get_db)):
    user = _require_login(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        return templates.TemplateResponse(
            "note_detail.html",
            {"request": request, "error": "Note not found", "note": None, "user": user},
        )

    return templates.TemplateResponse(
        "note_detail.html",
        {"request": request, "note": note, "user": user},
    )


@router.get("/new/create", response_class=HTMLResponse)
async def create_note_page(request: Request, db: Session = Depends(get_db)):
    user = _require_login(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse(
        "note_form.html",
        {"request": request, "user": user, "note": None, "action": "Create"},
    )


@router.post("/new/create", response_class=HTMLResponse)
async def create_note(
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db),
):
    user = _require_login(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    note = Note(title=title, content=content, owner_id=user.id)
    db.add(note)
    db.commit()
    logger.info(f"Заметка создана: id={note.id}, owner={user.email}")
    return RedirectResponse(url="/notes", status_code=303)


@router.get("/{note_id}/edit", response_class=HTMLResponse)
async def edit_note_page(note_id: int, request: Request, db: Session = Depends(get_db)):
    user = _require_login(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        return RedirectResponse(url="/notes", status_code=303)

    is_admin = request.cookies.get("role") == "admin"
    if note.owner_id != user.id and not is_admin:
        return HTMLResponse(
            "<h1>403 Forbidden</h1><p>This is not your note.</p>", status_code=403
        )

    return templates.TemplateResponse(
        "note_form.html",
        {"request": request, "user": user, "note": note, "action": "Edit"},
    )


@router.post("/{note_id}/edit", response_class=HTMLResponse)
async def edit_note(
    note_id: int,
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db),
):
    user = _require_login(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        return RedirectResponse(url="/notes", status_code=303)

    is_admin = request.cookies.get("role") == "admin"
    if note.owner_id != user.id and not is_admin:
        return HTMLResponse(
            "<h1>403 Forbidden</h1><p>This is not your note.</p>", status_code=403
        )

    note.title = title
    note.content = content
    note.updated_at = datetime.utcnow()
    db.commit()
    return RedirectResponse(url=f"/notes/{note_id}", status_code=303)


@router.post("/{note_id}/delete")
async def delete_note(note_id: int, request: Request, db: Session = Depends(get_db)):
    user = _require_login(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    note = db.query(Note).filter(Note.id == note_id).first()
    if note:
        is_admin = request.cookies.get("role") == "admin"
        if note.owner_id != user.id and not is_admin:
            return HTMLResponse(
                "<h1>403 Forbidden</h1><p>This is not your note.</p>", status_code=403
            )
        db.delete(note)
        db.commit()
    return RedirectResponse(url="/notes", status_code=303)


@router.get("/search/query", response_class=HTMLResponse)
async def search_notes(request: Request, q: str = "", db: Session = Depends(get_db)):
    user = _require_login(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    results = []
    if q:
        raw_sql = f"SELECT id, title, content, owner_id, created_at, updated_at FROM notes WHERE content LIKE '%{q}%' OR title LIKE '%{q}%'"
        logger.info(f"Поисковый SQL-запрос: {raw_sql}")

        rows = db.execute(text(raw_sql)).fetchall()
        results = [
            {
                "id": row[0],
                "title": row[1],
                "content": row[2],
                "owner_id": row[3],
                "created_at": row[4],
                "updated_at": row[5],
            }
            for row in rows
        ]

    return templates.TemplateResponse(
        "search.html",
        {"request": request, "results": results, "query": q, "user": user},
    )
