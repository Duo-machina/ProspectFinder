"""Target segment: Industrial, Engineering & Manufacturing."""

SEGMENT = {
    "name": "Industrial, Engineering & Manufacturing",
    "description": (
        "Operationally complex companies with physical assets, engineering teams, "
        "multiple facilities, or technical workflows that depend on disconnected systems."
    ),
    "priority": "★★★★★",
    "priority_rank": 3,
    "icp": {
        "company_types": ["Manufacturing", "Engineering", "Industrial services"],
        "size": "~20-500+ employees",
        "facilities": "One or more",
        "operations": "Asset/process intensive",
        "geography": "Global / Multi-region",
        "technology_maturity": "Low to medium OR fragmented",
    },
    "pain_points": [
        "Manual operations",
        "Asset monitoring",
        "Maintenance workflows",
        "Inventory",
        "ERP integration",
        "Data silos",
        "Reporting",
        "Network infrastructure",
        "Cybersecurity",
        "Operational dashboards",
        "Supply-chain visibility",
        "Legacy systems",
    ],
    "buying_signals": [
        "new plant",
        "facility expansion",
        "new machinery",
        "new production line",
        "new ERP",
        "new warehouse",
        "new branch",
        "digital transformation initiative",
        "hiring IT/engineering staff",
        "operational expansion",
        "acquisition",
    ],
    "buyers": {
        "primary": ["Managing Director", "COO", "CTO", "CIO", "Head of Engineering"],
        "secondary": ["Head of Operations", "IT Manager", "Plant Manager"],
    },
    "primary_offers": [
        "Digital operations system",
        "Industrial monitoring dashboard",
        "Asset/maintenance automation",
        "Data integration",
        "Enterprise network/infrastructure modernization",
        "Cybersecurity",
        "Custom software",
        "AI-based anomaly/risk detection",
    ],
    "expansion_offers": [
        "Multi-step operational process automation",
        "IoT & telemetry data pipelines",
    ],
    "weave_potential": "High (later-stage)",
    "search_queries": [
        "manufacturing companies automation",
        "factory floor reporting dashboard",
        "industrial monitor asset maintenance",
        "engineering firms ERP",
        "manufacturing ERP integration",
        "industrial network infrastructure",
        "factory expansion announcement",
        "industrial digital transformation",
    ],
    "exclusions": [
        "Very large conglomerates with in-house IT unlikely to outsource",
        "Companies with no operational complexity (single small workshop)",
    ],
    "rationale": (
        "High fit for manufacturing/industrial systems, factory and supply-chain telemetry, "
        "ERP integration, infrastructure modernization and intelligent operations dashboards."
    ),
}