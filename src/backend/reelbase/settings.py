import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR.parent
PROJECT_DIR = SRC_DIR.parent
FRONTEND_DIR = SRC_DIR / "frontend"
load_dotenv(PROJECT_DIR / ".env")

NO_RAILWAY = bool(os.getenv("RAILWAY_ENVIRONMENT_ID"))
DEBUG = os.getenv("DEBUG", "False" if NO_RAILWAY else "True").lower() in {"1", "true", "yes"}
CHAVE_LOCAL = "django-insecure-local-development-key"
SECRET_KEY = os.getenv("SECRET_KEY") or CHAVE_LOCAL
if not DEBUG and SECRET_KEY in {CHAVE_LOCAL, "django-insecure-change-me"}:
    raise ImproperlyConfigured("Defina SECRET_KEY nas variáveis do serviço.")
ALLOWED_HOSTS = [host.strip() for host in os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if host.strip()]
CSRF_TRUSTED_ORIGINS = [
    origem.strip() for origem in os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origem.strip()
]
RAILWAY_PUBLIC_DOMAIN = os.getenv("RAILWAY_PUBLIC_DOMAIN")
if RAILWAY_PUBLIC_DOMAIN:
    ALLOWED_HOSTS.append(RAILWAY_PUBLIC_DOMAIN)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RAILWAY_PUBLIC_DOMAIN}")
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework.authtoken",
    "drf_spectacular",
    "contas",
    "backlog",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
if not DEBUG:
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

ROOT_URLCONF = "reelbase.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [FRONTEND_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": [
            "django.template.context_processors.request",
            "django.contrib.auth.context_processors.auth",
            "django.contrib.messages.context_processors.messages",
        ]},
    }
]
WSGI_APPLICATION = "reelbase.wsgi.application"

if os.getenv("DB_ENGINE", "sqlite").lower() == "mysql":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.getenv("DB_NAME", "reelbase"),
            "USER": os.getenv("DB_USER", "root"),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", "127.0.0.1"),
            "PORT": os.getenv("DB_PORT", "3306"),
        }
    }
else:
    sqlite_name = os.getenv("DB_NAME", str(SRC_DIR / "db.sqlite3"))
    if not Path(sqlite_name).is_absolute():
        sqlite_name = str((PROJECT_DIR / sqlite_name).resolve())
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": sqlite_name}}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "contas.backends.EmailBackend",
]
TMDB_READ_ACCESS_TOKEN = os.getenv("TMDB_READ_ACCESS_TOKEN", "")
TMDB_TIMEOUT = float(os.getenv("TMDB_TIMEOUT", "5"))

LOGIN_URL = "contas:entrar"
LOGIN_REDIRECT_URL = "catalogo"
LOGOUT_REDIRECT_URL = "inicio"
LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATICFILES_DIRS = [FRONTEND_DIR / "static"]
STATIC_ROOT = PROJECT_DIR / "staticfiles"
MEDIA_URL = "/media/"
media_root = Path(os.getenv("MEDIA_ROOT", str(PROJECT_DIR / "media")))
if not media_root.is_absolute():
    media_root = (PROJECT_DIR / media_root).resolve()
MEDIA_ROOT = media_root
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": os.getenv("API_LIMITE_ANONIMO", "60/min"),
        "user": os.getenv("API_LIMITE_USUARIO", "600/min"),
    },
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Reelbase API",
    "VERSION": "1.0.0",
    "DESCRIPTION": (
        "API REST do Reelbase, backlog pessoal de filmes.\n\n"
        "**Rotas públicas:** catálogo de filmes e gêneros (`/api/v1/filmes/`, `/api/v1/generos/`).\n\n"
        "**Rotas autenticadas:** backlog, listas e relatório do próprio usuário. Obtenha um token em "
        "`POST /api/v1/token/` e envie `Authorization: Token <token>` (botão *Authorize*). "
        "A sessão do navegador também é aceita.\n\n"
        "**Limites:** 60 requisições por minuto sem login e 600 por minuto por usuário autenticado; "
        "acima disso a API devolve 429.\n\n"
        "**Erros:** respostas JSON com `detail` ou com a lista de erros por campo. "
        "Datas em ISO 8601 no fuso America/Sao_Paulo."
    ),
    "SERVE_INCLUDE_SCHEMA": False,
    "SCHEMA_PATH_PREFIX": r"/api/v1",
    "PREPROCESSING_HOOKS": ["backlog.openapi.somente_v1"],
    "COMPONENT_SPLIT_REQUEST": True,
    "SERVERS": [
        {"url": "https://projetoreelbase-production.up.railway.app", "description": "Produção (Railway)"},
        {"url": "http://127.0.0.1:8000", "description": "Ambiente local"},
    ],
    "TAGS": [
        {"name": "Autenticação", "description": "Obtenção do token de acesso."},
        {"name": "Catálogo", "description": "Filmes e gêneros. Rotas públicas."},
        {"name": "Backlog", "description": "Status, nota e comentário de cada filme do usuário."},
        {"name": "Listas", "description": "Listas pessoais de filmes."},
        {"name": "Relatório", "description": "Indicadores do backlog em JSON ou CSV."},
    ],
    "SWAGGER_UI_SETTINGS": {"persistAuthorization": True, "displayRequestDuration": True},
}
