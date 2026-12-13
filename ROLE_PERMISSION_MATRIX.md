# SmartAttend Role-Permission Matrix

## Permission legend

- **Full access** — can create, view, update, or manage the feature.
- **Assigned only** — Teacher access is limited to assigned subjects, sections, and students.
- **Own records** — Student access is limited to the student's own records.
- **View** — read-only access.
- **No access** — the API must reject the operation with HTTP 403.

| Module / permission | Admin | Teacher | Student |
|---|---|---|---|
| View dashboard | Full access | Full access | Full access |
| Manage administrator and teacher accounts | Full access | No access | No access |
| Manage student accounts | Full access | Assigned only | No access |
| Manage college settings, integrations, and backups | Full access | No access | No access |
| Create and manage departments and subjects | Full access | Assigned only | View |
| Create timetable entries | Full access | Assigned only | No access |
| View weekly and tomorrow timetable | Full access | Full access | Full access |
| Generate and disable attendance QR | Full access | Assigned only | No access |
| Scan attendance QR | No access | No access | Full access |
| Configure geofence | Full access | Assigned only | No access |
| View live attendance and reports | Full access | Assigned only | Own records |
| Add or edit manual attendance | Full access | Assigned only | No access |
| Export attendance reports | Full access | Assigned only | Own records |
| Submit attendance dispute or leave request | No access | No access | Full access |
| Review and approve or reject requests | Full access | Assigned only | Own status |
| View excused attendance | Full access | Assigned only | Own records |
| Upload and manage teacher PDF notes | Full access | Own uploads | No access |
| Search notes and ask CampusCue | Full access | Full access | Full access |
| Publish and manage notices | Full access | Own notices | View |
| View notices and approved learning material | Full access | Full access | Full access |
| View audit and login activity | Full access | Own activity | Own activity |
| Change password, update profile, logout all devices | Full access | Full access | Full access |

## Mandatory backend rules

1. Authorization is enforced in FastAPI dependencies and route handlers. Frontend button visibility is not a security control.
2. Admin accounts use the `admin` JWT role and the `admins` database table. Admin login is separate from Teacher and Student login.
3. Teachers must be filtered by their assigned `teacher_id`, subject, section, and college scope before reading or changing records.
4. Students must be filtered by their authenticated `student_id`; a student must never be able to request another student's attendance, profile, requests, or reports by changing an ID in the URL.
5. Password hashes, JWT secrets, Supabase credentials, and Gemini keys are never returned by API responses or placed in browser/mobile code.
6. Sensitive actions such as attendance edits, account changes, request decisions, and settings changes should be recorded in an audit log before production use.
7. Use HTTPS, a strong `SECRET_KEY`, restricted CORS, private storage, backups, rate limiting, and production database migrations before storing real college data.

## Demo Admin login

- Email: `admin@smartattend.com`
- Password: `change-me-now-admin`
- Login role: `admin`

Change this password immediately for any shared or hosted deployment.
