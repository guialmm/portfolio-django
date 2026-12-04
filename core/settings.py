from pathlib import Path
import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(DEBUG=(bool, False))
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env("SECRET_KEY", default="django-insecure-change-me-in-production")
DEBUG = env("DEBUG")
_DEFAULT_ALLOWED_HOSTS = ["localhost", "127.0.0.1", ".railway.app", ".up.railway.app", ".onrender.com", ".vercel.app"]
# Mesmo motivo do EMAIL_PORT acima: se a env var existir mas vazia
# (plataforma pré-populou do .env.example sem o usuário preencher),
# env.list() devolve [''] em vez do default — o que bloquearia
# TODAS as requisições com DisallowedHost.
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=_DEFAULT_ALLOWED_HOSTS) or _DEFAULT_ALLOWED_HOSTS
if ALLOWED_HOSTS == [""]:
    ALLOWED_HOSTS = _DEFAULT_ALLOWED_HOSTS

# Domínio próprio: sempre aceito, mesmo se ALLOWED_HOSTS vier sobrescrito por env var.
CUSTOM_DOMAINS = ["guialm.dev", "www.guialm.dev"]
ALLOWED_HOSTS = list(ALLOWED_HOSTS) + [d for d in CUSTOM_DOMAINS if d not in ALLOWED_HOSTS]
CSRF_TRUSTED_ORIGINS = [f"https://{d}" for d in CUSTOM_DOMAINS]

# Render/Railway terminam TLS no proxy e repassam por HTTP com esse header —
# sem isso o Django acha que a requisição é insegura e quebra o CSRF check
# em qualquer POST (login do admin, formulário de contato).
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "apps.portfolio",
    "apps.blog",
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
    "apps.portfolio.middleware.PageViewMiddleware",
]

ROOT_URLCONF = "core.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "core.wsgi.application"

# Database: usa PostgreSQL via DATABASE_URL se disponível, senão SQLite
if env("DATABASE_URL", default=None):
    DATABASES = {"default": env.db("DATABASE_URL")}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
# Aninhado sob mais uma pasta "static/" de propósito: a Vercel publica o
# conteúdo de STATIC_ROOT direto na raiz do site (distDir do build
# estático), então pra bater com STATIC_URL=/static/ o arquivo final
# precisa estar em staticfiles/static/css/styles.css, não staticfiles/css/...
# O Render/WhiteNoise não se importa com esse nível extra — mapeiam
# STATIC_URL pro conteúdo de STATIC_ROOT do mesmo jeito.
STATIC_ROOT = BASE_DIR / "staticfiles" / "static"
# Armazenamento simples (o padrão do Django): o build da Vercel roda o collectstatic num passo
# separado da function Python, então um manifest de nomes com hash poderia não chegar até ela.

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
EMAIL_HOST = env("EMAIL_HOST", default="smtp.gmail.com")
# env.int() quebra se a env var existir mas estiver vazia (a Vercel
# pré-popula em branco as chaves que acha no .env.example) — cai pro
# default nesse caso também, não só quando a var está ausente.
EMAIL_PORT = int(env("EMAIL_PORT", default="587") or 587)
EMAIL_USE_TLS = True
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="noreply@portfolio.com")
CONTACT_EMAIL = env("EMAIL_HOST_USER", default="guialmctt@gmail.com")
