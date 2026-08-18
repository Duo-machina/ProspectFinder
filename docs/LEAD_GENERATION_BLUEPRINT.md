# Pluggedspace Lead Generation Engine — Blueprint

> **Positioning:** We don't sell AI to companies. We solve complex business and technology problems with software, AI, data and infrastructure.
>
> **Strategy change:** Don't make Weave the target. Make the business problem the target. Pluggedspace can then sell: **Problem → Solution → Managed implementation → Weave/AI/Atlas where appropriate.**

---

## 1. The 5 Target Client Segments

Segment definitions live in code at `services/target_segments.py` + `services/segments/` and are the source of truth for the engine, scoring, and outreach.

| # | Segment | Key | Typical problem | Primary Pluggedspace entry | Weave potential | Priority |
|---|---------|-----|-----------------|---------------------------|-----------------|----------|
| 1 | Technology & Digital Products | `technology_digital_products` | Scaling, architecture, API/integration, infra reliability, tech debt | Engineering, cloud, AI, data, SaaS, managed engineering | High | 5/5 |
| 2 | Financial Services & Fintech | `financial_services_fintech` | Payment/API integration, compliance, fraud/risk, reporting | Infrastructure, integrations, automation, security | Very High | 5/5 |
| 3 | Industrial, Engineering & Manufacturing | `industrial_engineering_manufacturing` | Manual operations, asset monitoring, ERP integration, data silos | Digital systems, infrastructure, data, automation | High (later-stage) | 5/5 |
| 4 | Logistics, Supply Chain & Field Operations | `logistics_supply_chain` | Dispatch, tracking, fleet monitoring, customer service, reporting | Automation, dashboards, integrations, agents | Very High | 5/5 |
| 5 | Multi-Location Retail, Commerce & Service Businesses | `multi_location_retail_commerce` | Fragmented inventory/POS/branch/sales/customer data | Enterprise software, data, automation | High | 4/5 |

### Segment → Industry mapping

| Segment | Industries |
|---------|-----------|
| technology_digital_products | technology, media, entertainment, sports |
| financial_services_fintech | banking, financial_services, insurance |
| industrial_engineering_manufacturing | manufacturing, oil_gas, construction, energy, food_beverage, agriculture |
| logistics_supply_chain | transportation, real_estate |
| multi_location_retail_commerce | retail, distribution, hospitality, professional_services |

**Not primary targets yet (Tier 2):** Healthcare, Government & Public Sector, Energy & Utilities, Telecommunications, Education. These can become Tier 2 verticals once sales process and references mature.

---

## 2. ICP Definition (The 7 Fields)

Each segment ICP is defined around 7 fields (see `services/segments/`):

1. **Industry** — the underlying industry profile key(s)
2. **Company size** — employee count band
3. **Geography** — country / market focus
4. **Technology maturity** — low/medium/high/fragmented
5. **Business trigger** — expansion, hiring, funding, new facility, tech migration, etc.
6. **Likely pain** — recurring business problems
7. **Likely buyer** — primary and secondary decision-maker titles

### Example: Industrial & Engineering ICP

| Field | Value |
|-------|-------|
| Industry | Engineering / industrial services |
| Size | 20–300 employees |
| Geography | Nigeria initially |
| Technology maturity | Medium |
| Triggers | Expansion, new contracts, new facilities, equipment deployment |
| Pain | Manual operations, monitoring, reporting, maintenance |
| Buyer | MD, COO, CTO, Head of Engineering, Operations Manager |

---

## 3. Buyer Definition (Not Just Industry)

The engine stores **three layers** for every prospect:

1. **Layer 1 — Segment**: e.g. "Logistics & Supply Chain"
2. **Layer 2 — Company ICP**: e.g. "Nigerian logistics company with 20–500 employees, multiple operational workflows, a growing fleet/customer base, and evidence of technology or geographic expansion."
3. **Layer 3 — Trigger**: e.g. "Recently expanded fleet and opened a new regional hub."

> A company merely being a logistics company isn't a strong lead. A logistics company that just expanded its fleet, opened a warehouse and is hiring operations staff is a much stronger lead.

---

## 4. Buying Signals & Trigger Taxonomy

Classify every detected trigger. Example scoring weights for triggers:

| Trigger | Example | Weight |
|---------|---------|--------|
| Expansion | New branch, new facility, new market | +++ |
| Hiring | Engineering/ops/tech hires | ++ |
| Funding | Fundraising round | ++ |
| Tech migration | New ERP/POS/platform | +++ |
| New product/feature | Product launch | ++ |
| Regulatory/compliance | New license, compliance initiative | ++ |
| Volume growth | Increasing customer/transaction volume | + |

---

## 5. Problem → Solution Mapping

```
Business problem → Solution → Managed implementation → Weave/AI/Atlas where appropriate
```

| Segment | Primary offers | Expansion (Weave/Atlas) |
|---------|---------------|--------------------------|
| Technology & Digital | Backend engineering, API integration, cloud/infra modernization, AI integration, data infra, QA automation, SaaS, managed engineering | Atlas, Akili Weave |
| Financial | API integration, infra modernization, data systems, workflow automation, cybersecurity/compliance, custom enterprise software | Atlas, Akili Weave, Trust Portal, AI risk/compliance |
| Industrial | Digital operations system, monitoring dashboard, asset/maintenance automation, data integration, network/infra modernization, cybersecurity, custom software | Akili Weave |
| Logistics | Operations dashboards, workflow automation, data integration, custom logistics software, API integrations | AI customer service, dispatch/workflow agents, reporting agents, Akili Weave |
| Retail/Commerce | Inventory systems, operations dashboards, data platforms, CRM automation, customer-service AI, e-commerce integrations, workflow automation, custom SaaS | Akili Weave |

---

## 6. Pluggedspace Opportunity Score (100-point model)

Alongside the existing 20-point lead score, the engine computes a richer **Opportunity Score** used for prioritization and qualification:

| Factor | Weight | Notes |
|--------|--------|-------|
| ICP match | 20 | Segment + industry alignment |
| Company size | 10 | 20–500 employees sweet spot |
| Operational complexity | 10 | Multiple locations/workflows |
| Technology need | 10 | Evidence of automation/infra/data need |
| Buying trigger | 20 | Recency + strength of triggers |
| Decision-maker found | 10 | Key buyer identified + contactable |
| Budget potential | 10 | Company size / industry signals |
| Solution fit | 10 | Problem maps to Pluggedspace offer |
| Weave fit (bonus) | +5 | Multi-step autonomous workflow potential |
| Contactability | ±5 | Email/LinkedIn/phone availability |

**Qualification thresholds** (tune as data accumulates):
- **90–100**: Hot — immediate outreach
- **70–89**: Qualified — nurture + research decision maker
- **50–69**: Watch — needs more triggers/evidence
- **< 50**: Unqualified — deprioritize

**Minimal viable lead:** must have a domain, a buying trigger on record, and at least one decision-maker title or company-level contact.

---

## 7. Data Model & Storage (Django)

**Recommendation:** Keep the lead-intelligence database in Pluggedspace infrastructure and use Zoho as the sales execution layer (not the intelligence database). This is important given Zoho Free-edition constraints.

### New / extended models

- `TargetSegment` (new app or in campaigns) — key, name, priority_rank, icp fields (JSON)
- `Company.segment` — FK to TargetSegment (nullable)
- `Company.opportunity_score` — integer
- `Company.scoring_breakdown` — JSON; the Opportunity Score factors
- `Evidence.trigger_taxonomy` — classify evidence (expansion/hiring/funding/tech_migration/etc.)
- `Lead.qualification_status` — hot / qualified / watch / unqualified
- `Contact.buyer_role` — primary/secondary decision maker

### Deduplication & freshness

- **Primary dedup key:** `Company.domain` (already enforced).
- **Secondary keys:** company name + country normalization.
- **Freshness:** re-enrich company when `last_enriched_at` older than 30 days.
- **Signal freshness:** weight recent evidence more heavily (0–90 days strongest).
- **Re-engagement:** suppress re-outreach for a defined cooldown unless a new trigger appears.

---

## 8. AI Research / Discovery Workflow

1. Create campaign with **segment** (or industry).
2. Auto-populate search terms, pain points, solutions, target roles from the segment profile.
3. Search providers return results.
4. Extract companies + URLs.
5. Crawl + enrich website (description, services, sizes, signals).
6. Detect buying signals (rule-based + AI).
7. Classify segment + triggers.
8. Score (20-point + Opportunity Score).
9. Identify decision makers.
10. History review queue / auto-qualify.
11. Zoho sync for approved leads.

### Decision-maker identification
- Map segment `buyers.primary` (e.g. COO, Head of Operations) to contacts.
- Score contact by title match against segment buyer roles.
- Prefer verified contacts with email + LinkedIn.

### Search / query strategy
- Per-segment search queries (in `services/segments/*.py`).
- Combine industry + problem + geography.
- Use trigger phrases: "expanding", "opening new branch", "hiring engineers", "new ERP", "funding round".

---

## 9. Zoho CRM Integration & Field Mapping

Use Zoho as the **sales execution layer**. Sync approved/high-quality leads.

| Zoho Lead field | Source |
|-----------------|--------|
| Lead Owner | Assigned rep |
| Company | Company.name |
| Industry | Company.industry / segment |
| Annual Revenue | Company.revenue_estimate |
| Website | Company.domain → URL |
| Phone | Company.phone |
| Email | Company.email |
| Number Of Employees | Company.employee_count |
| Lead Source | e.g. "Pluggedspace Lead Engine" |
| Segments | TargetSegment.name |
| Description | Scored reasoning / evidence summary |
| Custom: Opportunity Score | Company.opportunity_score |
| Custom: Buying Trigger | Most recent trigger |
| Custom: Recommended Offer | Segment primary offer |

**Pipeline:** Prospect → Candidate → Enriched → Qualified Lead → Approved Lead → Zoho Lead → Opportunity.

---

## 10. Outreach & Operating Cadence

- **Cadence:** review qualified leads in batches; prioritize Hot (90+) for same-day outreach.
- **Channel:** email first, then LinkedIn; phone for high-value.
- **Message:** reference the triggering event (e.g. "Saw your fleet expansion...").
- **Pitch logic:** Problem → Solution → Managed implementation → Weave/AI where appropriate.
- **Cooldown:** respect suppression rules between outreach cycles.

---

## 11. KPIs & Feedback Loops

| Metric | Purpose |
|--------|---------|
| Leads found per campaign | Discovery volume |
| Lead quality (% qualifying) | ICP accuracy |
| Opportunity Score distribution | Scoring calibration |
| Conversion to approved lead | Trigger/decision-maker accuracy |
| Zoho sync rate | Pipeline velocity |
| Outreach response rate | Offer/message relevance |
| Closed-won rate (per segment) | Which segments to double down on |

**Feedback loop:** Closed-won/closed-lost data from Zoho feeds back to recalibrate ICP fit, trigger weights, and per-segment priority.

---

## 12. MVP Implementation Roadmap (8 weeks)

| Week | Milestone | Status |
|------|-----------|--------|
| 1 | Define segments + ICPs (in code) — done in `services/` | Done |
| 2 | Add `TargetSegment` + company `segment`/`opportunity_score` fields; migrations | Done |
| 3 | Segment-aware scoring (extend lead_scorer) | Done |
| 4 | Search/query strategy per segment; campaign wiring | Done |
| 5 | Trigger taxonomy + evidence classification | Pending |
| 6 | Decision-maker identification workflow | Pending |
| 7 | Zoho field mapping + sync of approved leads | Pending |
| 8 | Dashboards + KPI tracking; review & iterate | Pending |

---

## 13. Example Lead Record (Illustrative)

> **GIG Logistics**
> - Segment: Logistics & Supply Chain
> - Industry: transportation
> - Opportunity Score: 85
> - Triggers: fleet expansion (+20), large operational footprint (+15), automation opportunity (+15), multiple workflows (+15), existing engineering team (−5), decision maker unavailable (−10)
> - Recommended: Operations dashboard / workflow automation (Solutions first, Weave later)
> - Priority: High
> - Next action: Find operations/business-process decision maker

---

*This blueprint is a living document. As the engine accumulates data, ICPs, trigger weights and segment priorities should be recalibrated quarterly.*