from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas

router = APIRouter(prefix="/api/trends", tags=["trends"])


@router.get("/{person_id}", response_model=schemas.TrendResponse)
def get_trends(person_id: int, db: Session = Depends(get_db)):
    person = db.query(models.Person).filter(models.Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    sessions = (
        db.query(models.Session)
        .filter(models.Session.person_id == person_id)
        .order_by(models.Session.recorded_at.asc())
        .all()
    )

    data_points = []
    for s in sessions:
        insight = db.query(models.Insight).filter(models.Insight.session_id == s.id).first()
        data_points.append(schemas.TrendPoint(
            session_id=s.id,
            week_number=s.week_number,
            recorded_at=s.recorded_at,
            cws_score=insight.cws_score if insight else None,
            status=insight.status if insight else None,
        ))

    baselines = db.query(models.Baseline).filter(models.Baseline.person_id == person_id).all()
    baseline_responses = [schemas.BaselineResponse.model_validate(b) for b in baselines]

    return schemas.TrendResponse(
        person_id=person_id,
        person_name=person.name,
        data_points=data_points,
        baselines=baseline_responses,
    )


@router.get("/{person_id}/features")
def get_feature_trends(person_id: int, feature_name: str = None, db: Session = Depends(get_db)):
    """Get feature values over time for a specific person and optionally a specific feature."""
    person = db.query(models.Person).filter(models.Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    sessions = (
        db.query(models.Session)
        .filter(models.Session.person_id == person_id)
        .order_by(models.Session.recorded_at.asc())
        .all()
    )

    result = []
    for s in sessions:
        query = db.query(models.SessionFeature).filter(
            models.SessionFeature.session_id == s.id
        )
        if feature_name:
            query = query.filter(models.SessionFeature.feature_name == feature_name)

        features = query.all()
        feature_dict = {
            f.feature_name: {
                "value": f.value,
                "z_score": f.z_score,
                "percentile_change": f.percentile_change
            }
            for f in features
        }

        result.append({
            "session_id": s.id,
            "week_number": s.week_number,
            "recorded_at": s.recorded_at.isoformat(),
            "features": feature_dict
        })

    return result
