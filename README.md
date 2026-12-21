# Jobsvai

Jobsvai is a modular corporate job portal built with **Django 5.2**, **Tailwind CSS 3**, and **PostgreSQL**. It separates the public job board, candidate dashboard, employer dashboard, shared UI, and core admin/data layer into distinct apps under `web/`.

## Features

- **Public Job Board & Detail Pages**
  - Keyword, location, work mode (`onsite`, `remote`, `hybrid`), and employment type filtering with pagination.
  - Only published jobs from verified companies appear publicly; employers and admins can preview their own draft/closed listings.
  - Salary ranges, featured/verified badges, company info, and an `"Applied"` indicator for signed-in candidates.
- **Authentication & Role-Based Routing**
  - Registration with interactive **Candidate / Employer** role selection, case-insensitive email & username uniqueness checks, password visibility toggles, and `aria-invalid` error states.
  - Role-aware sign-in redirect (candidates → `/candidate/`, employers → `/employer/`, staff → `/admin/`) and `POST`-only sign-out.
  - Global dismissible flash messages and a branded `404` page.
- **Candidate Dashboard (`/candidate/`)**
  - KPI summary cards (total applications, in progress, offers received, saved resumes).
  - Application history with color-coded status badges and withdrawal support.
  - Resume manager: create/upload (`PDF`, `DOC`, `DOCX`, up to 5 MB), skills tags, set primary resume, and delete. Primary resume attaches automatically when applying.
- **Employer Dashboard (`/employer/`)**
  - KPI summary cards (total job posts, published roles, total applicants, shortlisted/offered).
  - Create and edit company profiles (name, location, industry, company size, validated website URL, description).
  - Create job drafts (work mode, employment type, experience level, salary range & currency, description, requirements) once the company is verified, and close/reopen published jobs.
  - Review applicants with cover letters, resume links, and status updates (withdrawn applications are protected from overwriting).
- **Django Admin (`/admin/`) & Health API (`/api/health`)**
  - Manage `User`, `Package`, `Company`, `Job`, `Resume`, and `Application` records, verify companies, and publish draft jobs.
  - `GET /api/health` (and `/api/health/`) checks PostgreSQL connectivity and returns `{"status": "ok", "database": "ok"}` (`503` if unavailable).

## Project Structure

```text
config/                     Django settings, URL routing, WSGI/ASGI, sys.path loader
web/
  shared-ui/                base.html, header/footer/messages, auth templates, 404, Tailwind CSS & JS
  public-website/           Job board listing, search/filters, pagination, and job detail views
  candidate-panel/          Candidate overview, apply/withdraw actions, and resume management
  employer-panel/           Employer overview, company profile, job posts, and applicant review
  web-admin/                Custom User & core models, auth views, context processors, seed command, tests
manage.py
tailwind.config.js
package.json
requirements.txt
.env.example
```

## Tech Stack

- **Backend:** Python 3.12+, Django 5.2.19, `django-environ`, `psycopg2-binary`, `whitenoise`, `gunicorn`
- **Frontend:** Django Templates, Tailwind CSS 3.4, Inter font, vanilla JS (`main.js`)
- **Database:** PostgreSQL

## Setup & Run (Windows PowerShell)

1. **Create a `.env` file** from `.env.example` and configure PostgreSQL:

   ```powershell
   Copy-Item .env.example .env
   ```

   Supported environment variables:

   | Variable | Purpose | Default |
   | --- | --- | --- |
   | `SECRET_KEY` | Django secret key | dev fallback (change in production) |
   | `DEBUG` | Enable debug mode & local media serving | `True` |
   | `ALLOWED_HOSTS` | Comma-separated hostnames | `localhost,127.0.0.1` |
   | `DATABASE_URL` | Full PostgreSQL URL (overrides `DB_*` when set) | *(empty)* |
   | `DB_NAME` | PostgreSQL database name | `jobsvai` |
   | `DB_USER` | PostgreSQL user | `postgres` |
   | `DB_PASSWORD` | PostgreSQL password | *(empty)* |
   | `DB_HOST` | PostgreSQL host | `localhost` |
   | `DB_PORT` | PostgreSQL port | `5432` |
   | `DB_SSLMODE` | PostgreSQL SSL mode | `prefer` (localhost) / `require` (remote) |

2. **Install Python & Node dependencies:**

   ```powershell
   pip install -r requirements.txt
   npm.cmd install
   ```

   *(Use `npm.cmd` if PowerShell execution policy blocks `npm.ps1`.)*

3. **Build Tailwind CSS:**

   ```powershell
   npm.cmd run css:build
   ```

   For live rebuilds while editing templates or `web/shared-ui/static/src/input.css`:

   ```powershell
   npm.cmd run css:watch
   ```

   `web_admin.context_processors.asset_version` appends `?v=<mtime>` to `app.css` and `main.js` automatically so browsers always load freshly rebuilt assets without needing a hard refresh.

4. **Apply migrations & create an admin account:**

   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```

5. **Start the development server:**

   ```powershell
   python manage.py runserver
   ```

   Open `http://127.0.0.1:8000/`.

## Seed Demo Data (Junagadh & Saurashtra)

Populate the database with **5 verified employers** (10 published jobs across Junagadh, Rajkot, Veraval, Keshod, and Jetpur), **3 packages**, **5 candidates with resumes**, and **10 applications**:

```powershell
python manage.py seed_demo_data
```

The command is idempotent and safe to re-run. All demo accounts use the password **`DemoPass123!`**.

- **Employers:** `girnar_hr`, `saurashtra_infotech`, `somnath_marine`, `keshod_agro`, `jetpur_textiles`
- **Candidates:** `aarav_patel`, `diya_mehta`, `kabir_jadeja`, `priya_solanki`, `rohan_gohel`

## Key Routes

| Route | Description |
| --- | --- |
| `/` | Public job board with search, filters, and pagination |
| `/jobs/<slug>/` | Job detail page and application form |
| `/accounts/register/` | Create a candidate or employer account |
| `/accounts/login/` | Sign in (redirects to role dashboard) |
| `/accounts/logout/` | Sign out (`POST` only) |
| `/candidate/` | Candidate dashboard (applications & resumes) |
| `/employer/` | Employer dashboard (company, job posts, applicants) |
| `/admin/` | Django Admin (company verification & job publishing) |
| `/api/health` | Database connectivity health check |

## Database Models

All core models live in [models.py](web/web-admin/web_admin/models.py):

- `User` (`users`) — Custom `AbstractUser` with unique `email`, `role` (`candidate`, `employer`, `admin`), `phone`, and `is_verified`.
- `Package` (`web_packages`) — Subscription tiers and job posting limits.
- `Company` (`web_companies`) — Employer company profile linked to `owner` and optional `package`.
- `Job` (`web_jobs`) — Job listing with work mode, employment type, experience level, salary range, and status (`draft`, `published`, `closed`).
- `Resume` (`web_resumes`) — Candidate resume with skills JSON list, experience years, optional file upload, and primary flag.
- `Application` (`web_applications`) — Unique `(job, candidate)` application linking optional resume, cover letter, and review status.
