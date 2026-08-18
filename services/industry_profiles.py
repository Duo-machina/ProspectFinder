"""
Industry profiles for lead discovery, scoring, and qualification.
Contains search terms (targeting Nigeria, Sub-Saharan Africa, and Global markets),
pain points, buying signals, and recommended solutions for each industry.
"""

INDUSTRY_PROFILES = {
    "banking": {
        "search_terms": [
            "commercial banks Nigeria",
            "digital banks Nigeria",
            "microfinance banks Nigeria",
            "tier 1 banks Nigeria",
            "commercial banks Africa",
            "neobanks Sub-Saharan Africa",
            "digital banking platforms Global",
            "merchant banks Lagos"
        ],
        "pain_points": [
            "KYC and AML compliance",
            "manual loan processing",
            "customer onboarding drop-off",
            "core banking integration",
            "fraud detection & risk monitoring",
            "regulatory reporting CBNC/NFIU",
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
            "Pluggedspace Scoping Audit",
            "Technical Workflow Diagnosis",
            "automated KYC/AML workflow",
            "AI customer service agents",
            "regulatory reporting automation",
            "risk scoring infrastructure"
        ]
    },

    "financial_services": {
        "search_terms": [
            "fintech companies Nigeria",
            "payment gateways Nigeria",
            "asset management companies Nigeria",
            "lending platforms Nigeria",
            "fintech startups Africa",
            "wealthtech companies Sub-Saharan Africa",
            "global fintech platforms",
            "remittance companies Lagos"
        ],
        "pain_points": [
            "high customer acquisition cost",
            "transaction reconciliation",
            "regulatory compliance SEC/CBN",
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
            "Pluggedspace Scoping Audit",
            "Financial Infrastructure Diagnosis",
            "automated reconciliation engine",
            "AI dispute resolution",
            "credit risk scoring",
            "compliance automation"
        ]
    },

    "insurance": {
        "search_terms": [
            "insurance companies Nigeria",
            "insurtech startups Nigeria",
            "health insurance providers Nigeria",
            "life underwriters Nigeria",
            "insurance brokers Lagos",
            "insurance companies Kenya",
            "insurtech platforms Africa"
        ],
        "pain_points": [
            "slow claims processing",
            "manual policy underwriting",
            "fraudulent claims detection",
            "low consumer trust & penetration",
            "agent distribution network management",
            "NAICOM regulatory compliance"
        ],
        "signals": [
            "insurtech funding",
            "micro-insurance product launch",
            "health maintenance organization (HMO) expansion",
            "digital claims portal launch",
            "partnership with telcos"
        ],
        "solutions": [
            "Pluggedspace Scoping Audit",
            "Insurance Workflow Diagnosis",
            "claims processing automation",
            "AI underwriting assistant",
            "fraud detection engine",
            "policyholder customer support agent"
        ]
    },

    "healthcare": {
        "search_terms": [
            "private hospital groups Nigeria",
            "diagnostic centres Lagos",
            "healthtech startups Nigeria",
            "pharmaceutical manufacturers Nigeria",
            "telemedicine platforms Africa",
            "medical chains Sub-Saharan Africa",
            "healthtech companies Global"
        ],
        "pain_points": [
            "manual patient intake & records",
            "appointment scheduling & no-shows",
            "hmo billing and claims reconciliation",
            "medical inventory management",
            "patient follow-up & compliance",
            "fragmented electronic health records (EHR)"
        ],
        "signals": [
            "new branch/hospital launch",
            "telehealth platform launch",
            "international hospital accreditation",
            "medical equipment procurement",
            "healthtech funding"
        ],
        "solutions": [
            "Pluggedspace Scoping Audit",
            "Healthtech Infrastructure Diagnosis",
            "AI patient triage and appointment agent",
            "EHR data integration",
            "HMO billing automation",
            "telemedicine workflow engine"
        ]
    },

    "education": {
        "search_terms": [
            "private universities Nigeria",
            "international schools Lagos",
            "edtech startups Nigeria",
            "online learning platforms Africa",
            "tertiary institutions Nigeria",
            "corporate training providers Global"
        ],
        "pain_points": [
            "manual admissions processing",
            "tuition fee collection & tracking",
            "student support response delays",
            "learning management system (LMS) integration",
            "alumni engagement",
            "accreditation documentation"
        ],
        "signals": [
            "new campus opening",
            "e-learning portal launch",
            "international university partnership",
            "NUC program accreditation",
            "edtech venture investment"
        ],
        "solutions": [
            "Pluggedspace Scoping Audit",
            "Education Systems Diagnosis",
            "admissions automation agent",
            "student support AI chatbot",
            "tuition reconciliation engine",
            "LMS integration tools"
        ]
    },

    "manufacturing": {
        "search_terms": [
            "FMCG manufacturing companies Nigeria",
            "industrial manufacturers Lagos",
            "food and beverage manufacturers Nigeria",
            "packaging companies Nigeria",
            "manufacturing companies Sub-Saharan Africa",
            "chemical manufacturing plants Nigeria"
        ],
        "pain_points": [
            "supply chain downtime",
            "raw material inventory tracking",
            "preventive equipment maintenance",
            "quality control documentation",
            "distributor order management",
            "factory floor reporting"
        ],
        "signals": [
            "ISO certification",
            "factory expansion",
            "new product line launch",
            "automation equipment installation",
            "export license acquisition"
        ],
        "solutions": [
            "Pluggedspace Scoping Audit",
            "Manufacturing Workflow Diagnosis",
            "predictive maintenance workflows",
            "distributor ordering portal",
            "quality management automation",
            "factory reporting dashboard"
        ]
    },

    "oil_gas": {
        "search_terms": [
            "oil servicing companies Nigeria",
            "upstream oil and gas companies Nigeria",
            "downstream petroleum distributors Nigeria",
            "epc contractors oil gas Nigeria",
            "energy engineering firms Port Harcourt",
            "oilfield servicing West Africa"
        ],
        "pain_points": [
            "NUPRC/NMDPRA regulatory compliance",
            "HSE (Health, Safety, Environment) audit tracking",
            "tender and bid document management",
            "field logistics & equipment tracking",
            "subcontractor compliance",
            "local content reporting (NCDMB)"
        ],
        "signals": [
            "NCDMB certification",
            "marginal field award",
            "major offshore contract win",
            "HSE milestone achievement",
            "joint venture partnership"
        ],
        "solutions": [
            "Pluggedspace Scoping Audit",
            "Energy Infrastructure Diagnosis",
            "regulatory compliance automation",
            "tender document generation agent",
            "HSE audit tracking system",
            "contractor compliance dashboard"
        ]
    },

    "construction": {
        "search_terms": [
            "civil engineering companies Nigeria",
            "building construction contractors Lagos",
            "infrastructure developers Nigeria",
            "real estate construction firms Nigeria",
            "construction companies Kenya",
            "mega project contractors West Africa"
        ],
        "pain_points": [
            "project delay and cost overrun tracking",
            "site material procurement",
            "subcontractor daily reporting",
            "architectural document versioning",
            "client progress reporting",
            "safety compliance audits"
        ],
        "signals": [
            "government infrastructure contract win",
            "commercial project groundbreaking",
            "equipment fleet expansion",
            "joint venture announcement"
        ],
        "solutions": [
            "Pluggedspace Scoping Audit",
            "Construction Workflow Diagnosis",
            "project tracking workflow engine",
            "subcontractor management portal",
            "automated progress reporting",
            "procurement workflows"
        ]
    },

    "real_estate": {
        "search_terms": [
            "property development companies Lagos",
            "real estate developers Nigeria",
            "facility management companies Nigeria",
            "commercial real estate firms Abuja",
            "proptech startups Africa",
            "luxury real estate developers Nigeria"
        ],
        "pain_points": [
            "high volume of unqualified buyer leads",
            "manual property showing schedules",
            "tenant rent collection & reminders",
            "facility maintenance dispatch",
            "legal document & deed processing"
        ],
        "signals": [
            "new estate launch",
            "off-plan project sales",
            "proptech funding",
            "land acquisition announcement",
            "branch expansion"
        ],
        "solutions": [
            "Pluggedspace Scoping Audit",
            "Real Estate Ops Diagnosis",
            "proptech AI sales & inquiry agent",
            "tenant portal & automated rent collection",
            "facility maintenance dispatch workflow"
        ]
    },

    "telecommunications": {
        "search_terms": [
            "telecom operators Nigeria",
            "internet service providers (ISP) Lagos",
            "tower infrastructure companies Nigeria",
            "fiber optic network providers Nigeria",
            "telecom companies Sub-Saharan Africa",
            "mobile network operators Africa"
        ],
        "pain_points": [
            "high volume subscriber support tickets",
            "network outage dispatch & communication",
            "KYC SIM registration compliance (NCC)",
            "churn prediction and retention",
            "enterprise sales pipeline management"
        ],
        "signals": [
            "5G spectrum rollout",
            "fiber network expansion",
            "tower acquisition",
            "MVNO license approval",
            "data center launch"
        ],
        "solutions": [
            "subscriber support AI agent",
            "outage alert & dispatch automation",
            "enterprise sales workflow engine",
            "compliance automation",
            "Weave"
        ]
    },

    "technology": {
        "search_terms": [
            "SaaS startups Nigeria",
            "software development companies Lagos",
            "IT consulting firms Nigeria",
            "cloud infrastructure providers Africa",
            "tech startups Nairobi Kenya",
            "enterprise software companies Global"
        ],
        "pain_points": [
            "customer onboarding bottlenecks",
            "API technical documentation upkeep",
            "developer support workload",
            "SLA tracking and monitoring",
            "churn reduction"
        ],
        "signals": [
            "Y Combinator / Techstars accelerator entry",
            "seed / series A funding round",
            "product-hunt launch",
            "global expansion announcement",
            "engineering team hiring surge"
        ],
        "solutions": [
            "Weave",
            "AI technical support agent",
            "automated customer onboarding workflows",
            "API documentation generator"
        ]
    },

    "retail": {
        "search_terms": [
            "ecommerce stores Nigeria",
            "supermarket chains Lagos",
            "retail fashion brands Nigeria",
            "online marketplaces Africa",
            "quick commerce startups Nigeria",
            "consumer retail chains Sub-Saharan Africa"
        ],
        "pain_points": [
            "order status customer inquiry volume",
            "inventory sync across online & physical stores",
            "returns and refund processing",
            "cart abandonment recovery",
            "last-mile delivery coordination"
        ],
        "signals": [
            "new retail outlet opening",
            "mobile app launch",
            "ecommerce platform migration",
            "funding round",
            "black friday / festive campaign push"
        ],
        "solutions": [
            "AI sales and WhatsApp shopping agent",
            "automated order status update engine",
            "cart recovery automation",
            "inventory integration",
            "Weave"
        ]
    },

    "food_beverage": {
        "search_terms": [
            "food processing companies Nigeria",
            "beverage manufacturers Nigeria",
            "quick service restaurant (QSR) chains Lagos",
            "food brands Nigeria",
            "beverage distributors West Africa",
            "food packaging companies Nigeria"
        ],
        "pain_points": [
            "perishable inventory shelf-life tracking",
            "distributor order processing delays",
            "NAFDAC regulatory compliance audits",
            "franchise quality control consistency",
            "supply chain cold-chain monitoring"
        ],
        "signals": [
            "NAFDAC product approval",
            "new restaurant franchise opening",
            "factory expansion",
            "export distribution deal"
        ],
        "solutions": [
            "NAFDAC compliance workflow system",
            "distributor automated order agent",
            "franchise audit dashboard",
            "Weave"
        ]
    },

    "energy": {
        "search_terms": [
            "solar energy companies Nigeria",
            "renewable energy providers Lagos",
            "commercial solar installers Nigeria",
            "mini-grid developers Nigeria",
            "clean energy companies Sub-Saharan Africa",
            "energy transition firms Africa"
        ],
        "pain_points": [
            "site audit and solar proposal turnaround time",
            "customer installment payment collection",
            "field technician dispatch and scheduling",
            "remote solar inverter monitoring alert handling",
            "government renewable subsidy compliance"
        ],
        "signals": [
            "REA (Rural Electrification Agency) grant award",
            "commercial solar contract win",
            "climate fund investment",
            "mini-grid commissioning"
        ],
        "solutions": [
            "solar lead qualification & proposal agent",
            "payment reminder & automated collection workflow",
            "field technician dispatch system",
            "Weave"
        ]
    },

    "agriculture": {
        "search_terms": [
            "agribusiness companies Nigeria",
            "agritech startups Nigeria",
            "commercial farming ventures Nigeria",
            "agricultural export companies Nigeria",
            "agritech startups Kenya",
            "food processors West Africa"
        ],
        "pain_points": [
            "outgrower farmer network communication",
            "grain storage and loss tracking",
            "export certification and phytosanitary compliance",
            "farm-to-market logistics coordination",
            "weather and yield reporting"
        ],
        "signals": [
            "CBN Anchor Borrowers / agricultural grant",
            "export contract announcement",
            "processing plant installation",
            "agritech funding"
        ],
        "solutions": [
            "farmer network SMS/WhatsApp automated agent",
            "export documentation workflow",
            "outgrower management dashboard",
            "Weave"
        ]
    },

    "transportation": {
        "search_terms": [
            "logistics companies Nigeria",
            "freight forwarding companies Lagos",
            "3PL logistics providers Nigeria",
            "ride-hailing startups Nigeria",
            "fleet management companies Nigeria",
            "interstate transport companies Nigeria",
            "mobility tech startups Africa"
        ],
        "pain_points": [
            "driver onboarding and background verification",
            "real-time shipment tracking inquiries",
            "fleet vehicle maintenance scheduling",
            "port clearing documentation delays",
            "fuel consumption monitoring"
        ],
        "signals": [
            "fleet expansion",
            "new route launch",
            "mobility funding",
            "port logistics contract",
            "warehouse opening"
        ],
        "solutions": [
            "Pluggedspace Scoping Audit",
            "Logistics Infrastructure Diagnosis",
            "automated driver onboarding verification",
            "real-time tracking WhatsApp agent",
            "fleet maintenance workflow engine"
        ]
    },

    "media": {
        "search_terms": [
            "broadcasting companies Nigeria",
            "digital media agencies Lagos",
            "media production houses Nigeria",
            "publishing companies Nigeria",
            "outdoor advertising firms Lagos",
            "digital news platforms Africa"
        ],
        "pain_points": [
            "ad campaign performance reporting",
            "content licensing & rights management",
            "advertiser lead response times",
            "high volume media asset metadata tagging",
            "client billing and subscriptions"
        ],
        "signals": [
            "new channel launch",
            "streaming platform expansion",
            "agency merger / acquisition",
            "major brand ad partnership"
        ],
        "solutions": [
            "advertiser sales inquiry AI agent",
            "automated campaign reporting dashboard",
            "content rights workflow system",
            "Weave"
        ]
    },

    "entertainment": {
        "search_terms": [
            "music record labels Nigeria",
            "film production studios Nollywood",
            "event management companies Lagos",
            "talent management agencies Nigeria",
            "gaming & esports companies Africa",
            "entertainment platforms West Africa"
        ],
        "pain_points": [
            "artist contract & royalty tracking",
            "event ticketing & attendee verification",
            "sponsorship proposal management",
            "merchandise order fulfillment",
            "social audience inquiry automation"
        ],
        "signals": [
            "global distribution deal (Netflix/Prime/Universal)",
            "major festival announcement",
            "venture funding round",
            "international talent signing"
        ],
        "solutions": [
            "sponsorship & booking AI agent",
            "royalty & contract workflow system",
            "event support chatbot",
            "Weave"
        ]
    },

    "sports": {
        "search_terms": [
            "sports betting companies Nigeria",
            "sports management agencies Nigeria",
            "football academies Lagos",
            "sports media platforms Africa",
            "gaming and sports betting companies Kenya",
            "sports tech startups Global"
        ],
        "pain_points": [
            "high volume customer payout & KYC inquiries",
            "National Lottery Regulatory Commission (NLRC) compliance",
            "responsible gaming monitoring",
            "fan engagement automation",
            "sponsorship deal tracking"
        ],
        "signals": [
            "gaming license approval",
            "league sponsorship deal",
            "mobile app upgrade",
            "regional expansion"
        ],
        "solutions": [
            "24/7 customer support AI agent",
            "automated KYC verification",
            "compliance monitoring workflow",
            "Weave"
        ]
    },

    "government": {
        "search_terms": [
            "government agencies Nigeria",
            "federal ministries Abuja",
            "state government MDAs Lagos",
            "public sector ICT contractors Nigeria",
            "e-government service providers Africa",
            "public sector consulting firms Nigeria"
        ],
        "pain_points": [
            "sluggish citizen service request handling",
            "paper-based inter-agency file tracking",
            "public FOI / inquiry backlog",
            "tender document processing delays",
            "budget tracking and reporting transparency"
        ],
        "signals": [
            "e-governance initiative launch",
            "ICT infrastructure tender publication",
            "digital transformation mandate",
            "world bank / donor funded public project"
        ],
        "solutions": [
            "citizen service AI portal agent",
            "document workflow & file tracking system",
            "public inquiry automation",
            "e-government workflow engine",
            "Weave"
        ]
    },

    "non_profit": {
        "search_terms": [
            "NGOs Nigeria",
            "international non-governmental organizations Abuja",
            "development agencies Lagos",
            "humanitarian aid organizations Africa",
            "charitable foundations Nigeria",
            "civil society organizations Sub-Saharan Africa"
        ],
        "pain_points": [
            "rigorous donor grant reporting compliance",
            "field project monitoring and data collection",
            "volunteer intake and management",
            "beneficiary verification",
            "financial audit documentation"
        ],
        "signals": [
            "EU/USAID/UN grant award",
            "new regional program launch",
            "annual impact report release",
            "international partnership"
        ],
        "solutions": [
            "donor reporting automation engine",
            "field data collection workflow",
            "volunteer intake AI chatbot",
            "Weave"
        ]
    },

    "professional_services": {
        "search_terms": [
            "tier 1 law firms Lagos",
            "accounting and audit firms Nigeria",
            "management consulting firms Nigeria",
            "HR consulting firms Lagos",
            "tax advisory firms Nigeria",
            "commercial law firms Abuja"
        ],
        "pain_points": [
            "time-consuming legal research & document drafting",
            "client onboarding and engagement letters",
            "billing and billable hours tracking",
            "regulatory update tracking for clients",
            "proposal and pitch preparation"
        ],
        "signals": [
            "partner promotion / hiring",
            "new practice area launch",
            "merger announcement",
            "ranking in Chambers/Legal 500",
            "new office opening"
        ],
        "solutions": [
            "knowledge management AI agent",
            "document assembly automation",
            "client onboarding workflow",
            "Weave"
        ]
    },

    "hospitality": {
        "search_terms": [
            "luxury hotel groups Lagos",
            "hotel chains Nigeria",
            "resorts and leisure centers Nigeria",
            "short-let apartment operators Lagos",
            "travel and tourism agencies Nigeria",
            "hospitality management companies Sub-Saharan Africa"
        ],
        "pain_points": [
            "24/7 guest reservation inquiries",
            "multi-channel booking synchronization",
            "guest review response and reputation management",
            "event venue booking coordination",
            "housekeeping and maintenance dispatch"
        ],
        "signals": [
            "new hotel opening",
            "brand rebranding or renovation",
            "international hotel franchise agreement",
            "expansion into secondary cities"
        ],
        "solutions": [
            "AI concierge & booking assistant",
            "guest reputation response agent",
            "event venue booking automation",
            "Weave"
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
            f"{industry} companies Nigeria",
            f"{industry} companies Lagos",
            f"{industry} companies Africa",
            f"{industry} companies Global"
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
            "Weave",
            "workflow automation",
            "custom AI agents"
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
