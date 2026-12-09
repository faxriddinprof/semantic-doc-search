import os
from pathlib import Path

# src/config/settings.py -> loyiha ildizi
BASE_DIR = Path(__file__).resolve().parent.parent.parent
SRC_DIR = BASE_DIR / "src"


def env_bool(name: str, default: bool = False) -> bool:
    return os.environ.get(name, str(int(default))).lower() in {"1", "true", "yes", "on"}


def env_list(name: str, default: str = "") -> list[str]:
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


# --- Asosiy ---------------------------------------------------------------
DEBUG = env_bool("DJANGO_DEBUG", default=False)
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-insecure-key")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
    # third-party
    "django_tasks_db",
    # local apps
    "apps.core",
    "apps.documents",
    "apps.search",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# --- Informations ----------------------------------------------------------
DATA_DIR = Path(os.environ.get("DATA_DIR", BASE_DIR / "data")).resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)

# PostgreSQL + pgvector: vektorlar `vector(n)` ustunida, HNSW indeks bilan qidiriladi.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
        # 5433 — lokal ishlab chiqishda compose'dagi `db` (konteynerlar ichida 5432 beriladi)
        "PORT": os.environ.get("POSTGRES_PORT", "5433"),
        "NAME": os.environ.get("POSTGRES_DB", "docsearch"),
        "USER": os.environ.get("POSTGRES_USER", "docsearch"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "docsearch"),
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Fayllar --------------------------------------------------------------
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = DATA_DIR / "media"

MAX_UPLOAD_SIZE_MB = int(os.environ.get("MAX_UPLOAD_SIZE_MB", "100"))
DATA_UPLOAD_MAX_MEMORY_SIZE = MAX_UPLOAD_SIZE_MB * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}

# --- Fon vazifalari (Django 6 Tasks) ----------------------------------------
# Navbat DB'da: `manage.py db_worker` alohida jarayonda bajaradi.
# TASKS_IMMEDIATE=1 — worker'siz, so'rov ichida darhol bajarish (debug uchun).
TASKS = {
    "default": {
        "BACKEND": (
            "django.tasks.backends.immediate.ImmediateBackend"
            if env_bool("TASKS_IMMEDIATE", default=False)
            else "django_tasks_db.DatabaseBackend"
        ),
    }
}
OCR_ENABLED = env_bool("OCR_ENABLED", default=True)

# --- Til va vaqt ----------------------------------------------------------
LANGUAGE_CODE = "uz"
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
USE_TZ = True

# --- Qidiruv dvigateli ----------------------------------------------------
SEARCH_ENGINE = {
    "EMBEDDING_MODEL": os.environ.get("EMBEDDING_MODEL", "Metric-AI/UTE-1"),
    # Chunk.embedding ustuni o'lchami (migratsiyada qotiriladi); model o'lchami bilan mos
    # kelishi indekslashda tekshiriladi (aks holda tushunarli xato beriladi)
    "EMBEDDING_DIM": 1024,
    "RERANKER_MODEL": os.environ.get("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3"),
    "RERANKER_ENABLED": env_bool("RERANKER_ENABLED", default=True),
    "TOP_K": int(os.environ.get("SEARCH_TOP_K", "10")),
    "CANDIDATES_K": int(os.environ.get("SEARCH_CANDIDATES_K", "50")),
    "RERANK_K": int(os.environ.get("SEARCH_RERANK_K", "10")),
    "MODELS_DIR": Path(os.environ.get("MODELS_DIR", DATA_DIR / "models")),
    "DEVICE": os.environ.get("ML_DEVICE") or None,  # cpu / cuda / mps; bo'sh — avtomatik
}

# --- Loglash --------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "{asctime} {levelname} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
}
