
"""
CYBR-8470 Milestone 2
Midwest Esports League Tournament Manager

Django application configuration.

Sensitive configuration values are loaded from environment
variables rather than stored directly in source code.
"""

import os
from pathlib import Path

from dotenv import load_dotenv


# ============================================================
# PROJECT PATHS AND ENVIRONMENT CONFIGURATION
# ============================================================

# Identify the root directory of the Django project.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from the local .env file.
# Existing environment variables take precedence.
load_dotenv(BASE_DIR / ".env")


# ============================================================
# SECURITY SETTINGS
# ============================================================

# Use the existing DJANGO_SECRET_KEY variable from the local
# .env file. GitHub Actions and Docker provide their own values.
#
# Never store an actual secret key in source control.
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]

# Allow DEBUG to be controlled through an environment variable.
# Local development defaults to True when DEBUG is not specified.
# Production and GitHub Actions should explicitly use False.
DEBUG = os.environ.get("DEBUG", "True").lower() == "true"

# Read allowed hostnames from the environment.
# An empty value maintains the original local development setup.
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("ALLOWED_HOSTS", "").split(",")
    if host.strip()
]


# ============================================================
# INSTALLED APPLICATIONS
# ============================================================

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "tournaments.apps.TournamentsConfig",
]


# ============================================================
# MIDDLEWARE
# ============================================================

# SecurityMiddleware provides Django security protections.
# CsrfViewMiddleware protects against cross-site request forgery.
# AuthenticationMiddleware associates users with requests.
# Serve collected static files, including Django Admin styling, in Docker.
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ============================================================
# URL CONFIGURATION
# ============================================================

ROOT_URLCONF = "mel_tournament_manager.urls"


# ============================================================
# TEMPLATE CONFIGURATION
# ============================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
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


# ============================================================
# WSGI CONFIGURATION
# ============================================================

WSGI_APPLICATION = "mel_tournament_manager.wsgi.application"


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

# Local development and GitHub Actions continue using the
# existing db.sqlite3 database unless an override is supplied.
#
# Docker sets DJANGO_DB_PATH to /app/data/db.sqlite3 so its
# database is stored in a separate persistent Docker volume.
#
# This avoids changing or copying the existing local database.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get(
            "DJANGO_DB_PATH",
            str(BASE_DIR / "db.sqlite3"),
        ),
    }
}


# ============================================================
# PASSWORD VALIDATION
# ============================================================

# Django's built-in password validators help prevent
# weak or commonly used account passwords.
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# ============================================================
# INTERNATIONALIZATION
# ============================================================

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# ============================================================
# STATIC FILES
# ============================================================

STATIC_URL = "static/"

# Directory where Django collects static files for deployment.
# This allows Docker to serve the Django Admin CSS and JavaScript.
STATIC_ROOT = BASE_DIR / "staticfiles"

# ============================================================
# EMAIL CONFIGURATION
# ============================================================

# During development, emails are written to the console.
# This avoids requiring real email service credentials.
MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}


# ============================================================
# AUTHENTICATION REDIRECTS
# ============================================================

# Redirect players to the tournament list after login.
LOGIN_REDIRECT_URL = "/tournaments/"

# Send unauthenticated players to the login page.
LOGIN_URL = "/accounts/login/"

# Redirect players to the tournament list after logout.
LOGOUT_REDIRECT_URL = "/tournaments/"
