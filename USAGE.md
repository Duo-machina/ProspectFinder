# Technical Administration Manual

This document is intended for administrators and operations staff who deploy, maintain, and troubleshoot the Prospect Intelligence Engine.

## 1. System overview

The platform is a Django-based lead intelligence system with the following responsibilities:
- campaign orchestration and discovery
- company enrichment and data collection
- signal detection and lead scoring
- human review and approval workflows
- outbound outreach drafting
- CRM synchronization (HubSpot & Zoho)

### Core runtime components
- Django web application
- Django REST API
- SQLite (local default) or PostgreSQL database
- Redis cache and message broker
- Celery workers for asynchronous processing
- Flower for task monitoring
- optional Docker-based deployment

## 2. Architecture summary

### Application modules
- campaigns: campaign configuration and execution
- companies: organization records and enrichment state
- contacts: contact records and decision-maker information
- discovery: search job orchestration and result ingestion
- enrichment: website crawling and extraction tasks
- signals: evidence and buying-signal detection
- scoring: lead ranking, approval, and CRM handoff
- outreach: content generation and communication tracking
- integrations: CRM integration logic (HubSpot & Zoho)
- audit: system event and change logging

### Runtime services
- web: Django application server
- worker: Celery worker
- flower: Celery monitoring UI
- db: SQLite or PostgreSQL database
- redis: Redis broker/cache

## 3. Environment and configuration

The main settings are defined in the Django settings module and read from environment variables.

### Required environment variables
- DJANGO_SECRET_KEY: secret key for Django
- DEBUG: enable or disable debug mode
- ALLOWED_HOSTS: comma-separated hostnames
- DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT: database connection settings (optional; defaults to SQLite)
- CELERY_BROKER_URL: Redis broker URL
- LLM_API_KEY or GROQ_API_KEY: AI provider credentials
- LLM_MODEL: AI model selection
- SEARCH_API_PROVIDER and related keys: search provider configuration
- CRM_PROVIDER: chosen CRM ('hubspot' or 'zoho')
- HUBSPOT_ACCESS_TOKEN: HubSpot Private App Token
- ZOHO_CLIENT_ID, ZOHO_CLIENT_SECRET, ZOHO_REFRESH_TOKEN: Zoho CRM credentials

### Recommended defaults
- DEBUG=False in production
- use a dedicated PostgreSQL instance rather than the local SQLite fallback for production
- set ALLOWED_HOSTS explicitly for production hosts
- keep secrets in a secure secret manager or environment file outside the repository

## 4. Deployment options

### Option A: Local development
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Option B: Docker Compose
```bash
docker compose up --build
```

This starts:
- web on port 8000
- PostgreSQL on port 5432
- Redis on port 6379
- Flower on port 5555

### Production deployment notes
- run behind a reverse proxy such as Nginx or Caddy
- enable HTTPS and TLS termination externally
- configure persistent storage for PostgreSQL and Redis
- run the Django app with a production WSGI server such as Gunicorn rather than the development server

## 5. Service management

### Start services locally
```bash
redis-server
celery -A config worker -l info
python manage.py runserver
```

### Start services with Docker Compose
```bash
docker compose up -d db redis web worker flower
```

### Stop services
```bash
docker compose down
```

### View logs
```bash
docker compose logs -f web

docker compose logs -f worker
```

## 6. Database administration

The system uses PostgreSQL by default.

### Apply migrations
```bash
python manage.py migrate
```

### Create new migrations after model changes
```bash
python manage.py makemigrations
```

### Create a superuser
```bash
python manage.py createsuperuser
```

### Backup database
```bash
pg_dump -U postgres prospect_intelligence > backup.sql
```

### Restore database
```bash
psql -U postgres prospect_intelligence < backup.sql
```

### Verify database connectivity
```bash
python manage.py dbshell
```

## 7. Celery and background jobs

Asynchronous discovery, enrichment, signal detection, and scoring flows depend on Celery.

### Health checks
- ensure Redis is reachable and responding to ping
- confirm the worker process is running and connected to the broker
- inspect task state in Flower at http://localhost:5555

### Common commands
```bash
redis-cli ping
celery -A config inspect active
celery -A config inspect scheduled
```

### Restart worker
```bash
docker compose restart worker
```

## 8. Monitoring and observability

### Log locations
- application logs: logs/django.log
- container logs via docker compose logs
- Celery task output in the worker console or container logs

### Dashboard access
- main application: http://localhost:8000/
- Flower monitoring: http://localhost:5555/

### Recommended monitoring checks
- failed or stuck background jobs
- rising error rates in application logs
- high latency in search or enrichment tasks
- Zoho sync failures and authentication errors

## 9. Security and secrets management

### Security practices
- never commit API keys, tokens, or secrets to source control
- rotate Zoho and AI credentials periodically
- restrict admin access to trusted users only
- keep DEBUG disabled in production
- use strong database credentials and firewall rules

### Secret configuration pattern
Store credentials in environment variables or a managed secret store rather than hard-coding them in code or Django settings.

## 10. Troubleshooting

### Django app fails to start
Check:
- database connectivity
- environment variable correctness
- missing dependencies
- invalid host configuration

### Celery worker is not processing tasks
Check:
- Redis availability
- broker URL configuration
- worker process state
- task queue naming and startup logs

### Search results are empty or poor
Check:
- provider API keys
- selected provider configuration
- campaign filters and search terms
- rate limits or upstream provider failures

### Zoho sync fails
Check:
- refresh token validity
- client ID and client secret values
- required CRM field mappings
- permissions for the integration account

### High memory or CPU usage
Check:
- large campaign execution bursts
- too many simultaneous enrichment tasks
- queue backlogs and worker concurrency

## 11. Maintenance checklist

Before production rollout or routine maintenance, verify:
- database migrations are applied
- workers are healthy
- Redis is responsive
- environment variables are current
- backups are available
- log rotation and disk usage are acceptable
- secrets are rotated if exposed

## 12. Operational recommendations

- keep campaign criteria specific to reduce noise
- monitor lead scoring quality over time
- review failed tasks regularly
- document any environment-specific overrides
- test integration changes in a staging environment before production use
