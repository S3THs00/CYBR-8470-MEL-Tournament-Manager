
# Use Python 3.13, matching the project's development environment.
FROM python:3.13-slim

# Prevent Python from generating unnecessary bytecode files.
ENV PYTHONDONTWRITEBYTECODE=1

# Display Python output immediately in Docker logs.
ENV PYTHONUNBUFFERED=1

# Set the application's working directory inside the container.
WORKDIR /app

# Copy the dependency list before the application code.
# This allows Docker to reuse dependency installation layers.
COPY requirements.txt .

# Install the exact Python dependencies used by the project.
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application source code into the container.
# The .dockerignore file will exclude credentials and local files.
COPY . .

# Document the internal port used by Django.
EXPOSE 8000

# Start the Django application.
# This is intended for local coursework demonstration, not production hosting.
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
