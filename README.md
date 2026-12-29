
# Clinical Cohort Screening API

A Django REST backend for managing synthetic patient records and screening clinical trial cohorts against structured eligibility criteria.

## Features

- Patient record ingestion
- Clinical condition management
- Clinical trial management
- JSON-based eligibility criteria
- Asynchronous cohort screening
- Celery and Redis task processing
- PostgreSQL persistence
- CSV report generation
- AWS S3 export
- Audit logging
- Automated tests
- OpenAPI documentation

## Architecture

```mermaid
flowchart TD
    A[Research Team] --> B[Django REST API]
    B --> C[Service Layer]
    C --> D[(PostgreSQL)]
    B --> E[Redis]
    E --> F[Celery Worker]
    F --> D
    F --> G[AWS S3]
    F --> H[Audit Log]
```

## Requirements

- Python 3.12
- Docker
- Docker Compose
- Git

## Setup

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/clinical-cohort-screener.git
cd clinical-cohort-screener
```

Create the environment:

```bash
python -m venv venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `.env` from `.env.example`.

Start the application:

```bash
docker compose up --build
```

Apply migrations:

```bash
docker compose exec web python manage.py migrate
```

Generate synthetic records:

```bash
docker compose exec web python manage.py seed_patients --count 5000
```

## API Documentation

Swagger UI:

http://localhost:8000/api/docs/

## Testing

```bash
docker compose exec web pytest
```

## Code Quality

```bash
docker compose exec web ruff check .
```

## AI-assisted development

Claude Code was used during development to support code exploration, implementation planning, test case generation and debugging.

All generated suggestions were reviewed and tested before being incorporated into the project.

## Privacy

This project uses synthetic patient data.

It is a portfolio demonstration and is not intended for processing real patient records or use in clinical decision-making.

## License

MIT
