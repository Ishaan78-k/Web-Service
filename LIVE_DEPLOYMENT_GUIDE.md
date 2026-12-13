# SmartAttend live deployment guide

This guide explains where to change settings and how to run SmartAttend locally, enable CampusCue Gemini answers, connect Supabase, host the FastAPI backend, and connect the Android app.

## 1. Extract the newest project

Download and extract:

`smart_attendance_portal_campuscue_ai_supabase_final.zip`

The important project folder is:

```text
smart_attendance_portal_campuscue_ai_supabase_final
└── smart_attendance_portal
```

Do not use the older `smart_attendance_portal_hardened` or `smart_attendance_portal_geofence_hardened` folders.

## 2. Run locally first

Open PowerShell:

```powershell
cd "$HOME\Downloads\smart_attendance_portal_campuscue_ai_supabase_final\smart_attendance_portal\backend"
py -m pip install -r requirements.txt
$env:SECRET_KEY="local-demo-secret-123456789"
$env:SEED_DEMO_DATA="true"
py -m uvicorn main:app --host 0.0.0.0 --port 8000
```

Keep this terminal open.

Open the laptop web app:

```text
http://localhost:8000
```

Teacher account:

```text
admin@smartattend.com
change-me-now-123
```

Student account:

```text
student@smartattend.com
change-me-now-456
```

## 3. Enable CampusCue Gemini AI

Create a Gemini API key in Google AI Studio. Then open a new PowerShell window and run:

```powershell
$env:GEMINI_API_KEY="PASTE_YOUR_KEY_HERE"
$env:GEMINI_MODEL="gemini-2.5-flash-lite"
```

Start the backend in that same window:

```powershell
cd "$HOME\Downloads\smart_attendance_portal_campuscue_ai_supabase_final\smart_attendance_portal\backend"
py -m uvicorn main:app --host 0.0.0.0 --port 8000
```

For every new terminal window, set the environment variables again. To save the key permanently for your Windows user, use:

```powershell
setx GEMINI_API_KEY "PASTE_YOUR_KEY_HERE"
setx GEMINI_MODEL "gemini-2.5-flash-lite"
```

Close and reopen PowerShell after using `setx`.

The key is read by:

```text
backend\ai_provider.py
```

Never put this key inside Flutter, `frontend`, GitHub, or a screenshot.

## 4. Connect the Android phone locally

Find the laptop Wi-Fi address:

```powershell
ipconfig
```

Find the Wi-Fi IPv4 address, for example `192.168.227.172`.

The phone and laptop must use the same Wi-Fi. Allow Python through Windows Firewall if needed.

Build the APK from:

```powershell
cd "$HOME\Downloads\smart_attendance_portal_campuscue_ai_supabase_final\smart_attendance_portal\smartattend_app"
.\setup.bat
```

Install:

```text
build\app\outputs\flutter-apk\app-release.apk
```

In the app’s Server Settings, enter:

```text
http://YOUR_LAPTOP_IPV4:8000
```

Example:

```text
http://192.168.227.172:8000
```

## 5. Create a Supabase database

1. Create a project in Supabase.
2. Open **Connect**.
3. Copy the Postgres **Transaction pooler** connection string.
4. Keep the database password private.
5. The connection looks similar to:

```text
postgresql://postgres.PROJECT_REF:PASSWORD@aws-0-REGION.pooler.supabase.com:6543/postgres
```

The backend automatically converts this to the SQLAlchemy psycopg driver.

## 6. Configure Supabase for the backend

On the backend host, set:

```text
DATABASE_URL=postgresql://postgres.PROJECT_REF:PASSWORD@aws-0-REGION.pooler.supabase.com:6543/postgres
SECRET_KEY=CREATE_A_LONG_RANDOM_SECRET
SEED_DEMO_DATA=false
ALLOWED_HOSTS=your-api-domain.com
ALLOWED_ORIGINS=https://your-web-domain.com
GEMINI_API_KEY=YOUR_GEMINI_KEY
GEMINI_MODEL=gemini-2.5-flash-lite
```

The template is here:

```text
backend\.env.example
```

Do not upload `.env` to GitHub.

When the backend starts for the first time, it creates the SmartAttend tables in Supabase, including `timetable_entries`.

## 7. Host the FastAPI backend

Use a Python host that supports a long-running FastAPI process. Create a service using:

```text
Root directory: backend
Build command: pip install -r requirements.txt
Start command: uvicorn main:app --host 0.0.0.0 --port $PORT
```

Add all environment variables from step 6 in the host’s Environment Variables or Secrets page.

After deployment, test:

```text
https://YOUR-API-DOMAIN/docs
```

If `/docs` opens, the backend is reachable.

## 8. Connect the live web app

If the same FastAPI service serves the frontend, open:

```text
https://YOUR-API-DOMAIN
```

If the frontend is hosted separately, set the browser API base before login:

```javascript
localStorage.setItem('api_base', 'https://YOUR-API-DOMAIN');
```

Then reload the frontend.

For a custom domain, a common arrangement is:

```text
https://app.yourdomain.com  → web frontend
https://api.yourdomain.com  → FastAPI backend
```

Set `ALLOWED_ORIGINS` to the exact HTTPS frontend address.

## 9. Connect the live Android app

Change the default server URL in the Flutter app only if your app currently hardcodes one. Search inside:

```text
smartattend_app\lib\api.dart
```

The preferred method is to use the app’s Server Settings screen and enter:

```text
https://YOUR-API-DOMAIN
```

Rebuild:

```powershell
cd "$HOME\Downloads\smart_attendance_portal_campuscue_ai_supabase_final\smart_attendance_portal\smartattend_app"
.\setup.bat
```

Install the new APK. HTTPS is required for a real hosted deployment.

## 10. First production checklist

Before real student use:

- Change both demo passwords.
- Set `SEED_DEMO_DATA=false`.
- Use a long random `SECRET_KEY`.
- Use HTTPS only.
- Restrict `ALLOWED_HOSTS` and `ALLOWED_ORIGINS`.
- Keep Gemini and Supabase secrets on the backend.
- Enable Supabase backups and review database access.
- Use private storage for uploaded PDFs.
- Test login, QR attendance, geofencing, timetable, PDF search, and CampusCue.
- Do not treat Gemini output as an attendance decision. Attendance and timetable facts remain database-controlled.

Supabase supplies the database. It does not replace the FastAPI application host. A live deployment needs both a Supabase project and a host for the FastAPI backend.
