# Supabase and timetable setup

SmartAttend now supports Supabase Postgres through SQLAlchemy. Supabase provides the database. The FastAPI application still needs to run on a host such as Render, Railway, a VPS, or the college laptop.

## 1. Create the Supabase database

1. Create a Supabase project.
2. Open **Connect** and copy the Postgres **Transaction pooler** connection string.
3. Keep the password private. Do not put it in Flutter, HTML, GitHub, or screenshots.
4. Use the connection string as `DATABASE_URL` after replacing the prefix with the format supported by this project:

```text
postgresql://postgres.<project-ref>:<password>@aws-0-<region>.pooler.supabase.com:6543/postgres
```

`database.py` converts `postgresql://` to the SQLAlchemy `postgresql+psycopg://` driver automatically.

## 2. Configure the backend

Copy `backend/.env.example` to a private `.env` file or configure these values in the hosting provider’s environment settings:

```text
DATABASE_URL=postgresql://postgres.<project-ref>:<password>@aws-0-<region>.pooler.supabase.com:6543/postgres
SECRET_KEY=<long-random-secret>
SEED_DEMO_DATA=false
ALLOWED_HOSTS=<your-api-host>
ALLOWED_ORIGINS=https://<your-web-host>
```

Install dependencies and start the backend:

```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

On first startup, SQLAlchemy creates the SmartAttend tables, including `timetable_entries`. Existing local SQLite databases receive the additive columns already used by the demo.

## 3. Timetable workflow

A teacher opens **Timetable**, selects a subject, chooses the weekday and time, enters the room or section, and adds the class. Students see the weekly timetable and a separate tomorrow view.

CampusCue understands questions such as:

- `What is my schedule tomorrow?`
- `What classes do I have tomorrow?`
- `Show tomorrow's timetable`
- `What is my next class?`

CampusCue reads the teacher-managed timetable and reports the date, time, subject, code, room, and section. If no classes are recorded, it says so instead of guessing.

The schedule API is:

```text
GET  /api/timetable
GET  /api/timetable/tomorrow
POST /api/timetable              teacher only
PUT  /api/timetable/{entry_id}   teacher owner only
DELETE /api/timetable/{entry_id} teacher owner only
```

## 4. Important deployment facts

Supabase is not a complete FastAPI host. It supplies Postgres and optional storage/auth services. You still need to deploy the FastAPI process somewhere that can reach the database.

For a real college deployment, also configure HTTPS, private PDF storage, backups, database row-level security or strict server-side authorization, rate limits, secret rotation, and monitoring. Keep `SEED_DEMO_DATA=false` after the first production setup and change the demo passwords.
