"""SQLAlchemy models for the local college demo."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Date, ForeignKey, Boolean, Text, UniqueConstraint, Float
from sqlalchemy.orm import relationship
from database import Base

class Admin(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    department = Column(String(100), default="")
    phone = Column(String(30), default="")
    created_at = Column(DateTime, default=datetime.now)

class Teacher(Base):
    __tablename__ = "teachers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    department = Column(String(100), default="")
    phone = Column(String(30), default="")
    created_at = Column(DateTime, default=datetime.now)

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    roll_number = Column(String(40), unique=True, index=True, nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    department = Column(String(100), default="")
    phone = Column(String(30), default="")
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.now)

class Subject(Base):
    __tablename__ = "subjects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    code = Column(String(30), unique=True, nullable=False)
    department = Column(String(100), default="")
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=True)
    geofence_enabled = Column(Boolean, default=False, nullable=False)
    geofence_latitude = Column(Float, nullable=True)
    geofence_longitude = Column(Float, nullable=True)
    geofence_radius_m = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    teacher = relationship("Teacher")

class TimetableEntry(Base):
    __tablename__ = "timetable_entries"
    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    day_of_week = Column(Integer, nullable=False)  # Monday=0 through Sunday=6
    start_time = Column(String(5), nullable=False)
    end_time = Column(String(5), nullable=False)
    room = Column(String(80), default="")
    section = Column(String(80), default="")
    notes = Column(String(300), default="")
    subject = relationship("Subject")
    teacher = relationship("Teacher")

class QRSession(Base):
    __tablename__ = "qr_sessions"
    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(64), unique=True, index=True, nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    expires_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    subject = relationship("Subject")

class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (UniqueConstraint("student_id", "subject_id", "date", name="uq_student_subject_date"),)
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    session_id = Column(Integer, ForeignKey("qr_sessions.id"), nullable=True)
    date = Column(Date, nullable=False)
    timestamp = Column(DateTime, default=datetime.now)
    status = Column(String(10), default="Present")
    source = Column(String(20), default="qr", nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    accuracy_m = Column(Float, nullable=True)
    distance_m = Column(Float, nullable=True)
    student = relationship("Student")
    subject = relationship("Subject")

class Note(Base):
    __tablename__ = "notes"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    filepath = Column(String(500), nullable=False)
    size = Column(Integer, default=0)
    extracted_text = Column(Text, default="")
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    uploaded_at = Column(DateTime, default=datetime.now)
    subject = relationship("Subject")
    teacher = relationship("Teacher")

class Notice(Base):
    __tablename__ = "notices"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(30), default="General")
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    created_at = Column(DateTime, default=datetime.now)
    teacher = relationship("Teacher")
