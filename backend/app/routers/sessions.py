from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from ..database import get_db
from .. import models, schemas
from ..prompts import get_all_prompts, get_prompt
from ..services.analysis import extract_features
from ..services.insight_engine import (
    compare_to_baseline, compute_cws, determine_status, generate_insight
)

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


class AnalyzeRequest(BaseModel):
    person_id: int
    transcript: str
    duration: Optional[float] = 90.0
    prompt_id: Optional[int] = None
    prompt_text: Optional[str] = None
    context_tags: Optional[List[str]] = []
    notes: Optional[str] = None


@router.post("/analyze", response_model=schemas.SessionResponse)
def analyze_session(req: AnalyzeRequest, db: Session = Depends(get_db)):
    """
    Full pipeline: transcript → feature extraction → baseline comparison →
    CWS scoring → insight generation → save session + features + insight.
    """
    person = db.query(models.Person).filter(models.Person.id == req.person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    session_count = db.query(models.Session).filter(
        models.Session.person_id == req.person_id
    ).count()

    # 1. Extract features from transcript
    raw_features = extract_features(req.transcript, req.duration or 90.0)

    # 2. Load personal baselines
    db_baselines = db.query(models.Baseline).filter(
        models.Baseline.person_id == req.person_id
    ).all()

    # 3. Compare against baseline
    feature_results = compare_to_baseline(raw_features, db_baselines)

    # 4. Compute CWS
    cws = compute_cws(feature_results)

    # 5. Determine status
    status = determine_status(feature_results, session_count)

    # 6. Generate insight text
    insight_data = generate_insight(
        feature_results, status, cws, person.name, session_count
    )

    # 7. Save session
    week_number = (session_count // 4) + 1
    db_session = models.Session(
        person_id=req.person_id,
        prompt_id=req.prompt_id,
        prompt_text=req.prompt_text,
        transcript=req.transcript,
        duration=req.duration,
        snr_score=25.0,  # placeholder without audio analysis
        context_tags=req.context_tags or [],
        notes=req.notes,
        week_number=week_number,
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)

    # 8. Save features
    for fname, fdata in feature_results.items():
        feature = models.SessionFeature(
            session_id=db_session.id,
            feature_name=fname,
            value=fdata['value'],
            z_score=fdata['z_score'],
            percentile_change=fdata['percentile_change'],
        )
        db.add(feature)

    # 9. Save insight
    db_insight = models.Insight(
        session_id=db_session.id,
        status=status,
        cws_score=cws,
        headline=insight_data['headline'],
        what_changed=insight_data['what_changed'],
        over_window=insight_data['over_window'],
        why_matters=insight_data['why_matters'],
        next_step=insight_data['next_step'],
        signals_flagged=insight_data['signals_flagged'],
    )
    db.add(db_insight)
    db.commit()

    # Update personal baseline with EWMA (running average)
    for fname, fdata in feature_results.items():
        existing = db.query(models.Baseline).filter(
            models.Baseline.person_id == req.person_id,
            models.Baseline.feature_name == fname,
        ).first()

        if existing:
            # EWMA update: only update if this is a "normal" session to avoid contaminating baseline
            if status == 'normal':
                alpha = 0.1  # slow adaptation
                existing.ewma_value = (alpha * fdata['value']) + (1 - alpha) * (existing.ewma_value or existing.mean)
                existing.session_count += 1
        else:
            # No personal baseline yet — create one from this session
            from ..services.insight_engine import POPULATION_BASELINE
            pop = POPULATION_BASELINE.get(fname, {'mean': fdata['value'], 'std': 1.0})
            new_baseline = models.Baseline(
                person_id=req.person_id,
                feature_name=fname,
                mean=pop['mean'],
                std=pop['std'],
                ewma_value=fdata['value'],
                session_count=1,
            )
            db.add(new_baseline)

    db.commit()
    db.refresh(db_session)
    return db_session


@router.post("/", response_model=schemas.SessionResponse)
def create_session(session: schemas.SessionCreate, db: Session = Depends(get_db)):
    person = db.query(models.Person).filter(models.Person.id == session.person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    existing_count = db.query(models.Session).filter(
        models.Session.person_id == session.person_id
    ).count()
    week_number = (existing_count // 4) + 1

    db_session = models.Session(**session.model_dump(), week_number=week_number)
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session


@router.get("/person/{person_id}", response_model=list[schemas.SessionResponse])
def list_sessions(person_id: int, db: Session = Depends(get_db)):
    sessions = (
        db.query(models.Session)
        .filter(models.Session.person_id == person_id)
        .order_by(models.Session.recorded_at.desc())
        .all()
    )
    return sessions


@router.get("/prompts/{person_id}")
def get_prompts(person_id: int, db: Session = Depends(get_db)):
    person = db.query(models.Person).filter(models.Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    prompts = get_all_prompts(person.name)
    session_count = db.query(models.Session).filter(
        models.Session.person_id == person_id
    ).count()
    next_prompt_id = session_count % len(prompts)

    return {"next_prompt": prompts[next_prompt_id], "all_prompts": prompts}


@router.get("/{session_id}", response_model=schemas.SessionResponse)
def get_session(session_id: int, db: Session = Depends(get_db)):
    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session
