"""CampusCue: a notes-first college assistant with optional Gemini answers."""
import re
from datetime import date, timedelta
from collections import Counter
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Note, Subject, Notice, TimetableEntry
from auth import current_student
from routes.stats import lecture_counts, attended_counts, pct
import schemas
from ai_provider import generate_gemini_answer

router = APIRouter(prefix="/api/classsage", tags=["ClassSage"])
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

DEFINITIONS = {
    "ai": "Artificial intelligence (AI) is the field of building systems that perform tasks that normally need human intelligence, such as learning, reasoning, perception, and language understanding.",
    "artificial intelligence": "Artificial intelligence (AI) is the field of building systems that perform tasks that normally need human intelligence, such as learning, reasoning, perception, and language understanding.",
    "dbms": "A database management system (DBMS) is software that stores, organizes, retrieves, updates, and protects data in databases.",
    "database management system": "A database management system (DBMS) is software that stores, organizes, retrieves, updates, and protects data in databases.",
}

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does", "explain", "find", "for",
    "from", "get", "give", " me", "how", "i", "in", "is", "it", "list", "my", "of", "on", "or", "please",
    "search", "show", "tell", "that", "the", "this", "to", "unit", "what", "where", "which", "with", "you",
    "notes", "note", "material", "pdf", "pdfs", "chapter", "chapters", "topic", "topics", "about", "all",
}


def _subject_from_message(message, subjects):
    low = message.lower()
    for subject in subjects:
        if subject.name.lower() in low or subject.code.lower() in low:
            return subject
    return None


def _attendance(student, db, subject=None):
    lectures = lecture_counts(db)
    attended = attended_counts(db, student_id=student.id)
    rows = []
    total_lectures = total_attended = 0
    subjects = [subject] if subject else db.query(Subject).order_by(Subject.name).all()
    for item in subjects:
        total = lectures.get(item.id, 0)
        present = attended.get((student.id, item.id), 0)
        total_lectures += total
        total_attended += present
        rows.append(f"{item.name} ({item.code}): {present}/{total} attended ({pct(present, total)}%)")
    answer = "\n".join(rows) if rows else "No subjects are available yet."
    return answer + f"\nOverall: {total_attended}/{total_lectures} attended ({pct(total_attended, total_lectures)}%)."


def _tomorrow_schedule(db):
    target = date.today() + timedelta(days=1)
    rows = db.query(TimetableEntry).filter(TimetableEntry.day_of_week == target.weekday()).order_by(TimetableEntry.start_time).all()
    if not rows:
        return f"There are no timetable classes recorded for {DAY_NAMES[target.weekday()]} ({target.isoformat()})."
    lines = [f"Tomorrow is {DAY_NAMES[target.weekday()]} ({target.isoformat()})."]
    lines.extend(f"- {x.start_time}-{x.end_time}: {x.subject.name} ({x.subject.code})" + (f" · Room {x.room}" if x.room else "") + (f" · Section {x.section}" if x.section else "") for x in rows)
    return "\n".join(lines)


def _tokens(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [word for word in words if len(word) >= 2 and word not in STOPWORDS]


def _query_phrases(message):
    low = re.sub(r"\s+", " ", message.lower()).strip()
    phrases = []
    unit = re.search(r"\bunit\s*(\d+|one|two|three|four|five)\b", low)
    if unit:
        number = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5"}.get(unit.group(1), unit.group(1))
        phrases.append(f"unit {number}")
    return phrases


def _sentence_candidates(text):
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return []
    pieces = re.split(r"(?<=[.!?])\s+|\n+", clean)
    return [piece.strip(" -•\t") for piece in pieces if len(piece.strip()) >= 25]


def _search_notes(message, db, subject=None):
    terms = _tokens(message)
    phrases = _query_phrases(message)
    if not terms and not phrases:
        return None, []

    query = db.query(Note)
    if subject:
        query = query.filter(Note.subject_id == subject.id)
    notes = query.order_by(Note.uploaded_at.desc()).all()
    ranked = []
    for note in notes:
        title = f"{note.title} {note.filename}".lower()
        text = (note.extracted_text or "").lower()
        if not text:
            continue
        title_tokens = set(_tokens(title))
        counts = Counter(_tokens(text))
        score = sum(min(counts.get(term, 0), 4) for term in terms)
        score += sum(8 for phrase in phrases if phrase in title or phrase in text)
        score += sum(6 for term in terms if term in title_tokens)
        if score:
            ranked.append((score, note))
    ranked.sort(key=lambda pair: (pair[0], pair[1].uploaded_at), reverse=True)
    if not ranked:
        return None, []

    answer_parts = []
    sources = []
    for score, note in ranked[:2]:
        text = re.sub(r"\s+", " ", note.extracted_text or "").strip()
        sentences = _sentence_candidates(text)
        scored_sentences = []
        for index, sentence in enumerate(sentences):
            sentence_low = sentence.lower()
            overlap = sum(1 for term in terms if re.search(rf"\b{re.escape(term)}\b", sentence_low))
            phrase_hits = sum(1 for phrase in phrases if phrase in sentence_low)
            if overlap or phrase_hits:
                scored_sentences.append((phrase_hits * 5 + overlap, index, sentence))
        scored_sentences.sort(key=lambda item: (item[0], -item[1]), reverse=True)
        selected = []
        for _, index, sentence in scored_sentences:
            if sentence not in selected:
                selected.append(sentence)
            if len(selected) >= 3:
                break
        if not selected:
            selected = [text[:700]]
        answer_parts.append(f"{note.title} ({note.subject.name}):\n" + " ".join(selected)[:1100])
        sources.append({"note_id": note.id, "title": note.title, "subject": note.subject.name, "filename": note.filename})

    return "\n\n".join(answer_parts), sources


@router.post("/chat")
def chat(data: schemas.ChatRequest, student=Depends(current_student), db: Session = Depends(get_db)):
    message = data.message.strip()
    low = message.lower()
    subjects = db.query(Subject).order_by(Subject.name).all()
    subject = _subject_from_message(message, subjects)

    if any(phrase in low for phrase in ("tomorrow", "next day", "next class", "schedule", "timetable", "class tomorrow")):
        return {"assistant": "CampusCue", "answer": _tomorrow_schedule(db), "sources": [], "note": "Read from the teacher-managed timetable."}
    if "subject" in low and any(word in low for word in ("all", "my", "list")):
        answer = "Your subjects:\n" + "\n".join(f"- {item.name} ({item.code})" for item in subjects) if subjects else "No subjects are available yet."
        return {"assistant": "CampusCue", "answer": answer, "sources": []}
    if any(word in low for word in ("attendance", "attended", "percentage", "present")):
        return {"assistant": "CampusCue", "answer": _attendance(student, db, subject), "sources": []}
    if "notice" in low or "announcement" in low:
        notices = db.query(Notice).order_by(Notice.created_at.desc()).limit(10).all()
        answer = "\n".join(f"- {item.title} [{item.category}]: {item.content}" for item in notices) if notices else "There are no notices yet."
        return {"assistant": "CampusCue", "answer": answer, "sources": []}

    answer, sources = _search_notes(message, db, subject)
    if answer:
        ai_answer = generate_gemini_answer(message, answer)
        return {"assistant": "CampusCue", "answer": ai_answer or answer, "sources": sources, "note": "Gemini answer grounded in the most relevant teacher-uploaded PDF sections." if ai_answer else "Answer extracted from the most relevant teacher-uploaded PDF sections."}
    for key, value in sorted(DEFINITIONS.items(), key=lambda item: len(item[0]), reverse=True):
        if re.search(rf"\b{re.escape(key)}\b", low):
            return {"assistant": "CampusCue", "answer": value, "sources": [], "note": "No matching teacher note was indexed."}
    return {"assistant": "CampusCue", "answer": "I could not find an answer in the teacher PDFs. Try a specific topic, unit, subject, attendance question, or notice request.", "sources": []}
