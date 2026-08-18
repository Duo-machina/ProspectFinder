"""
Industry profiles for lead discovery, scoring, and qualification.
Contains standardized search terms, pain points, buying signals,
and recommended solutions for global B2B industries.
"""

INDUSTRY_PROFILES = {
    "banking": {
        "search_terms": [
            "commercial banks",
            "digital banks",
            "microfinance banks",
            "tier 1 banks",
            "neobanks",
            "digital banking platforms",
            "merchant banks"
        ],
        "pain_points": [
            "KYC and AML compliance",
            "manual loan processing",
            "customer onboarding drop-off",
            "core banking integration",
            "fraud detection & risk monitoring",
            "regulatory reporting & compliance",
            "24/7 multi-channel customer support"
        ],
        "signals": [
            "banking license approval",
            "digital branch expansion",
            "core banking upgrade",
            "funding round",
            "open banking partnership",
            "mobile app launch"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Technical Workflow Diagnosis",
            "automated KYC/AML workflow",
            "AI customer service agents",
            "regulatory reporting automation",
            "risk scoring infrastructure"
        ]
    },

    "financial_services": {
        "search_terms": [
            "fintech companies",
            "payment gateways",
            "asset management companies",
            "lending platforms",
            "fintech startups",
            "wealthtech platforms",
            "remittance companies"
        ],
        "pain_points": [
            "high customer acquisition cost",
            "transaction reconciliation",
            "regulatory compliance & audits",
            "credit scoring accuracy",
            "customer churn",
            "dispute resolution delays"
        ],
        "signals": [
            "series funding",
            "license acquisition",
            "international expansion",
            "product launch",
            "bank integration partnership",
            "executive hiring"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Financial Infrastructure Diagnosis",
            "automated reconciliation engine",
            "AI dispute resolution",
            "credit risk scoring",
            "compliance automation"
        ]
    },

    "insurance": {
        "search_terms": [
            "insurance companies",
            "insurtech startups",
            "health insurance providers",
            "life underwriters",
            "insurance brokers",
            "digital insurance platforms"
        ],
        "pain_points": [
            "slow claims processing",
            "manual policy underwriting",
            "fraudulent claims detection",
            "customer churn & retention",
            "agent distribution network management",
            "regulatory compliance"
        ],
        "signals": [
            "new product launch",
            "bancassurance partnership",
            "insurtech funding",
            "broker network expansion",
            "digital claims portal rollout"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Insurance Workflow Diagnosis",
            "claims processing automation",
            "AI underwriting assistant",
            "fraud detection engine",
            "policyholder self-service bot"
        ]
    },

    "healthcare": {
        "search_terms": [
            "private hospital groups",
            "diagnostic clinic networks",
            "healthtech startups",
            "pharmaceutical manufacturers",
            "medical laboratory chains",
            "telehealth platforms"
        ],
        "pain_points": [
            "patient wait times & scheduling",
            "fragmented electronic medical records",
            "inventory waste for drugs & reagents",
            "billing reconciliation & HMO approvals",
            "patient follow-up & compliance"
        ],
        "signals": [
            "new hospital branch opening",
            "medical equipment procurement",
            "healthtech funding",
            "pharmacy chain acquisition",
            "telemedicine service rollout"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Healthtech Infrastructure Diagnosis",
            "AI patient triage and appointment agent",
            "EHR data integration",
            "HMO billing automation engine",
            "pharmacy inventory intelligence"
        ]
    },

    "education": {
        "search_terms": [
            "private universities",
            "international schools",
            "edtech startups",
            "professional training institutes",
            "online learning platforms"
        ],
        "pain_points": [
            "student enrollment drop-off",
            "tuition payment reconciliation",
            "manual grading & transcript processing",
            "alumni engagement & tracking",
            "online learning management system integration"
        ],
        "signals": [
            "new campus accreditation",
            "digital learning initiative",
            "edtech venture investment",
            "partnership with international universities"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Education Systems Diagnosis",
            "admissions automation agent",
            "student support AI chatbot",
            "fee payment reconciliation engine",
            "LMS integration pipeline"
        ]
    },

    "manufacturing": {
        "search_terms": [
            "manufacturing companies",
            "industrial manufacturers",
            "food and beverage manufacturers",
            "packaging companies",
            "plastics manufacturing",
            "chemical manufacturing plants"
        ],
        "pain_points": [
            "supply chain delays & import dependency",
            "equipment downtime & maintenance tracking",
            "inventory overstock & stockout",
            "quality control documentation",
            "distributor ordering & reconciliation"
        ],
        "signals": [
            "factory expansion",
            "new production line installation",
            "ISO certification announcement",
            "export license acquisition",
            "ERP system implementation"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Manufacturing Workflow Diagnosis",
            "predictive maintenance workflows",
            "distributor ordering portal",
            "supply chain telemetry dashboard",
            "quality control logging system"
        ]
    },

    "energy": {
        "search_terms": [
            "oil servicing companies",
            "upstream energy companies",
            "downstream petroleum distributors",
            "EPC contractors energy",
            "commercial solar companies",
            "independent power producers"
        ],
        "pain_points": [
            "regulatory compliance & environmental reporting",
            "contract & tender document management",
            "field asset tracking & maintenance",
            "vendor verification & procurement bottlenecks",
            "health, safety & environment incident logging"
        ],
        "signals": [
            "marginal field award",
            "solar mini-grid deployment",
            "refinery maintenance contract",
            "joint venture partnership",
            "renewable energy license"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Energy Infrastructure Diagnosis",
            "regulatory compliance automation",
            "tender document generation agent",
            "field asset telemetry dashboard",
            "vendor qualification portal"
        ]
    },

    "construction": {
        "search_terms": [
            "civil engineering contractors",
            "commercial real estate developers",
            "infrastructure construction companies",
            "architectural consulting firms",
            "building materials manufacturers"
        ],
        "pain_points": [
            "project delay tracking & budget overruns",
            "subcontractor management & invoice verification",
            "procurement delays for construction materials",
            "safety compliance & daily site logs",
            "client progress reporting"
        ],
        "signals": [
            "major infrastructure contract award",
            "mixed-use development launch",
            "state government project tender",
            "joint venture announcement"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Construction Workflow Diagnosis",
            "project tracking workflow engine",
            "subcontractor management portal",
            "automated client progress reporter",
            "site safety compliance logging"
        ]
    },

    "real_estate": {
        "search_terms": [
            "property development companies",
            "estate management firms",
            "proptech platforms",
            "commercial leasing agencies",
            "facility management companies"
        ],
        "pain_points": [
            "lead follow-up speed for high-intent buyers",
            "tenant rent collection & service charge tracking",
            "facility maintenance request routing",
            "KYC for property buyers & documentation",
            "portfolio vacancy tracking"
        ],
        "signals": [
            "new estate phase launch",
            "proptech seed funding",
            "commercial property acquisition",
            "facility management contract win",
            "branch expansion"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Real Estate Ops Diagnosis",
            "proptech AI sales & inquiry agent",
            "tenant portal & automated rent collection",
            "facility maintenance ticketing engine",
            "property documentation workflow"
        ]
    },

    "telecommunications": {
        "search_terms": [
            "telecom infrastructure companies",
            "internet service providers",
            "fiber optic cable operators",
            "VAS and telecom aggregators",
            "tower management companies"
        ],
        "pain_points": [
            "high customer churn due to network downtime",
            "field engineer dispatch & SLA tracking",
            "complex billing & subscription renewals",
            "regulatory reporting & license compliance",
            "enterprise B2B sales pipeline tracking"
        ],
        "signals": [
            "5G / fiber rollout announcement",
            "fiber network expansion",
            "tower infrastructure sale/leaseback",
            "license approval",
            "data center launch"
        ],
        "solutions": [
            "subscriber support AI agent",
            "outage alert & dispatch automation",
            "enterprise sales workflow engine",
            "compliance automation",
            "Workflow Automation"
        ]
    },

    "technology": {
        "search_terms": [
            "SaaS startups",
            "software development companies",
            "IT consulting firms",
            "cloud infrastructure providers",
            "enterprise software companies",
            "AI and data platforms"
        ],
        "pain_points": [
            "customer onboarding bottlenecks",
            "API technical documentation upkeep",
            "developer support workload",
            "SLA tracking and monitoring",
            "churn reduction"
        ],
        "signals": [
            "accelerator entry",
            "seed / series A funding round",
            "product launch",
            "global expansion announcement",
            "engineering team hiring surge"
        ],
        "solutions": [
            "Workflow Automation",
            "AI technical support agent",
            "automated customer onboarding workflows",
            "API documentation generator",
            "Data Pipeline Integration"
        ]
    },

    "retail": {
        "search_terms": [
            "supermarket chains",
            "e-commerce platforms",
            "fashion retail chains",
            "electronics distributors",
            "pharmacy retail chains",
            "multi-location retailers"
        ],
        "pain_points": [
            "multi-location inventory visibility & transfer",
            "omnichannel customer support",
            "supplier invoice reconciliation",
            "point-of-sale data fragmentation",
            "cart abandonment & online checkout friction"
        ],
        "signals": [
            "new store opening",
            "e-commerce platform migration",
            "loyalty app launch",
            "distribution warehouse expansion",
            "supply chain partnership"
        ],
        "solutions": [
            "omnichannel customer service AI",
            "multi-branch inventory reconciliation",
            "automated order status update engine",
            "cart recovery automation",
            "inventory integration",
            "Workflow Automation"
        ]
    },

    "food_beverage": {
        "search_terms": [
            "food processing companies",
            "beverage manufacturing plants",
            "fast food restaurant chains",
            "bakery and confectionery manufacturers",
            "dairy processing companies"
        ],
        "pain_points": [
            "perishable inventory loss & batch tracking",
            "distributor credit management & collections",
            "regulatory compliance audits",
            "central kitchen to outlet dispatch coordination",
            "raw material price volatility"
        ],
        "signals": [
            "new QSR outlet opening",
            "factory line expansion",
            "regulatory product approval",
            "distribution franchise rollout",
            "packaging redesign launch"
        ],
        "solutions": [
            "perishable inventory batch tracker",
            "distributor ordering & collection workflow",
            "compliance workflow system",
            "distributor automated order agent",
            "franchise audit dashboard",
            "Workflow Automation"
        ]
    },

    "agriculture": {
        "search_terms": [
            "agribusiness companies",
            "poultry and livestock farms",
            "crop processing and export companies",
            "fertilizer and agrochemical distributors",
            "agritech startups"
        ],
        "pain_points": [
            "outgrower farmer management & communication",
            "export documentation & phytosanitary compliance",
            "produce loss during transit & warehousing",
            "commodity price fluctuation & buyer matching",
            "farm input distribution tracking"
        ],
        "signals": [
            "export certification award",
            "agro-processing factory commissioning",
            "agritech venture funding",
            "outgrower scheme expansion",
            "agricultural loan facility disbursement"
        ],
        "solutions": [
            "agribusiness supply chain dashboard",
            "commodity export documentation engine",
            "farmer network SMS/WhatsApp automated agent",
            "export documentation workflow",
            "outgrower management dashboard",
            "Workflow Automation"
        ]
    },

    "transportation": {
        "search_terms": [
            "logistics companies",
            "freight forwarding companies",
            "courier and express delivery companies",
            "fleet management companies",
            "interstate bus transport operators",
            "haulage companies",
            "cold chain logistics providers"
        ],
        "pain_points": [
            "manual dispatch & trip assignment",
            "customer tracking inquiries volume",
            "driver compliance, onboarding & fuel theft",
            "waybill and proof-of-delivery paperwork delays",
            "cross-border customs clearance bottlenecks"
        ],
        "signals": [
            "fleet expansion",
            "new sorting hub commissioning",
            "e-commerce logistics partnership",
            "cross-border expansion",
            "warehouse opening"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Logistics Infrastructure Diagnosis",
            "automated driver onboarding verification",
            "real-time tracking WhatsApp agent",
            "automated proof-of-delivery workflow",
            "fleet dispatch AI assistant"
        ]
    },

    "media": {
        "search_terms": [
            "digital media publishers",
            "commercial radio stations",
            "television broadcasting networks",
            "advertising and media agencies",
            "outdoor billboard media companies"
        ],
        "pain_points": [
            "ad campaign performance reporting delays",
            "content rights & licensing tracking",
            "advertiser invoice reconciliation",
            "audience analytics fragmentation across platforms",
            "lead qualification for media buy inquiries"
        ],
        "signals": [
            "digital streaming platform launch",
            "new radio/TV license",
            "media agency network win",
            "podcast network launch",
            "brand partnership deal"
        ],
        "solutions": [
            "advertiser sales inquiry AI agent",
            "automated campaign reporting dashboard",
            "content rights workflow system",
            "Workflow Automation"
        ]
    },

    "entertainment": {
        "search_terms": [
            "film production studios",
            "music record labels",
            "event management companies",
            "ticketing platforms",
            "talent management agencies"
        ],
        "pain_points": [
            "event ticketing fraud & reconciliation",
            "artist royalty calculation & distribution",
            "sponsorship proposal generation & tracking",
            "attendee customer support during peak events",
            "vendor contracting for major festivals"
        ],
        "signals": [
            "streaming distribution deal",
            "international concert tour announcement",
            "ticketing partnership agreement",
            "record label joint venture",
            "film festival premiere"
        ],
        "solutions": [
            "sponsorship & booking AI agent",
            "royalty & contract workflow system",
            "event support chatbot",
            "Workflow Automation"
        ]
    },

    "sports": {
        "search_terms": [
            "sports betting operators",
            "football clubs and academies",
            "sports marketing agencies",
            "esports organizations",
            "fitness and gym chains"
        ],
        "pain_points": [
            "high volume customer support for payouts/bets",
            "KYC and identity verification under regulatory rules",
            "sponsorship lead generation & deal tracking",
            "membership renewal & churn prevention",
            "responsible gaming compliance monitoring"
        ],
        "signals": [
            "gaming license renewal/acquisition",
            "league sponsorship announcement",
            "esports tournament launch",
            "fitness chain expansion",
            "sports betting platform upgrade"
        ],
        "solutions": [
            "24/7 customer support AI agent",
            "automated KYC verification",
            "compliance monitoring workflow",
            "Workflow Automation"
        ]
    },

    "government": {
        "search_terms": [
            "state internal revenue services",
            "urban development authorities",
            "land registry departments",
            "public water utilities",
            "waste management authorities",
            "public transport authorities"
        ],
        "pain_points": [
            "citizen query resolution backlog",
            "revenue collection leakage & manual receipting",
            "land title & permit application delays",
            "public asset maintenance tracking",
            "inter-agency data silos"
        ],
        "signals": [
            "e-governance digital transformation program",
            "tax automation initiative",
            "smart city project announcement",
            "digital portal launch",
            "public sector tech tender"
        ],
        "solutions": [
            "document workflow & file tracking system",
            "public inquiry automation",
            "e-government workflow engine",
            "Workflow Automation"
        ]
    },

    "non_profit": {
        "search_terms": [
            "international development NGOs",
            "health and education foundations",
            "microfinance donor programs",
            "environmental conservation NGOs",
            "humanitarian aid organizations"
        ],
        "pain_points": [
            "donor reporting & grant compliance documentation",
            "field project data collection & verification",
            "volunteer management & onboarding",
            "procurement transparency & audit trails",
            "beneficiary database deduplication"
        ],
        "signals": [
            "multi-million dollar grant award",
            "regional project expansion",
            "consortium partnership with UN agencies",
            "country program strategy launch",
            "major recruitment drive"
        ],
        "solutions": [
            "donor reporting automation engine",
            "field data collection workflow",
            "volunteer intake AI chatbot",
            "Workflow Automation"
        ]
    },

    "professional_services": {
        "search_terms": [
            "commercial law firms",
            "accounting and audit firms",
            "management consulting companies",
            "human resources agencies",
            "tax advisory firms",
            "public relations agencies"
        ],
        "pain_points": [
            "billable hours tracking & client invoice delays",
            "manual proposal & pitch deck generation",
            "client document onboarding & KYC compliance",
            "knowledge retrieval across past case files",
            "recruitment screening & candidate shortlisting"
        ],
        "signals": [
            "new partner appointment",
            "merger of practice groups",
            "international affiliation announcement",
            "office expansion to new cities",
            "ranking in legal/accounting directories"
        ],
        "solutions": [
            "knowledge management AI agent",
            "document assembly automation",
            "client onboarding workflow",
            "Workflow Automation"
        ]
    },

    "hospitality": {
        "search_terms": [
            "boutique hotel chains",
            "luxury hotel groups",
            "restaurant and bar chains",
            "short-let apartment operators",
            "travel and tour agencies",
            "conference and event centers"
        ],
        "pain_points": [
            "direct booking vs OTA commission dependency",
            "guest review response & reputation management",
            "staff shift scheduling & banquet staffing",
            "food cost tracking & kitchen inventory waste",
            "corporate event booking inquiries turnaround"
        ],
        "signals": [
            "new hotel opening",
            "rebranding / renovation announcement",
            "hotel management agreement signing",
            "travel platform mobile app launch",
            "expansion into secondary cities"
        ],
        "solutions": [
            "AI concierge & booking assistant",
            "guest reputation response agent",
            "event venue booking automation",
            "Workflow Automation"
        ]
    }
}


# Aliases mapping for user convenience and robust matching
INDUSTRY_ALIASES = {
    "logistics": "transportation",
    "freight": "transportation",
    "transport": "transportation",
    "ngos": "non_profit",
    "ngo": "non_profit",
    "nonprofit": "non_profit",
    "fintech": "financial_services",
    "finance": "financial_services",
    "bank": "banking",
    "insurtech": "insurance",
    "proptech": "real_estate",
    "edtech": "education",
    "healthtech": "healthcare",
    "agritech": "agriculture",
    "telco": "telecommunications",
    "telecom": "telecommunications",
    "fmcg": "food_beverage",
    "software": "technology",
    "tech": "technology",
}


def get_industry_profile(industry: str) -> dict:
    """
    Get industry profile by industry name or alias.
    Falls back to a default profile structure if industry is unknown.
    """
    key = industry.lower().strip().replace(" ", "_")
    if key in INDUSTRY_ALIASES:
        key = INDUSTRY_ALIASES[key]
    
    if key in INDUSTRY_PROFILES:
        return INDUSTRY_PROFILES[key]
    
    # Generic fallback profile for unlisted industries
    return {
        "search_terms": [
            f"{industry} companies",
            f"{industry} platforms",
            f"{industry} service providers",
            f"{industry} enterprises"
        ],
        "pain_points": [
            "manual operations",
            "customer support",
            "workflow efficiency",
            "compliance and reporting",
            "growth and scaling"
        ],
        "signals": [
            "expansion",
            "hiring",
            "funding",
            "digital transformation",
            "new branch"
        ],
        "solutions": [
            "Technical Scoping Audit",
            "Workflow Automation",
            "Custom AI Agents",
            "Data Integration Pipeline"
        ]
    }


def get_all_industries() -> list:
    """Get list of all supported canonical industry keys"""
    return list(INDUSTRY_PROFILES.keys())


def get_industries_by_solution(solution: str) -> list:
    """Get industries that offer or recommend a specific solution"""
    matching_industries = []
    sol_lower = solution.lower()
    for industry, profile in INDUSTRY_PROFILES.items():
        if any(sol_lower in s.lower() for s in profile.get('solutions', [])):
            matching_industries.append(industry)
    return matching_industries
