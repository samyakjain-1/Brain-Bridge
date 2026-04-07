from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import persons, sessions, trends, reports

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="BrainBridge API",
    description="Longitudinal Cognitive Observation Platform",
    version="1.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(persons.router)
app.include_router(sessions.router)
app.include_router(trends.router)
app.include_router(reports.router)


@app.get("/")
def root():
    return {
        "name": "BrainBridge API",
        "version": "1.0.0",
        "status": "running",
        "description": "Longitudinal Cognitive Observation Platform"
    }


@app.get("/api/health")
def health_check():
    return {"status": "healthy"}
