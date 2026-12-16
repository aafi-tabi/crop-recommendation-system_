# Crop Recommendation System — Part B (Web Application)

SE-108 Software Engineering project, University of Gujrat.
FastAPI + scikit-learn + **Microsoft SQL Server** + HTML/CSS/JavaScript.

## Architecture (Week 9: Layered + Client–Server)

```
Browser (HTML/CSS/JS)            <- Presentation layer   static/
   |  HTTP + JSON
FastAPI routers (controllers)    <- Application layer    app/routers/   (auth, farmer, expert, admin)
   |  role checks in app/deps.py                          (server-side authorisation, NFR-2)
ml_service.py  +  SQLAlchemy     <- Business/data layer  app/ml_service.py, app/models.py
   |
MS SQL Server  +  ml/model.joblib
```

## Run it on your computer (about 10 minutes)

**1. Install** Python 3.10+, SQL Server (Express is free) and the
[Microsoft ODBC Driver 17 or 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server).

**2. Create the empty database** (SSMS, or in a terminal: `sqlcmd -S localhost\SQLEXPRESS -E -Q "CREATE DATABASE CropRecommendation"`).
The tables are created automatically on first start. `db/schema.sql` shows the same tables as plain T-SQL for your report.

**3. Install packages**
```
pip install -r requirements.txt
```

**4. Configure**: copy `.env.example` to `.env` and fix `DB_SERVER` (see it in SSMS's connect dialog).
If you use ODBC Driver 18, set `DB_DRIVER=ODBC Driver 18 for SQL Server`.

**5. Train the model** (already done in this zip, only needed if `ml/model.joblib` is missing)
```
python ml/train.py
```

**6. Start**
```
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 — API docs are at http://127.0.0.1:8000/docs

## Demo accounts (created automatically)

| Role   | Email             | Password    |
|--------|-------------------|-------------|
| Admin  | admin@crop.app    | Admin@123   |
| Expert | expert@crop.app   | Expert@123  |
| Farmer | register yourself on the login page | |

Change these passwords before a public deployment.

## Demo script for your teacher (3 minutes)

1. Register a farmer, log in. Enter the rice example: N 90, P 42, K 43, temp 20.9, humidity 82, pH 6.5, rain 202.9 → rice is first.
2. Leave rainfall empty, then try pH 15 → clear error messages, nothing saved.
3. Open **My history** → the saved result appears.
4. Log out, log in as expert → add advice to the farmer's recommendation.
5. Log back in as the farmer → advice shows in history.
6. Log in as admin → change a user's role, add/edit/delete a crop.
7. Try opening `/api/admin/users` as a farmer in `/docs` → 403 (server enforces roles).

## Making it a public link (NFR-5)

The documentation leaves hosting "to be decided". Easiest options:

- **Quick demo from your laptop:** install `ngrok`, run `ngrok http 8000` while uvicorn runs → you get a public https link (works with your local SQL Server).
- **Real hosting:** a Windows VPS/Azure VM with SQL Server Express, run
  `uvicorn app.main:app --host 0.0.0.0 --port 80`. (Free Python hosts such as Render/PythonAnywhere do not offer SQL Server, so use an Azure SQL database with a `DATABASE_URL` in that case.)

## Requirement coverage

| ID | Where |
|----|-------|
| FR-1 register | `routers/auth.py` `/api/auth/register` |
| FR-2 login/logout | `routers/auth.py`, logout button in `static/app.js` |
| FR-3, FR-4 input + validation | `ml_service.validate`, form in `static/app.js` |
| FR-5 top-3 crops with scores | `ml_service.predict_top3`, `routers/farmer.py` |
| FR-6 history | `/api/history` |
| FR-7 expert advice | `routers/expert.py` |
| FR-8 manage users/roles | `routers/admin.py` `/users` |
| FR-9 manage crops | `routers/admin.py` `/crops` |
| NFR-1 hashed passwords | `security.py` (bcrypt) |
| NFR-2 role access | `deps.py` `require_roles` |
| NFR-3 under 3 s | measured ≈ 50 ms; see `X-Response-Time-ms` header |
| NFR-4 units + messages | form hints and error list |
| NFR-6 no crash on bad input | validation + global error handler |

## Files

```
app/        backend (config, models, routers, ml_service, seed)
static/     frontend (index.html, style.css, app.js)
ml/         your explore.py, train.py, predict.py, dataset, model.joblib
db/         schema.sql (T-SQL of the 6 tables)
```

## Deploy this project as a public demo

See [`DEPLOY_GUIDE.md`](DEPLOY_GUIDE.md) for the prepared Render + Neon
PostgreSQL deployment. The project includes `render.yaml` and
`requirements-render.txt` for that setup. Set the hosted database URL and new
admin/expert passwords as private environment variables before first startup.
