"""Configuration. Everything can be overridden with environment variables or a .env file."""
import os
from pathlib import Path
from urllib.parse import quote_plus

BASE_DIR = Path(__file__).resolve().parent.parent

# Load simple KEY=VALUE pairs from .env (no extra package needed)
_env = BASE_DIR / ".env"
if _env.exists():
    for line in _env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def build_database_url() -> str:
    """SQL Server is the project database. SQLite is only a fallback so the app can run
    on a machine that has no SQL Server (set DB_ENGINE=sqlite)."""
    if os.getenv("DATABASE_URL"):
        # Render/Neon commonly provide postgresql:// URLs. Explicitly select
        # psycopg v3 so SQLAlchemy does not look for the psycopg2 driver.
        url = os.environ["DATABASE_URL"].strip()
        if url.startswith("postgres://"):
            return "postgresql+psycopg://" + url[len("postgres://"):]
        if url.startswith("postgresql://"):
            return "postgresql+psycopg://" + url[len("postgresql://"):]
        return url

    if os.getenv("DB_ENGINE", "mssql").lower() == "sqlite":
        return f"sqlite:///{BASE_DIR / 'crop_app.db'}"

    server = os.getenv("DB_SERVER", r"localhost\SQLEXPRESS")
    database = os.getenv("DB_NAME", "CropRecommendation")
    driver = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
    user = os.getenv("DB_USER", "")
    password = os.getenv("DB_PASSWORD", "")

    if user:  # SQL Server login
        odbc = (f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};"
                f"UID={user};PWD={password};TrustServerCertificate=yes")
    else:     # Windows authentication
        odbc = (f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};"
                f"Trusted_Connection=yes;TrustServerCertificate=yes")
    return "mssql+pyodbc:///?odbc_connect=" + quote_plus(odbc)


DATABASE_URL = build_database_url()
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-before-deploying")
TOKEN_HOURS = int(os.getenv("TOKEN_HOURS", "8"))
MODEL_PATH = BASE_DIR / "ml" / "model.joblib"
