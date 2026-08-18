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
        "geography": "Nigeria/Africa",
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
        "Akili Weave (customer support, sales/marketing, reporting, research, internal knowledge, workflow automation)",
    ],
    "weave_potential": "High",
    "search_queries": [
        "retail chain Nigeria branches inventory",
        "multi-store POS integration",
        "ecommerce store expansion Nigeria",
        "retail customer support automation",
        "fashion retail expansion Lagos",
        "store expansion announcement Nigeria",
        "supermarket chain Nigeria technology",
        "distribution company branches Nigeria",
    ],
    "exclusions": [
        "Single-location shops with no expansion signal and no tech investment",
        "Pure dropshippers with no physical operations or inventory complexity",
    ],
    "rationale": (
        "The site's retail vertical focuses on inventory synchronization, customer "
        "support and digital commerce. The multi-store retailer case study is a "
        "precedent for inventory, sales, stock-transfer and reporting fragmentation."
    ),
}