"""Recurring timetable APIs for teachers, students, and ClassSage."""
from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import TimetableEntry, Subject
from auth import current_any, current_teacher
import schemas

router = APIRouter(prefix="/api/timetable", tags=["Timetable"])
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _dict(item):
    return {
        "id": item.id,
        "subject_id": item.subject_id,
        "subject": item.subject.name if item.subject else "",
        "code": item.subject.code if item.subject else "",
        "teacher": item.teacher.name if item.teacher else "",
        "day_of_week": item.day_of_week,
        "day": DAY_NAMES[item.day_of_week],
        "start_time": item.start_time,
        "end_time": item.end_time,
        "room": item.room or "",
        "section": item.section or "",
        "notes": item.notes or "",
    }


def _validate_times(data):
    if data.start_time >= data.end_time:
        raise HTTPException(400, "End time must be after start time")


@router.get("")
def list_timetable(day_of_week: int = None, ctx=Depends(current_any), db: Session = Depends(get_db)):
    query = db.query(TimetableEntry)
    if day_of_week is not None:
        if day_of_week < 0 or day_of_week > 6:
            raise HTTPException(400, "day_of_week must be between 0 and 6")
        query = query.filter(TimetableEntry.day_of_week == day_of_week)
    return [_dict(x) for x in query.order_by(TimetableEntry.day_of_week, TimetableEntry.start_time).all()]


@router.get("/tomorrow")
def tomorrow_timetable(ctx=Depends(current_any), db: Session = Depends(get_db)):
    tomorrow = date.today() + timedelta(days=1)
    rows = db.query(TimetableEntry).filter(TimetableEntry.day_of_week == tomorrow.weekday()).order_by(TimetableEntry.start_time).all()
    return {"date": tomorrow.isoformat(), "day": DAY_NAMES[tomorrow.weekday()], "classes": [_dict(x) for x in rows]}


@router.post("")
def create_timetable(data: schemas.TimetableIn, teacher=Depends(current_teacher), db: Session = Depends(get_db)):
    _validate_times(data)
    subject = db.get(Subject, data.subject_id)
    if not subject:
        raise HTTPException(404, "Subject not found")
    if subject.teacher_id not in (None, teacher.id):
        raise HTTPException(403, "You can only schedule your own subjects")
    subject.teacher_id = teacher.id
    item = TimetableEntry(teacher_id=teacher.id, **data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return _dict(item)


@router.put("/{entry_id}")
def update_timetable(entry_id: int, data: schemas.TimetableIn, teacher=Depends(current_teacher), db: Session = Depends(get_db)):
    _validate_times(data)
    item = db.get(TimetableEntry, entry_id)
    if not item or item.teacher_id != teacher.id:
        raise HTTPException(404, "Timetable entry not found")
    if not db.get(Subject, data.subject_id):
        raise HTTPException(404, "Subject not found")
    for key, value in data.model_dump().items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return _dict(item)


@router.delete("/{entry_id}")
def delete_timetable(entry_id: int, teacher=Depends(current_teacher), db: Session = Depends(get_db)):
    item = db.get(TimetableEntry, entry_id)
    if not item or item.teacher_id != teacher.id:
        raise HTTPException(404, "Timetable entry not found")
    db.delete(item)
    db.commit()
    return {"message": "Timetable entry deleted"}
