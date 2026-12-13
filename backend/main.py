"""
main.py - SmartAttend FastAPI application entry point.

Run (from the backend folder):
    pip install -r requirements.txt
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
Then open:  http://localhost:8000      (frontend is served by this app)
API docs:   http://localhost:8000/docs
"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database import Base, engine, SessionLocal, BASE_DIR
from models import Admin, Teacher, Student, Subject
from auth import hash_password
from routes import (auth_routes, subjects, students, attendance,
                    notes, notices, reports, dashboard, classsage, timetable, admin)
from sqlalchemy import inspect, text


def seed_demo_data():
    """Create default accounts the first time the app runs."""
    db = SessionLocal()
    try:
        if db.query(Admin).count() == 0:
            db.add(Admin(name="SmartAttend Administrator", email="admin@smartattend.com",
                         password_hash=hash_password("change-me-now-admin"),
                         department="College Administration"))
            db.commit()
        if db.query(Teacher).count() == 0:
            t = Teacher(name="Admin Teacher", email="admin@smartattend.com",
                        password_hash=hash_password("change-me-now-123"), department="Computer Science")
            db.add(t); db.commit(); db.refresh(t)
            for name, code in [("Data Structures", "CS201"), ("Database Management", "CS202"),
                               ("Web Technologies", "CS203")]:
                db.add(Subject(name=name, code=code, department="Computer Science", teacher_id=t.id))
            db.commit()
        if db.query(Student).count() == 0:
            db.add(Student(name="Demo Student", roll_number="STU001", email="student@smartattend.com",
                           department="Computer Science", password_hash=hash_password("change-me-now-456")))
            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    # Additive migration for an earlier local demo database.
    additions = {"subjects": [("geofence_enabled", "BOOLEAN DEFAULT 0"), ("geofence_latitude", "FLOAT"), ("geofence_longitude", "FLOAT"), ("geofence_radius_m", "INTEGER")], "qr_sessions": [("expires_at", "DATETIME")], "attendance": [("source", "VARCHAR(20) DEFAULT 'qr'"), ("latitude", "FLOAT"), ("longitude", "FLOAT"), ("accuracy_m", "FLOAT"), ("distance_m", "FLOAT")], "notes": [("extracted_text", "TEXT")]}
    with engine.begin() as conn:
        inspector = inspect(conn)
        for table, cols in additions.items():
            existing = {c["name"] for c in inspector.get_columns(table)}
            for name, ddl in cols:
                if name not in existing:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}"))
    seed_demo_data()
    yield


app = FastAPI(title="SmartAttend API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

for r in (auth_routes, subjects, students, attendance, notes, notices, reports, dashboard, classsage, timetable, admin):
    app.include_router(r.router)

# Serve the web frontend (must be mounted LAST so /api routes win)
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")
if os.path.isdir(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
