"""Target segment: Multi-Location Retail, Commerce & Service Businesses."""

SEGMENT = {
    "name": "Multi-Location Retail, Commerce & Service Businesses",
    "description": (
        "Businesses operating multiple branches, stores, warehouses, service locations "
        "or sales channels where operational data is fragmented. Intentionally chosen "
        "over broad 'SMEs' — operationally complex multi-location businesses are a much "
        "better ICP."
    ),
    "priority": "★★★★☆",
    "priority_rank": 5,
    "icp": {
        "company_types": ["Retail", "Distribution", "E-commerce", "Services"],
        "locations": "2+",
        "employees": "~20-500",
        "transactions": "Medium/high",
        "technology_maturity": "Low/medium/fragmented",
        "growth": "Expanding",
        "geography": "Global / Multi-region",
    },
    "pain_points": [
        "Inventory visibility",
        "POS integration",
        "Branch management",
        "Sales reporting",
        "Customer support",
        "Stock transfers",
        "Data duplication",
        "CRM",
        "E-commerce synchronization",
        "Internal reporting",
    ],
    "buying_signals": [
        "opening new branches",
        "e-commerce launch",
        "rapid store expansion",
        "new warehouse",
        "ERP/POS migration",
        "increasing support staff",
        "new online sales channels",
        "acquisitions",
    ],
    "buyers": {
        "primary": ["CEO/MD", "COO", "CTO", "CIO", "Head of Operations"],
        "secondary": ["Head of Retail", "IT Manager"],
    },
    "primary_offers": [
        "Inventory systems",
        "Operations dashboards",
        "Data platforms",
        "CRM automation",
        "Customer-service AI",
        "E-commerce integrations",
        "Business workflow automation",
        "Custom SaaS",
    ],
    "expansion_offers": [
        "Customer support AI agents",
        "Automated reporting & dashboard pipelines",
        "Inventory synchronization workflows",
    ],
    "weave_potential": "High",
    "search_queries": [
        "retail chain branches inventory",
        "multi-store POS integration",
        "ecommerce store expansion",
        "retail customer support automation",
        "retail expansion",
        "store expansion announcement",
        "supermarket chain technology",
        "distribution company branches",
    ],
    "exclusions": [
        "Single-location shops with no expansion signal and no tech investment",
        "Pure dropshippers with no physical operations or inventory complexity",
    ],
    "rationale": (
        "High fit for inventory synchronization, multi-branch operations, customer "
        "support automation, and resolving sales/stock-transfer data fragmentation."
    ),
}