# SmartAttend – QR Based Attendance Management System

FastAPI + SQLite backend · HTML/CSS/JS web frontend · Flutter mobile app

## Folder structure
```
smart_attendance_portal/
├── frontend/            Web app (served by the backend)
│   ├── index.html, login.html
│   ├── assets/{css,js,images}
│   ├── student/         dashboard, scan-attendance, attendance-history, notices, notes, profile
│   └── teacher/         dashboard, generate-qr, students, subjects, reports, upload-notes, manage-notices, profile
├── backend/             FastAPI (main.py, database.py, models.py, auth.py, schemas.py, routes/)
└── smartattend_app/     Flutter app (builds the APK)
```

## 1. Run the backend + web app
```
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
Open http://localhost:8000  (API docs: /docs). `attendance.db` is created on first run.

| Role    | Email                    | Password   |
|---------|--------------------------|------------|
| Teacher | admin@smartattend.com    | admin123   |
| Student | student@smartattend.com  | student123 |

Excel-imported students get their **roll number as the initial password**.
Browser camera scanning needs `localhost` or HTTPS.

## 2. Build the Android APK
Install Flutter + Android SDK, then:
```
cd smartattend_app
./setup.sh          # Windows: setup.bat
```
APK: `smartattend_app/build/app/outputs/flutter-apk/app-release.apk`

In the app's login screen > Server settings, set the URL:
- Android emulator: `http://10.0.2.2:8000`
- Real phone (same Wi-Fi): `http://<your-PC-IP>:8000`

## Security
JWT auth · pbkdf2 password hashing · role-based access (403 for wrong role) ·
QR expires after 30 s (server clock) · one attendance per student/subject/day (DB unique constraint).
Set `SECRET_KEY` env var in production.

## Note on the Flutter app
The backend was tested end-to-end (login, RBAC, QR generate/scan/duplicate/expiry, Excel import/export).
The Flutter source could not be compiled in the authoring sandbox, so run `flutter analyze` first;
if a package version conflicts, run `flutter pub upgrade --major-versions`.

## Free college-demo features in this package

This version includes five demo features requested by Ishaan Keluskar:

1. **Strict server-side geofencing:** teachers set a subject location and radius. The server calculates Haversine distance, checks GPS accuracy, and rejects scans outside the radius. GPS is never mathematically 100% accurate, so the app records the supplied accuracy and distance for review.
2. **Teacher-controlled QR:** QR sessions stay active until the teacher taps **Disable attendance**. Duplicate attendance is still blocked by the database.
3. **CampusCue:** a free notes-first assistant. Students can ask for Unit 1 notes, definitions, attendance, subjects, or notices. Uploaded PDFs are indexed with PyMuPDF-compatible `pypdf` extraction and answers include source note names.
4. **Student attendance queries:** CampusCue answers all-subject and single-subject attendance questions.
5. **Student notice and notes queries:** CampusCue searches teacher notices and old uploaded PDFs.
6. **Focused CampusCue answers:** search ranks title, subject, phrases, and matching sentences, then returns only the most relevant PDF sections instead of a large unrelated extract.
7. **Old-PDF reindexing:** after upgrading an existing local database, a teacher can rebuild the PDF text index with `POST /api/notes/reindex` from `/docs`.
8. **Teacher timetable:** teachers can add recurring weekday classes with time, room, section, and notes. Students can view the weekly timetable and tomorrow's classes.
9. **CampusCue schedule answers:** CampusCue answers questions such as “What classes do I have tomorrow?” from the teacher-managed timetable instead of guessing.
10. **Supabase-ready database:** set `DATABASE_URL` to a Supabase Postgres pooler URL. SQLite remains the default for local demos.
11. **CampusCue AI mode:** set `GEMINI_API_KEY` on the backend to let Gemini rewrite retrieved teacher-note context into a concise answer. Without the key, CampusCue uses the local deterministic answer and still works offline.

### Local demo

Install backend packages and run from `backend`:

```cmd
python -m pip install -r requirements.txt
set APP_ENV=development
set SECRET_KEY=local-demo-secret-123456789
set SEED_DEMO_DATA=true
set ENABLE_API_DOCS=true
set ALLOWED_HOSTS=*
set ALLOWED_ORIGINS=*
set DATABASE_URL=sqlite:///./attendance.db
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

The teacher web panel is `/teacher/generate-qr.html`. The student CampusCue page is `/student/classsage.html`. The demo accounts are `admin@smartattend.com` / `change-me-now-123` and `student@smartattend.com` / `change-me-now-456`.

To enable optional Gemini answers, set these backend-only variables before starting FastAPI:

```text
GEMINI_API_KEY=your-key
GEMINI_MODEL=gemini-2.5-flash-lite
```

CampusCue sends Gemini only the student question and the most relevant teacher-note excerpts. Attendance, timetable, notices, and authorization remain database-backed. Never put `GEMINI_API_KEY` in Flutter, browser JavaScript, or Git.

If PDFs were uploaded before the searchable-text update, log in as a teacher at `/docs`, authorize with the teacher token, and run `POST /api/notes/reindex`. A PDF containing only scanned images has no selectable text; it must be OCR-processed before CampusCue can search its content.

### Supabase deployment

Read `SUPABASE_SETUP.md` and copy `backend/.env.example`. Supabase provides the Postgres database, but the FastAPI application still needs a host. Set `DATABASE_URL`, `SECRET_KEY`, `SEED_DEMO_DATA=false`, and production CORS/host values in the backend host environment. Do not put database URLs, Supabase service keys, or Gemini keys in the Flutter app.

### Android camera fix

The Flutter ZIP does not commit generated Android platform files. Run `smartattend_app\setup.bat` once from the Flutter project folder. It generates the Android project, adds camera and location permissions, installs dependencies, and builds a fresh APK. The scanner explicitly requests camera permission and starts the camera controller. Read `smartattend_app/ANDROID_CAMERA_FIX.md` before building.

This is a local demonstration build. For real student data, add authentication hardening, college tenancy, PostgreSQL, private object storage, backups, HTTPS, and professional security testing.


## Three-role permission policy

This package includes the professional three-role policy in `ROLE_PERMISSION_MATRIX.md` and `docs/ROLE_PERMISSION_MATRIX.png`. The permission wording is intentionally clear: **Assigned only** means a Teacher can work only with assigned subjects, sections, and students; **Own records** means a Student can access only their own data.

This package adds a separate Admin role in the `admins` table, Admin login, JWT role validation, and the Admin-only endpoints `/api/admin/overview` and `/api/admin/users`. The demo Admin account is:

| Role | Email | Password |
|---|---|---|
| Admin | `admin@smartattend.com` | `change-me-now-admin` |

Change the demo password before hosting. Backend authorization is required; hiding a web or Flutter button does not provide security. See `ROLE_PERMISSION_MATRIX.md` for the complete policy and production security checklist.
"# Web-Service" 
