

# Midwest Esports League Tournament Manager

**CYBR-8470 — Software Architecture Project**

A Django-based esports tournament registration, check-in, and management application for Midwest Esports League (MEL).

## Project Overview

The Midwest Esports League Tournament Manager is a web application designed to simplify the organization and management of esports tournaments.

The application allows players to create accounts, log in, view upcoming tournaments, and preregister for events. Administrators can create tournaments, review player registrations, track attendance, and manually confirm payments.

The goal is to create a simple, reliable, and secure system that improves the tournament experience for both players and organizers.

This repository contains the Midwest Esports League Tournament Manager developed for CYBR-8470 Milestones 1 and 2. Milestone 2 adds automated testing, GitHub Actions continuous integration, environment-based deployment configuration, and Docker-based local deployment.

## Implemented Features

The current application includes:

- Player account creation and login
- Tournament creation and management through Django Admin
- Tournament listing with dates, locations, and player limits
- Player preregistration for tournaments
- Duplicate-registration prevention
- Registration status and confirmation messages
- Manual player check-in tracking through Django Admin
- Manual payment confirmation through Django Admin
- Django authentication and password hashing
- CSRF protection for registration forms
- SQLite database storage
- Environment-variable configuration for Django settings
- Docker containerization using Docker Compose
- Separate persistent SQLite storage for the Docker deployment
- WhiteNoise static-file serving for the Docker application
- Automated Django testing with 28 tests
- GitHub Actions continuous integration

## Planned Features

Future development may include:

- Dedicated tournament organizer dashboard
- Improved player registration status display
- Automated tournament capacity enforcement
- Automated priority check-in management
- Enhanced role-based access controls
- Additional security and input validation
- Improved player profiles and tournament history
- PostgreSQL database support
- Production-ready deployment infrastructure

## Technologies

### Implemented Technologies

- Python 3.13
- Django 6.1.3
- SQLite
- HTML
- CSS
- Git and GitHub
- python-dotenv
- Docker and Docker Compose
- WhiteNoise
- Django automated testing framework
- GitHub Actions

### Potential Future Technologies

- PostgreSQL
- Production-grade application server and hosting infrastructure

## Installation

The MEL Tournament Manager can run directly through Python and Django or through Docker Compose.

### Prerequisites

For local Python installation:

- Python 3.13 or a compatible version
- Git
- Windows PowerShell or another terminal
- Internet connection for installing dependencies

For Docker installation:

- Git
- Docker Desktop with the Docker engine running
- Windows PowerShell or another compatible terminal

### 1. Clone the Repository

Open Windows PowerShell and run:

```powershell
git clone https://github.com/S3THs00/CYBR-8470-MEL-Tournament-Manager.git
cd CYBR-8470-MEL-Tournament-Manager
```

### 2. Create a Virtual Environment

For the local Python installation:

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a file named `.env` in the project root directory.

Generate a unique Django secret key:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the generated key into `.env`:

```dotenv
DJANGO_SECRET_KEY=your-generated-secret-key
```

Replace the placeholder with the actual generated key.

**Security:** Never commit `.env` or expose secret keys in screenshots or public documentation.

The Django application also supports environment-based configuration for `DEBUG`, `ALLOWED_HOSTS`, and `DJANGO_DB_PATH`.

### 5. Initialize the Database

```powershell
python manage.py migrate
```

This creates the local SQLite database and applies the required migrations.

## Getting Started — Local Django

### 1. Start the Development Server

Open Windows PowerShell in the project directory.

Activate the virtual environment if necessary:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start Django:

```powershell
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

The application redirects users to the login page when appropriate.

### 2. Create a Player Account

1. Click **Create Account**.
2. Enter a username and password.
3. Confirm the password.
4. Submit the registration form.

After account creation, the player can access the tournament listing.

### 3. Create an Administrator Account

Open another Windows PowerShell terminal in the project directory with the virtual environment active.

Run:

```powershell
python manage.py createsuperuser
```

Follow the prompts.

Open:

http://127.0.0.1:8000/admin/

Log in with the administrator credentials.

### 4. Create a Tournament

In Django Admin:

1. Select **Tournaments**.
2. Click **Add Tournament**.
3. Enter the tournament name, start date and time, location, and maximum number of players.
4. Enable registration when appropriate.
5. Save the tournament.

The tournament appears on the public tournament listing page.

### 5. Preregister for a Tournament

While logged in:

1. Open http://127.0.0.1:8000/tournaments/
2. Find a tournament with open registration.
3. Click **Preregister**.
4. Review the confirmation message.

The application prevents duplicate preregistration for the same player and tournament.

**Important:** Preregistration does not guarantee a tournament spot. A spot is secured only after the organizer confirms the required payment and check-in.

For MEL events, preregistered players receive priority during the first 15 minutes of the check-in window. Remaining spots become available to walk-ins during the final 15 minutes.

This scheduling policy is currently administered manually rather than automatically enforced by the application.

### 6. Manage Registrations

Administrators can review registrations through Django Admin:

1. Open http://127.0.0.1:8000/admin/
2. Select **Registrations**.
3. Open a player registration.
4. Update **Checked in** and **Payment confirmed** as appropriate.
5. Save the changes.

Payment verification and check-in are manual administrative processes.

### 7. Stop the Development Server

In the Windows PowerShell terminal running Django, press **Ctrl + C**.

## Docker Deployment — Milestone 2

Milestone 2 includes a Docker-based local demonstration environment.

The Docker application runs separately from the standard local Django installation.

| Environment | Address |
|---|---|
| Local Django application | http://127.0.0.1:8000 |
| Docker application | http://127.0.0.1:8001 |
| Docker Django Admin | http://127.0.0.1:8001/admin/ |

The Docker deployment uses its own SQLite database stored in a persistent Docker volume. It does not use the local `db.sqlite3` file.

### 1. Start Docker Desktop

Open Docker Desktop and confirm that the Docker engine is running.

Open Windows PowerShell in the repository's root directory.

### 2. Configure the Docker Secret Key

Generate a separate secret key for the Docker environment:

```powershell
$env:DOCKER_DJANGO_SECRET_KEY = & .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(50))"
```

This command uses the project's Python virtual environment.

If Python is installed but the virtual environment has not been created, an alternative is:

```powershell
$env:DOCKER_DJANGO_SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(50))"
```

The secret key is stored in the current PowerShell session. It must be configured again when starting Docker from a new terminal session.

Do not commit the secret key to GitHub.

### 3. Validate the Docker Configuration

```powershell
docker compose --env-file NUL config --quiet
```

The `NUL` environment file prevents Docker Compose from reading the local Django `.env` file.

This is useful when the local Django secret contains dollar-sign characters that Docker Compose would otherwise interpret as environment-variable references.

No output indicates successful validation.

### 4. Build and Start the Container

```powershell
docker compose --env-file NUL up --build -d
```

Docker Compose builds the image, creates the required network and persistent database volume, and starts the application.

The container startup command collects static files, applies Django database migrations, and starts the Django application.

### 5. Open the Docker Application

Navigate to:

http://127.0.0.1:8001/tournaments/

The initial Docker database is empty, so the tournament listing may show that no tournaments are scheduled.

This is expected until an administrator creates a tournament.

### 6. Create a Docker Administrator

In Windows PowerShell:

```powershell
docker compose --env-file NUL exec web python manage.py createsuperuser
```

Follow the prompts to create the administrator account.

Open:

http://127.0.0.1:8001/admin/

Log in using the Docker administrator credentials.

This administrator account is separate from accounts created in the local Django database.

### 7. Create Sample Tournament Data

In the Docker Django Admin interface:

1. Select **Tournaments**.
2. Add a tournament.
3. Enter its name, date, time, location, and maximum player count.
4. Enable registration.
5. Save.

Return to:

http://127.0.0.1:8001/tournaments/

The new tournament should appear in the public listing.

For a demonstration, create a nonproduction sample tournament rather than relying on existing local database records.

### 8. Stop the Docker Application

```powershell
docker compose --env-file NUL down
```

This stops and removes the application's container and Compose network while retaining its named database volume.

To restart:

```powershell
docker compose --env-file NUL up --build -d
```

**Warning:** Do not use `docker compose down -v` unless you intentionally want to delete the Docker database volume and its stored data.

### Docker Static Files

Django uses WhiteNoise to serve collected static files when `DEBUG=False`.

The configuration includes:

- `STATIC_URL` for static-file URLs
- `STATIC_ROOT` for the collection directory
- WhiteNoise middleware
- `collectstatic` during Docker startup

This allows Django Admin styling and static resources to load in the containerized application.

### Docker Deployment Limitations

The Docker configuration is intended for local demonstration and academic evaluation.

It uses Django's development server rather than a production-grade WSGI or ASGI server.

It is not configured as a publicly hosted production deployment.

Before public production use, the application would require additional deployment hardening, appropriate hosting infrastructure, HTTPS configuration, and further security review.

## Automated Testing — Milestone 2

The application includes 28 automated Django tests in:

`tournaments/tests.py`

These tests provide automated verification of tournament-related application behavior.

### Run the Tests Locally

Open Windows PowerShell in the project root directory.

Run:

```powershell
.\.venv\Scripts\python.exe manage.py test tournaments
```

Alternatively, with the virtual environment activated:

```powershell
python manage.py test tournaments
```

The tests use Django's test database rather than the application's existing tournament database.

### Verified Test Results

During Milestone 2 development, the local test suite completed successfully:

```text
Found 28 test(s).
System check identified no issues (0 silenced).
Ran 28 tests
OK
```

A nonfatal WhiteNoise warning may appear locally if the `staticfiles` directory has not been created. This does not indicate a failed test.

## Continuous Integration — GitHub Actions

The repository includes an automated GitHub Actions workflow:

`.github/workflows/django-tests.yml`

The workflow runs Django checks and automated tests in GitHub's CI environment.

This helps detect problems when code is pushed to the repository.

### Verified CI Results

The GitHub Actions workflow completed successfully for Milestone 2 commit:

`ae0fc20`

Commit description:

`Milestone 2: Add Docker deployment and static file support`

The successful workflow included dependency installation, Django configuration checking, and automated tests.

GitHub Actions results can be viewed at:

https://github.com/S3THs00/CYBR-8470-MEL-Tournament-Manager/actions

## Security Considerations

The application includes the following security controls:

- Django's built-in authentication system
- Secure password hashing
- CSRF protection for submitted forms
- Authenticated access to player preregistration
- Database constraints preventing duplicate registrations
- Environment-variable storage for the Django secret key
- Administrative access controls through Django Admin
- Docker configuration that uses a separate secret key
- `.dockerignore` exclusions for sensitive local files
- Local-only Docker port binding to `127.0.0.1`

The Docker configuration uses `DEBUG=False` and a restricted `ALLOWED_HOSTS` setting for local demonstration.

Sensitive files such as `.env` and the local SQLite database are excluded from the Docker build context.

### Security Limitations

The application has not been independently security audited.

Additional protections such as rate limiting, more granular role-based authorization, production HTTPS configuration, and deployment hardening remain future work.

Docker containerization alone does not make an application production-ready.

## Known Limitations and Future Development

The current application is a functional academic prototype, but some operational processes remain manual.

- Tournament capacity enforcement is not fully automated.
- Priority check-in windows are managed by organizers rather than enforced automatically.
- Payment confirmation is recorded manually.
- The application does not process online payments.
- Administrative management uses Django Admin rather than a dedicated organizer dashboard.
- The Docker environment is intended for local demonstration, not public production hosting.
- SQLite is used rather than a production-oriented database service such as PostgreSQL.

These limitations provide opportunities for future development.

## Project Documentation

Additional documentation is available in the `docs` directory, including interface mockups and C4 architecture diagrams.

The architecture documentation includes:

- C4 Level 1 — System Context Diagram
- C4 Level 2 — Container Diagram
- C4 Level 3 — Component Diagram

## License

See the `LICENSE` file in the repository for licensing information.
