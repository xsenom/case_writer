import json
import os
import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, Form, UploadFile, File
from fastapi.responses import RedirectResponse
from sqlmodel import Session

from app.db import get_session
from app.models import Case
from app.crud import create_case, get_case_by_id, update_case
from app.ai import generate_case_draft
from app.config import UPLOAD_DIR

router = APIRouter(prefix="/cases", tags=["cases"])


def ensure_upload_dir():
    Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)


def save_uploaded_files(files: list[UploadFile], case_id: int):
    ensure_upload_dir()
    case_dir = Path(UPLOAD_DIR) / str(case_id)
    case_dir.mkdir(parents=True, exist_ok=True)

    saved_files = []

    for file in files:
        if not file.filename:
            continue

        ext = Path(file.filename).suffix
        safe_name = f"{uuid4().hex}{ext}"
        target_path = case_dir / safe_name

        with target_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        content_type = file.content_type or ""

        if content_type.startswith("image/"):
            file_type = "image"
        elif content_type.startswith("video/"):
            file_type = "video"
        elif content_type.startswith("audio/"):
            file_type = "audio"
        else:
            file_type = "file"

        saved_files.append(
            {
                "original_name": file.filename,
                "saved_name": safe_name,
                "path": f"/uploads/{case_id}/{safe_name}",
                "content_type": content_type,
                "file_type": file_type,
            }
        )

    return saved_files


@router.post("/create")
def create_case_handler(
    title: str = Form(...),
    client_name: str = Form(""),
    category: str = Form(""),
    source_text: str = Form(""),
    files: list[UploadFile] = File(default=[]),
    session: Session = Depends(get_session),
):
    case = Case(
        title=title,
        client_name=client_name or None,
        category=category or None,
        source_text=source_text or None,
        status="materials_uploaded",
    )
    case = create_case(session, case)

    saved_files = save_uploaded_files(files, case.id)
    if saved_files:
        case.attachments_json = json.dumps(saved_files, ensure_ascii=False)

    update_case(session, case)

    return RedirectResponse(url=f"/cases/{case.id}", status_code=303)


@router.post("/{case_id}/generate")
def generate_case_handler(case_id: int, session: Session = Depends(get_session)):
    case = get_case_by_id(session, case_id)
    if not case:
        return {"error": "Case not found"}

    try:
        materials_text, draft_text = generate_case_draft(
            case.source_text or "",
            case.attachments_json
        )
        case.extracted_text = materials_text
        case.draft_text = draft_text
        case.status = "draft_ready"
    except Exception as e:
        case.status = "error"
        case.draft_text = f"Ошибка генерации: {e}"

    update_case(session, case)

    return RedirectResponse(url=f"/cases/{case.id}", status_code=303)