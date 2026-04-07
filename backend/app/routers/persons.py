from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/api/persons", tags=["persons"])


@router.post("/", response_model=schemas.PersonResponse)
def create_person(person: schemas.PersonCreate, user_id: int = 1, db: Session = Depends(get_db)):
    # Ensure user exists (create default if not)
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        user = models.User(id=user_id, name="Default User", email="user@brainbridge.app")
        db.add(user)
        db.commit()

    db_person = models.Person(user_id=user_id, **person.model_dump())
    db.add(db_person)
    db.commit()
    db.refresh(db_person)

    return _enrich_person(db_person, db)


@router.get("/", response_model=list[schemas.PersonResponse])
def list_persons(user_id: int = 1, db: Session = Depends(get_db)):
    persons = db.query(models.Person).filter(models.Person.user_id == user_id).all()
    return [_enrich_person(p, db) for p in persons]


@router.get("/{person_id}", response_model=schemas.PersonResponse)
def get_person(person_id: int, db: Session = Depends(get_db)):
    person = db.query(models.Person).filter(models.Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    return _enrich_person(person, db)


def _enrich_person(person: models.Person, db: Session) -> schemas.PersonResponse:
    session_count = db.query(models.Session).filter(models.Session.person_id == person.id).count()
    baseline_count = db.query(models.Baseline).filter(models.Baseline.person_id == person.id).count()

    resp = schemas.PersonResponse.model_validate(person)
    resp.session_count = session_count
    resp.baseline_established = baseline_count > 0 and session_count >= 30
    return resp
