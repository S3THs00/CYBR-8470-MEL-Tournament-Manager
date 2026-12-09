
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
# .env file. GitHub Actions will provide the same variable.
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
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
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

# SQLite is used for local development and automated testing.
# Django automatically creates a temporary database for tests.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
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
