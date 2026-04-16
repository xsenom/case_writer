from sqlmodel import Session, select
from app.models import Case


def create_case(session: Session, case: Case) -> Case:
    session.add(case)
    session.commit()
    session.refresh(case)
    return case


def get_cases(session: Session):
    statement = select(Case).order_by(Case.id.desc())
    return session.exec(statement).all()


def get_case_by_id(session: Session, case_id: int):
    return session.get(Case, case_id)


def update_case(session: Session, case_obj: Case):
    session.add(case_obj)
    session.commit()
    session.refresh(case_obj)
    return case_obj