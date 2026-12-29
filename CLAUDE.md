
# Clinical Cohort Screening API

## Project

Django REST API for managing synthetic patient records and screening clinical trial cohorts.

## Stack

- Python 3.12
- Django 5.2
- Django REST Framework
- PostgreSQL 16
- Celery and Redis
- AWS S3 and LocalStack
- Docker Compose
- pytest
- Ruff

## Structure

- apps/patients: patient records and ingestion
- apps/trials: clinical trials and screening
- apps/audit: audit records
- config: Django and Celery configuration

## Development

Start the application:

docker compose up --build

Run migrations:

docker compose exec web python manage.py migrate

Run tests:

docker compose exec web pytest

Check code:

docker compose exec web ruff check .

## Coding conventions

- Keep views and serializers focused on HTTP handling and validation.
- Put business logic in services.py.
- Use Django ORM for database operations.
- Use transactions for operations that update related records.
- Celery tasks should receive primitive arguments.
- Avoid N+1 queries.
- Do not log patient identifiers or clinical information.
- Use synthetic data for development and tests.

## Testing

Every new endpoint or business service should have tests.

Test both successful operations and failure cases.

## AI-assisted development

Claude Code can be used to explore the codebase, suggest implementations, generate test cases and investigate errors.

Review generated code manually before accepting changes.

Run the relevant tests and Ruff after every significant change.

## Definition of Done

- Tests pass.
- Ruff passes.
- Migrations are included.
- API documentation is updated.
- No secrets or patient data are committed.
