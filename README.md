# ProspectFinder 🎯

> **Open-Source AI Prospect Intelligence & Lead Scoring Engine**  
> *Developed & open-sourced by **[Pluggedspace Labs](https://github.com/pluggedspace)***

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python: 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Framework: Django 4.2](https://img.shields.io/badge/framework-Django%204.2-green.svg)](https://www.djangoproject.com/)
[![Search: DuckDuckGo / Tavily / Serper](https://img.shields.io/badge/search-Free%20DuckDuckGo%20%7C%20Tavily%20%7C%20Serper-orange.svg)]()
[![LLM: Groq / OpenAI / Anthropic](https://img.shields.io/badge/AI-Groq%20%7C%20OpenAI%20%7C%20Anthropic-purple.svg)]()

---

## 💡 Overview

**ProspectFinder** is a self-hosted, problem-first B2B lead discovery and qualification platform.

Most lead scrapers dump unfiltered contact lists based on generic industry tags. ProspectFinder takes a **problem-first and signal-driven approach**: it autonomously crawls the web, extracts company structures and hiring indicators, identifies high-intent buying signals (e.g. system migrations, expansions, operational bottlenecks), scores each prospect across a multi-factor **100-point Opportunity Score**, and generates personalized outreach copy ready for approval.

### 🏢 Built for Single Users & Internal Teams
This repository is engineered to be **self-hosted by individual founders, consultants, B2B sales teams, or agencies**. 
- **No SaaS bloat**: No multi-tenant billing, complicated seat permissions, or vendor lock-in.
- **Zero-cost quickstart**: Works out-of-the-box with **SQLite** and **Free DuckDuckGo Search** (no paid API keys required to start exploring).
- **Data privacy**: All discovered companies, contacts, scraped content, and proprietary scoring models stay 100% on your own infrastructure.

---

## ✨ Key Capabilities

```
┌─────────────────┐     ┌──────────────────┐     ┌───────────────────┐
│ 1. DISCOVERY    │ ──> │ 2. ENRICHMENT    │ ──> │ 3. SIGNAL DETECT  │
│ Multi-engine    │     │ Deep crawler,    │     │ Expansion, hiring,│
│ search queries  │     │ meta & contacts  │     │ tech bottlenecks  │
└─────────────────┘     └──────────────────┘     └───────────────────┘
                                                           │
┌─────────────────┐     ┌──────────────────┐               ▼
│ 6. CRM SYNC     │ <── │ 5. AI OUTREACH   │ <── ┌───────────────────┐
│ One-click sync  │     │ Personalized     │     │ 4. LEAD SCORING   │
│ to Zoho CRM     │     │ email & LinkedIn │     │ 100-point Opp +   │
└─────────────────┘     └──────────────────┘     │ 20-point fit model│
                                                 └───────────────────┘
```

- **🔍 Multi-Engine Search Orchestration**:
  - Native **DuckDuckGo** support (100% free, no API key needed).
  - Integrations for **Tavily**, **Serper (Google)**, **SerpAPI**, **Google Custom Search**, and **Bing**.
- **🌐 Deep Web Extraction & Crawling**:
  - Parses domains, SSL data, business descriptions, technology footprints, open career opportunities, and direct decision-maker contact details.
- **⚡ Buying Signal & Trigger Detection**:
  - Detects high-value buying triggers (funding rounds, facility/fleet expansion, executive hiring, platform rebuilds, compliance changes).
- **🎯 Dual-Layer Lead Scoring Engine**:
  - **100-Point Lead Opportunity Score**: Evaluates ICP match (20pts), Buying Triggers (20pts), Company Size (10pts), Operational Complexity (10pts), Technology Need (10pts), Decision-Maker Availability (10pts), Budget Potential (10pts), and Solution Fit (10pts).
  - **20-Point Fit Score**: Standardized heuristic for quick triage and qualification thresholds.
- **✍️ Personalized AI Outreach Generation**:
  - Generates bespoke cold emails and LinkedIn messages using **Groq** (Llama 3.3 70B), **OpenAI** (GPT-4o), or **Anthropic** (Claude 3.5 Sonnet) that reference specific operational pain points and detected signals.
- **📊 Visual Pipeline Dashboard**:
  - Modern web dashboard for monitoring campaign runs, reviewing preliminary audit notes, triaging qualified leads, and generating copy.
- **🔄 Native CRM Integrations (HubSpot & Zoho)**:
  - Choose your preferred CRM (`CRM_PROVIDER=hubspot` or `CRM_PROVIDER=zoho`). Seamlessly pushes approved leads, enriched metadata, and problem briefs straight into **HubSpot Contacts/Companies** or **Zoho CRM**.

---

## 🛠️ Technology Stack

| Layer | Technologies & Tools |
|---|---|
| **Core Backend** | **Python 3.10+**, **Django 4.2 LTS**, **Django REST Framework (DRF)** |
| **Asynchronous Engine** | **Celery 5.3+**, **Redis 7+**, **Flower** (real-time task monitoring), `django-celery-results` |
| **Database & Storage** | **SQLite** (instant zero-config local default), **PostgreSQL 15+** (production), **Redis Cache** / **LocMemCache** |
| **AI / LLM Providers** | **Groq** (`llama-3.3-70b-versatile`), **OpenAI** (`gpt-4o`, `gpt-4o-mini`), **Anthropic** (`claude-3-5-sonnet`) |
| **Search & Discovery** | **DuckDuckGo** (100% Free, no key), **Tavily**, **Serper (Google)**, **SerpAPI**, **Google Search API**, **Bing API** |
| **Web Scraping & Extraction** | **BeautifulSoup4**, **Requests**, **urllib3**, custom regex & ccTLD metadata parsers |
| **CRM Integrations** | **HubSpot CRM** (API v3 / Private App Token), **Zoho CRM** (OAuth 2.0 REST API) |
| **User Interface** | **Vanilla HTML5, CSS3 & ES6+ JavaScript** (No Node.js/build step required, high-performance dark theme) |
| **DevOps & Containers** | **Docker**, **Docker Compose**, **Gunicorn WSGI**, **Nginx / Caddy** compatible |

---

## 🚀 Quick Start (Under 2 Minutes)

### 1. Clone & Set Up Virtual Environment

```bash
git clone https://github.com/pluggedspace/ProspectFinder.git
cd ProspectFinder

# Create and activate virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file:
```bash
cp .env.example .env
```
*(By default, `.env.example` is configured for zero-cost local execution using SQLite and DuckDuckGo search. You only need to add your free [Groq API Key](https://console.groq.com) or OpenAI key for AI analysis).*

### 3. Initialize Database & Run Server

```bash
# Create and apply initial database migrations
python manage.py makemigrations
python manage.py migrate

# Create an administrator account
python manage.py createsuperuser

# Start the local development server
python manage.py runserver
```

Open your browser and navigate to:
- **Dashboard**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Django Admin**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
- **REST API**: [http://127.0.0.1:8000/api/](http://127.0.0.1:8000/api/)

---

## ⚙️ Running Background Tasks (Celery & Redis)

For production runs and processing large campaigns with hundreds of search queries asynchronously:

```bash
# 1. Start Redis
redis-server

# 2. In a second terminal, start the Celery worker
celery -A config worker -l info

# 3. (Optional) Start Flower monitoring UI
celery -A config flower --port=5555
```

---

## 🐳 Docker Deployment

You can run the entire stack (Web, Celery Worker, PostgreSQL, Redis, Flower) with a single command:

```bash
docker compose up --build -d
```

- **Web Dashboard**: `http://localhost:8000`
- **Flower Task Monitor**: `http://localhost:5555`

---

## 📖 Usage & API Guide

### 1. Creating a Campaign via API

```bash
curl -X POST http://localhost:8000/api/campaigns/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Logistics Modernization Q3",
    "industry": "transportation",
    "locations": ["United States", "United Kingdom"],
    "pain_points": ["fleet tracking", "manual dispatch", "customer support"],
    "buying_signals": ["fleet expansion", "new warehouse", "hiring ops"],
    "target_roles": ["COO", "Head of Operations", "CTO"],
    "solutions": ["Workflow Automation", "Operations Dashboard"],
    "minimum_score": 12,
    "max_results": 50
  }'
```

### 2. Executing the Campaign Pipeline

```bash
curl -X POST http://localhost:8000/api/campaigns/1/execute/
```

### 3. Inspecting High-Quality Leads

```bash
curl http://localhost:8000/api/leads/high_quality/?min_score=14
```

### 4. Generating Personalized AI Outreach

```bash
curl -X POST http://localhost:8000/api/outreach/generate/ \
  -H "Content-Type: application/json" \
  -d '{"lead_id": 1, "channel": "email"}'
```

### 5. Approving and Syncing to CRM (HubSpot or Zoho)

```bash
# 1. Approve lead
curl -X POST http://localhost:8000/api/leads/1/approve/

# 2. Sync to HubSpot CRM
curl -X POST http://localhost:8000/api/leads/1/sync_hubspot/

# OR Sync to Zoho CRM
curl -X POST http://localhost:8000/api/leads/1/sync_zoho/

# OR Unified Sync (uses CRM_PROVIDER in .env)
curl -X POST http://localhost:8000/api/leads/1/sync_crm/ -d '{"provider": "hubspot"}'
```

---

## 🛠️ Project Structure

```
ProspectFinder/
├── apps/
│   ├── campaigns/       # Campaign management and execution filters
│   ├── companies/       # Organization data, domains, revenue, opportunity scores
│   ├── contacts/        # Decision-makers, verified emails, LinkedIn profiles
│   ├── discovery/       # Search query generator and SERP result ingestion
│   ├── enrichment/      # Web crawler, metadata extractor, tech stack detector
│   ├── signals/         # Evidence collector and buying signal detection
│   ├── scoring/         # 20-pt & 100-pt Opportunity scoring engine
│   ├── outreach/        # AI cold email & LinkedIn message generator
│   ├── segments/        # ICP segment definitions & industry mappings
│   ├── dashboard/       # Interactive Web UI views
│   ├── integrations/    # External CRM connectors (Zoho CRM)
│   └── audit/           # Activity logging & execution audit trail
├── config/              # Django settings, ASGI/WSGI, Celery config
├── services/            # Pure business logic layer (AI, Crawlers, Scorer, Search)
├── templates/           # Modern dashboard templates
├── docs/                # Architecture blueprints & operational manuals
├── docker-compose.yml   # Multi-container orchestration
└── requirements.txt     # Python dependencies
```

---

## 🔧 Supported Search & AI Providers

### Search Engines
Configure via `SEARCH_API_PROVIDER` in `.env`:
- `duckduckgo` *(Default — Free, No Key)*
- `tavily` *(Fast, clean AI-search summaries)*
- `serper` *(Fast Google Search API)*
- `serpapi` *(Flexible multi-engine scraper)*
- `google` *(Google Custom Search JSON API)*
- `bing` *(Microsoft Azure Bing Web Search)*

### AI / LLM Providers
Configure via `LLM_PROVIDER` in `.env`:
- `groq` *(Ultra-fast, generous free tier; default: `llama-3.3-70b-versatile`)*
- `openai` *(e.g. `gpt-4o`, `gpt-4o-mini`)*
- `anthropic` *(e.g. `claude-3-5-sonnet-20241022`)*

---

## 🛡️ License

This project is licensed under the **Apache License 2.0**. See the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing & Community

Contributions are welcome!
1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 🏛️ Maintained By

Maintained with ❤️ by **[Pluggedspace Labs](https://github.com/pluggedspace)**.
