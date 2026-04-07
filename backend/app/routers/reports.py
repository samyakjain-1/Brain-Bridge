from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas
from datetime import datetime, timezone

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("/{person_id}/generate")
def generate_report(person_id: int, db: Session = Depends(get_db)):
    person = db.query(models.Person).filter(models.Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    # Get all sessions with insights
    sessions = (
        db.query(models.Session)
        .filter(models.Session.person_id == person_id)
        .order_by(models.Session.recorded_at.asc())
        .all()
    )

    if not sessions:
        raise HTTPException(status_code=400, detail="No sessions found")

    # Get baselines
    baselines = db.query(models.Baseline).filter(
        models.Baseline.person_id == person_id
    ).all()

    # Get latest insight
    latest_session = sessions[-1]
    latest_insight = db.query(models.Insight).filter(
        models.Insight.session_id == latest_session.id
    ).first()

    # Build signal changes table
    signal_changes = []
    for feature in db.query(models.SessionFeature).filter(
        models.SessionFeature.session_id == latest_session.id
    ).all():
        baseline = next(
            (b for b in baselines if b.feature_name == feature.feature_name), None
        )
        signal_changes.append({
            "signal": feature.feature_name,
            "current_value": round(feature.value, 2),
            "baseline_mean": round(baseline.mean, 2) if baseline else None,
            "delta_percent": round(feature.percentile_change, 1) if feature.percentile_change else None,
            "z_score": round(feature.z_score, 2) if feature.z_score else None,
        })

    # Build CWS trend
    cws_trend = []
    for s in sessions:
        insight = db.query(models.Insight).filter(models.Insight.session_id == s.id).first()
        if insight and insight.cws_score is not None:
            cws_trend.append({
                "week": s.week_number,
                "cws": round(insight.cws_score, 1),
                "status": insight.status,
                "date": s.recorded_at.isoformat()
            })

    # Build summary text
    summary_parts = []
    if latest_insight:
        summary_parts.append(latest_insight.headline or "")
        summary_parts.append(latest_insight.what_changed or "")
        summary_parts.append(latest_insight.over_window or "")
        summary_parts.append(latest_insight.why_matters or "")
        summary_parts.append(latest_insight.next_step or "")

    summary_text = " ".join([p for p in summary_parts if p])

    # Create report record
    report = models.Report(
        person_id=person_id,
        period_start=sessions[0].recorded_at,
        period_end=sessions[-1].recorded_at,
        summary_text=summary_text,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return {
        "report_id": report.id,
        "person_name": person.name,
        "person_age": person.age,
        "period": {
            "start": sessions[0].recorded_at.isoformat(),
            "end": sessions[-1].recorded_at.isoformat(),
            "total_sessions": len(sessions),
        },
        "current_status": latest_insight.status if latest_insight else "unknown",
        "cws_score": latest_insight.cws_score if latest_insight else None,
        "summary": summary_text,
        "signal_changes": signal_changes,
        "cws_trend": cws_trend,
        "insight": {
            "headline": latest_insight.headline if latest_insight else None,
            "what_changed": latest_insight.what_changed if latest_insight else None,
            "over_window": latest_insight.over_window if latest_insight else None,
            "why_matters": latest_insight.why_matters if latest_insight else None,
            "next_step": latest_insight.next_step if latest_insight else None,
        }
    }


@router.get("/{person_id}", response_model=list[schemas.ReportResponse])
def list_reports(person_id: int, db: Session = Depends(get_db)):
    reports = (
        db.query(models.Report)
        .filter(models.Report.person_id == person_id)
        .order_by(models.Report.generated_at.desc())
        .all()
    )
    return reports
