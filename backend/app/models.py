from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    persons = relationship("Person", back_populates="user")


class Person(Base):
    __tablename__ = "persons"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    age = Column(Integer)
    language = Column(String, default="en")
    relationship_to_user = Column(String)  # e.g., "mother", "father"
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="persons")
    sessions = relationship("Session", back_populates="person", order_by="Session.recorded_at")
    baselines = relationship("Baseline", back_populates="person")
    reports = relationship("Report", back_populates="person")


class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("persons.id"), nullable=False)
    prompt_id = Column(Integer)
    prompt_text = Column(Text)
    audio_path = Column(String)
    transcript = Column(Text)
    duration = Column(Float)  # seconds
    snr_score = Column(Float)  # signal-to-noise ratio
    context_tags = Column(JSON, default=list)  # ["poor_sleep", "illness", etc.]
    notes = Column(Text)
    recorded_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    week_number = Column(Integer)  # for demo tracking

    person = relationship("Person", back_populates="sessions")
    features = relationship("SessionFeature", back_populates="session")
    insight = relationship("Insight", back_populates="session", uselist=False)


class SessionFeature(Base):
    __tablename__ = "session_features"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    feature_name = Column(String, nullable=False)  # e.g., "speech_rate", "pause_duration"
    value = Column(Float, nullable=False)
    z_score = Column(Float)  # deviation from baseline
    percentile_change = Column(Float)  # % change from baseline

    session = relationship("Session", back_populates="features")


class Baseline(Base):
    __tablename__ = "baselines"

    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("persons.id"), nullable=False)
    feature_name = Column(String, nullable=False)
    mean = Column(Float, nullable=False)
    std = Column(Float, nullable=False)
    ewma_value = Column(Float)
    session_count = Column(Integer, default=0)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    person = relationship("Person", back_populates="baselines")


class Insight(Base):
    __tablename__ = "insights"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    status = Column(String, nullable=False)  # "normal", "watch", "discuss"
    cws_score = Column(Float)  # Cognitive Wellness Score 0-100
    what_changed = Column(Text)
    over_window = Column(Text)
    why_matters = Column(Text)
    next_step = Column(Text)
    headline = Column(Text)
    signals_flagged = Column(JSON, default=list)

    session = relationship("Session", back_populates="insight")


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("persons.id"), nullable=False)
    generated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    pdf_path = Column(String)
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    summary_text = Column(Text)

    person = relationship("Person", back_populates="reports")
