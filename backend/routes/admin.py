"""Admin-only endpoints for SmartAttend college administration."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from auth import current_admin
from models import Admin, Teacher, Student, Subject, Attendance, Note, Notice, TimetableEntry

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/overview")
def overview(admin=Depends(current_admin), db: Session = Depends(get_db)):
    """Return high-level counts; raw student records are not exposed here."""
    return {
        "admin": {"id": admin.id, "name": admin.name, "email": admin.email},
        "counts": {
            "admins": db.query(Admin).count(),
            "teachers": db.query(Teacher).count(),
            "students": db.query(Student).count(),
            "subjects": db.query(Subject).count(),
            "attendance_records": db.query(Attendance).count(),
            "notes": db.query(Note).count(),
            "notices": db.query(Notice).count(),
            "timetable_entries": db.query(TimetableEntry).count(),
        },
        "scope": "full college administration",
    }


@router.get("/users")
def users(admin=Depends(current_admin), db: Session = Depends(get_db)):
    """Return a privacy-minimized account list for Admin account management."""
    return {
        "admins": [{"id": x.id, "name": x.name, "email": x.email} for x in db.query(Admin).all()],
        "teachers": [{"id": x.id, "name": x.name, "email": x.email, "department": x.department or ""} for x in db.query(Teacher).all()],
        "students": [{"id": x.id, "name": x.name, "email": x.email, "roll_number": x.roll_number, "department": x.department or ""} for x in db.query(Student).all()],
    }
