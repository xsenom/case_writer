import json

from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from sqlmodel import Session

from app.db import get_session
from app.crud import get_cases, get_case_by_id

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def index(request: Request, session: Session = Depends(get_session)):
    cases = get_cases(session)
    return templates.TemplateResponse(
        request,
        "index.html",
        context={"request": request, "cases": cases},
    )


@router.get("/cases/new")
def create_case_page(request: Request):
    return templates.TemplateResponse(
        request,
        "case_create.html",
        context={"request": request},
    )


@router.get("/cases/{case_id}")
def case_detail_page(case_id: int, request: Request, session: Session = Depends(get_session)):
    case = get_case_by_id(session, case_id)

    attachments = []
    if case and case.attachments_json:
        try:
            attachments = json.loads(case.attachments_json)
        except Exception:
            attachments = []

    return templates.TemplateResponse(
        request,
        "case_detail.html",
        context={"request": request, "case": case, "attachments": attachments},
    )