"""Target segment: Financial Services & Fintech."""

SEGMENT = {
    "name": "Financial Services & Fintech",
    "description": (
        "Transaction-heavy, integration-heavy and compliance-sensitive financial "
        "companies requiring high reliability, API integration, and process automation."
    ),
    "priority": "★★★★★",
    "priority_rank": 2,
    "icp": {
        "company_types": ["Fintech", "Payment company", "Lending", "Insurance", "Investment/trading"],
        "size": "~20-500 employees",
        "geography": "Global / Multi-region",
        "technology_maturity": "Medium/high",
        "data_intensity": "High",
        "regulatory_sensitivity": "Medium/high",
        "buying_capacity": "Medium/high",
    },
    "pain_points": [
        "Payment/API integration",
        "Legacy systems",
        "Fraud/risk detection",
        "Transaction monitoring",
        "Customer-service workload",
        "Compliance workflows",
        "Data fragmentation",
        "Reporting",
        "Infrastructure reliability",
        "Internal automation",
    ],
    "buying_signals": [
        "new fintech license",
        "new financial product",
        "new payment integration",
        "funding round",
        "expansion into new countries",
        "increasing customer volume",
        "new CTO/CIO",
        "regulatory/compliance initiatives",
        "hiring risk/compliance/engineering teams",
    ],
    "buyers": {
        "primary": ["CTO", "CIO", "COO", "Head of Engineering", "Head of Operations"],
        "secondary": ["Chief Risk Officer", "Head of Digital Transformation"],
    },
    "primary_offers": [
        "API integration",
        "Infrastructure modernization",
        "Data systems",
        "Workflow automation",
        "Cybersecurity/compliance",
        "Custom enterprise software",
    ],
    "expansion_offers": [
        "Automated reconciliation engines",
        "Compliance & audit workflows",
        "AI risk/fraud detection systems",
    ],
    "weave_potential": "Very High",
    "search_queries": [
        "fintech payment integration",
        "payment companies API",
        "insurtech claims automation",
        "lending platform infrastructure",
        "trading platform reliability",
        "fintech compliance automation",
        "bank digital transformation",
        "financial services hiring engineers",
    ],
    "exclusions": [
        "Shell companies or unlicensed entities with no real operations",
        "No funding, no license and no engineering/tech investment signal",
    ],
    "rationale": (
        "High demand for automated compliance/risk operations, customer support, data analysis, "
        "reconciliation, reporting and enterprise workflow automation."
    ),
}