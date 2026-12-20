# Smart Institutional Operations and Information System
Trends High School, Hassan Abdal — final year project.

Flutter Web (Admin + Teacher) · Flutter Android (Teacher, Parent) · FastAPI · PostgreSQL · REST/JSON.
Shared contracts live in `docs/` (`API_CONTRACT.md`, `DATABASE_SCHEMA.md`, `INTEGRATION_GUIDE.md`). Read those first.

> **Honest status (read this).**
> - **Student console removed (2026-11-28):** the system now has only three roles (admin, teacher, parent). The student
>   changes (backend, tests, Flutter, docs, migration `0003_remove_student_role`) have **not** been run yet: the
>   236-test result below was before this change. Run `pytest` and `flutter analyze` and fix anything they report.
> - **Backend:** all 236 automated tests pass on SQLite (run on Windows, Python 3.11, 2026-10-27). Not yet
>   verified: the Alembic migrations and the PostgreSQL-specific behaviour (run `pytest` against PostgreSQL, see
>   *Testing*), and Firebase push notifications (need real credentials).
> - **Flutter:** compiled and run, and tested by hand in December 2026. Web app: Admin and Teacher logins and
>   modules work. Android app on an emulator: Parent login and all parent screens work. Not yet verified: a real
>   phone and release builds.

## Who owns what
| | Member 1 (Faizan) | Member 2 (Matee) |
|---|---|---|
| Modules | Auth & roles, students & parents, teachers, classes/sections/subjects, attendance, leave, reports & PDF | Homework, exams/marks/results, fees, timetable, calendar & events, announcements & notifications, complaints & feedback |

Files marked `TEMPORARY STUB` (in `backend/app/core/`, `backend/app/modules/auth_stub/`,
`backend/migrations/versions/0001_core_foundation.py`, `backend/seeds/seed_core.py`, `backend/tests/conftest.py`)
were written by Member 2 only so his modules can run before Member 1's code is merged. **Member 1 replaces
them with the real versions**; see "Merging with Member 1" below.

## Backend setup (Member 2 modules)
Requirements: Python 3.11+ (written for 3.13), PostgreSQL 16.

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows   (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt

copy .env.example .env            # Linux/macOS: cp .env.example .env
# edit .env: DATABASE_URL, JWT_SECRET_KEY (long random string), SEED_DEFAULT_PASSWORD
```
Create the database once (psql):
```sql
CREATE USER school_user WITH PASSWORD 'your-password';
CREATE DATABASE school_db OWNER school_user;
CREATE DATABASE school_test_db OWNER school_user;   -- optional, only for PostgreSQL test runs
```
Then, from `backend/`:
```bash
alembic upgrade head              # creates all tables (0001 = temporary core stub, 0002 = Member 2 tables)
python -m seeds.seed_core         # DEMO foundation data (temporary stub) - demo accounts only!
python -m seeds.seed_ops          # grade scale, fee heads/fees, period timings, holidays, samples
uvicorn app.main:app --reload     # http://localhost:8000
```
API docs: http://localhost:8000/docs · health check: http://localhost:8000/health

### Demo accounts (created by `seed_core`, password = `SEED_DEFAULT_PASSWORD` from your `.env`)
| login_id | role | platform |
|---|---|---|
| `admin` | admin | web |
| `t.ahmed`, `t.fatima` | teacher | web or mobile |
| `p.ali`, `p.sara` | parent | mobile |

Sign in with the **login ID** (for example `admin` or `t.ahmed`), not the email address.

Login: `POST /api/v1/auth/login` with header `X-Client-Platform: web` or `mobile` and body
`{"login_id": "...", "password": "..."}`. Then send `Authorization: Bearer <access_token>`.

## Testing
```bash
cd backend
pytest                            # default: in-memory SQLite, needs no PostgreSQL
```
Against PostgreSQL (also exercises the Alembic migrations; **use a separate database, every test wipes tables**):
```bash
set TEST_DATABASE_URL=postgresql+psycopg2://school_user:your-password@localhost:5432/school_test_db
pytest
```
`backend/tests/ops/` has 182 test functions covering each module's happy path, validation errors, and
access control (401 without a token, 403 for the wrong role, 404 for another family's records).
All 236 pass on SQLite. The PostgreSQL run (which also exercises the migrations) has not been done yet.

## Flutter apps
Requires the Flutter SDK (written against 3.47) plus Android Studio for the Android app. `flutter doctor` must
show Flutter, Android toolchain and Chrome as OK (the Visual Studio line is not needed).

One-time setup, from the repository root:
```bash
cd packages/ops_features && flutter pub get && flutter analyze && cd ../..
flutter create --org pk.edu.trends --project-name trends_mobile --platforms android mobile_app
flutter create --project-name trends_web --platforms web web_app
```
`flutter create` generates the platform folders; then keep the committed `lib/main.dart`, `pubspec.yaml` and
`mobile_app/android/app/src/debug/AndroidManifest.xml` (overwrite the generated ones) and delete the generated
`test/widget_test.dart` in both apps. Then `flutter pub get` inside each app.

Run (start the backend first, see above):
```bash
cd web_app
flutter run -d chrome --web-port 5000 --dart-define=API_BASE_URL=http://localhost:8000/api/v1

cd ../mobile_app
flutter run -d emulator-5554 --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1     # Android emulator (10.0.2.2 = your PC)
```
For a real phone use `http://<your-PC-IP>:8000/api/v1` and start the backend with `--host 0.0.0.0`.

**Android build notes.** The first build takes 5-15 minutes (it downloads Gradle and the Android dependencies).
The app needs NDK `28.2.13676358` (install with `sdkmanager "ndk/28.2.13676358"` or Android Studio > SDK Manager >
SDK Tools) and Android platform 36. `mobile_app/android/build.gradle.kts` forces plugins to compile against API 36.
The backend must be running before you sign in, or the app shows "Cannot reach the server".
Web port 5000 is in the backend's `CORS_ORIGINS`; if you use another port, add it there.
Platform rule: `admin` can only sign in on the web app; `parent` only on the mobile app (teachers on both). There is no student login: students are records only.

## What is implemented
| Module | Backend | Flutter screens |
|---|---|---|
| Homework & assignments (create, due dates, attachment, parent view; there are no student accounts, so no student submission) | tests pass (SQLite) | compiled, tested manually (web and emulator) |
| Exams, marks, grade scale, results, publish | tests pass (SQLite) | compiled, tested manually (web and emulator) |
| Fees (heads, structures, invoices, admin-recorded payments, reversals, statements) | tests pass (SQLite) | compiled, tested manually (web and emulator) |
| Timetable (periods, slots, clash checks, grids) | tests pass (SQLite) | compiled, tested manually (web and emulator) |
| Calendar & events (audience-filtered) | tests pass (SQLite) | compiled, tested manually (web and emulator) |
| Announcements & notifications (in-app inbox) | tests pass (SQLite) | compiled, tested manually (web and emulator) |
| Complaints & feedback | tests pass (SQLite) | compiled, tested manually (web and emulator) |
| Read-only lookup endpoints for the Flutter forms | written | n/a |

Flutter: `packages/ops_features` holds every screen, the login page and the role dashboards (admin, teacher,
parent). `web_app/` and `mobile_app/` are thin apps that only start it. Fees screens and the dashboards were
added last. Only the admin and parents see fees. Homework attachments cannot be opened in the app yet.

## Known limitations / setup still needed
- **Push notifications:** off (`FCM_ENABLED=false`). The in-app inbox works without Firebase. To enable later:
  Firebase project → add the Android app → put `google-services.json` in `mobile_app/android/app/` (git-ignored)
  → service-account key path in `FCM_CREDENTIALS_FILE` → `FCM_ENABLED=true`. The sender code is **untested**
  and needs real credentials to test.
- **No online payments:** fees are recorded by the admin only (project decision).
- **Platform rule** (admin web only, parents mobile only) is enforced at login using a header sent by
  the client. It is a product restriction, not a security boundary; real protection is the per-endpoint role
  and ownership checks.
- **Announcements:** scheduled publishing is not implemented (an announcement is published when its status
  is set to `published`).
- **PDFs:** owned by Member 1. Member 2 only supplies data functions (see `docs/API_CONTRACT.md` section 5).
- Default grade bands, fee heads and amounts, period timings and subjects are placeholders to customise.

## Merging with Member 1
1. Both agree the three docs in `docs/` (set the Status line to AGREED).
2. Member 1 adds his real `app/core/*`, auth module, models, `0001_core_foundation` migration, `seed_core.py`
   and `tests/conftest.py`, replacing the stub versions (his must keep the names listed in each stub's header).
3. Delete `backend/app/modules/auth_stub/` and its `include_router` line in `app/main.py`.
4. Change only the import block in `backend/app/modules/ops_common/core_refs.py` (and `app/db_models.py`) to point at his models.
5. Run `pytest` again.

## Git workflow
Branches `m1/<topic>` and `m2/<topic>`, small pull requests, the other member reviews. Never commit `.env`,
Firebase files or uploads (`.gitignore` covers them). Details: `docs/INTEGRATION_GUIDE.md`.
