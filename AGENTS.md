# ProspectFinder — Development Guide
*Prospect Intelligence Engine by Pluggedspace Labs*

## Quick Start Commands

### Development Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your settings

# Database setup
python manage.py migrate
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

### Running Services
```bash
# Start Redis
redis-server

# Start Celery worker (separate terminal)
celery -A config worker -l info

# Start Celery Flower for monitoring (optional)
celery -A config flower

# Start Django development server
python manage.py runserver
```

### Database Operations
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Reset database (development only)
python manage.py flush
```

### Testing
```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.campaigns

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

## Project Architecture

### Core Apps

1. **campaigns** - Campaign management and execution
2. **companies** - Company data and enrichment
3. **contacts** - Contact information and decision makers
4. **discovery** - Search and company discovery
5. **enrichment** - Website crawling and data extraction
6. **signals** - Evidence and buying signal detection
7. **scoring** - Lead scoring and qualification
8. **outreach** - Outreach message generation
9. **integrations/zoho** - Zoho CRM integration
10. **audit** - System activity logging

### Services Layer

- **search_providers.py** - Search API implementations (Serper, Tavily)
- **company_extractor.py** - Company information extraction from URLs
- **website_crawler.py** - Website crawling and data extraction
- **ai_analyzer.py** - AI-powered company analysis
- **outreach_generator.py** - Personalized outreach generation
- **industry_profiles.py** - Industry-specific configurations
- **lead_scorer.py** - Lead scoring logic
- **integrations/zoho_service.py** - Zoho CRM service

## Key Workflows

### Campaign Execution Flow
1. Create campaign with parameters
2. Execute campaign via API
3. Celery generates search queries
4. Search providers return results
5. Company extraction from URLs
6. Website enrichment
7. Signal detection (rules + AI)
8. Lead scoring
9. Human review queue
10. Zoho sync (approved leads)

### Lead Scoring Process
1. Problem fit analysis (0-5)
2. Company fit analysis (0-5)
3. Decision maker analysis (0-5)
4. Timing analysis (0-5)
5. Confidence multiplier calculation
6. Final score = (sum) × confidence

### Data Lifecycle
Candidate → Verified Company → Enriched Company → Qualified Lead → Approved Lead → CRM Lead → Opportunity

## Configuration

### Environment Variables
See `.env.example` for all required variables:
- Django settings
- Database configuration
- Celery/Redis configuration
- Search API keys
- AI provider configuration
- Zoho CRM credentials

### Industry Profiles
Industry-specific configurations in `services/industry_profiles.py`:
- Search terms
- Pain points
- Buying signals
- Recommended solutions

## API Usage

### Example Campaign Creation
```python
import requests

campaign = {
    "name": "Nigeria Logistics Automation",
    "industry": "logistics",
    "locations": ["Nigeria"],
    "pain_points": ["manual operations", "customer support"],
    "buying_signals": ["expansion", "hiring"],
    "target_roles": ["CEO", "COO", "CTO"],
    "solutions": ["Weave", "workflow automation"],
    "minimum_score": 14,
    "max_results": 100
}

response = requests.post('http://localhost:8000/api/campaigns/', json=campaign)
```

### Example Lead Review
```python
# Get high-quality leads
leads = requests.get('http://localhost:8000/api/leads/high_quality/?min_score=15')

# Approve lead
requests.post(f'http://localhost:8000/api/leads/{lead_id}/approve/')

# Sync to Zoho
requests.post(f'http://localhost:8000/api/leads/{lead_id}/sync_zoho/')
```

## Troubleshooting

### Common Issues

**Celery tasks not executing**
- Check Redis is running: `redis-cli ping`
- Check Celery worker: `celery -A config inspect active`
- Check broker URL in `.env`

**Search API errors**
- Verify API keys in `.env`
- Check rate limits
- Review search provider logs

**Zoho sync failures**
- Refresh token: `POST /api/integrations/zoho/integration/refresh_token/`
- Check token expiry in admin
- Verify field mapping

**Database connection issues**
- Check PostgreSQL is running
- Verify database credentials in `.env`
- Test connection: `python manage.py dbshell`

### Debug Mode

Enable debug logging in `config/settings/base.py`:
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'DEBUG',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'DEBUG',
    },
}
```

## Deployment

### Production Checklist
- [ ] Set `DEBUG=False`
- [ ] Configure production database
- [ ] Set up Redis with persistence
- [ ] Configure environment variables
- [ ] Set up SSL/HTTPS
- [ ] Configure static file serving
- [ ] Set up process supervisor (systemd/supervisor)
- [ ] Configure log rotation
- [ ] Set up monitoring (Sentry, etc.)
- [ ] Test Zoho integration
- [ ] Configure backup strategy

### Deployment Commands
```bash
# Collect static files
python manage.py collectstatic --noinput

# Run migrations
python manage.py migrate --noinput

# Start Gunicorn
gunicorn config.wsgi:application -b 0.0.0.0:8000

# Start Celery
celery -A config worker -l info --logfile=/var/log/celery/worker.log
```

## Development Best Practices

1. **Code Style**: Follow PEP 8 and Django conventions
2. **Testing**: Write tests for new features
3. **Documentation**: Update README and AGENTS.md
4. **Commits**: Use meaningful commit messages
5. **Review**: Test Zoho integration in staging first
6. **Security**: Never commit sensitive data
7. **Performance**: Use database indexes for queries
8. **Error Handling**: Implement proper error handling in tasks

## Monitoring

### Celery Monitoring
```bash
# Start Flower
celery -A config flower --port=5555

# Access at http://localhost:5555
```

### Django Admin
- Access at `/admin/`
- Monitor campaigns, leads, sync logs
- Review system events and audit logs

### API Monitoring
- Use Django Debug Toolbar in development
- Set up Sentry for production error tracking
- Monitor API response times

## Support

For technical issues:
1. Check this guide and README.md
2. Review Django admin for error logs
3. Check Celery logs
4. Review system events in audit log

For customizations & industry profiles:
- Review `services/industry_profiles.py` to add search queries and signals
- Review `services/target_segments.py` to customize ICP definitions
- Consult `docs/LEAD_GENERATION_BLUEPRINT.md` for scoring methodology
