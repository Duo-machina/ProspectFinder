"""
Target client segments for Pluggedspace lead discovery, scoring, and qualification.

This module defines the 5 priority target client segments and their Ideal Customer
Profiles (ICPs). It is segment-first and problem-first: we don't sell AI to companies,
we solve complex business and technology problems with software, AI, data and
infrastructure.

Each segment defines: ICP attributes, pain points, buying signals/triggers, buyer
titles, primary entry offers, Weave potential, search queries, exclusions, priority.

The industry profiles in services/industry_profiles.py map onto these 5 segments via
SEGMENT_TO_INDUSTRIES / INDUSTRY_TO_SEGMENT.
"""
from typing import Optional

from services.segments.segment_technology import SEGMENT as SEGMENT_TECHNOLOGY
from services.segments.segment_financial import SEGMENT as SEGMENT_FINANCIAL
from services.segments.segment_industrial import SEGMENT as SEGMENT_INDUSTRIAL
from services.segments.segment_logistics import SEGMENT as SEGMENT_LOGISTICS
from services.segments.segment_retail import SEGMENT as SEGMENT_RETAIL

# Assemble the full segment registry (key -> segment dict with priority_rank).
TARGET_SEGMENTS = {
    "technology_digital_products": SEGMENT_TECHNOLOGY,
    "financial_services_fintech": SEGMENT_FINANCIAL,
    "industrial_engineering_manufacturing": SEGMENT_INDUSTRIAL,
    "logistics_supply_chain": SEGMENT_LOGISTICS,
    "multi_location_retail_commerce": SEGMENT_RETAIL,
}


# Tier 2 verticals — explicitly NOT primary segments for now.
TIER_2_VERTICALS = {
    "healthcare": "High potential, but domain/compliance requirements can make sales and implementation more demanding.",
    "government_public_sector": "Potentially huge contracts, but procurement cycles are slower; requirements differ from normal B2B sales.",
    "energy_utilities": "Excellent technical fit (monitoring, infrastructure, asset intelligence), but longer enterprise sales cycles.",
    "telecommunications": "Potentially enormous contracts, but a specialized market with strong incumbents and heavy infrastructure requirements.",
    "education": "Viable, but generally lower initial contract value than the five priority segments.",
}


# ---------------------------------------------------------------------------
# Mapping between industry profiles and the 5 segments
# ---------------------------------------------------------------------------
SEGMENT_TO_INDUSTRIES = {
    "technology_digital_products": ["technology", "media", "entertainment", "sports"],
    "financial_services_fintech": ["banking", "financial_services", "insurance"],
    "industrial_engineering_manufacturing": [
        "manufacturing", "oil_gas", "construction", "energy", "food_beverage", "agriculture",
    ],
    "logistics_supply_chain": ["transportation", "real_estate"],
    "multi_location_retail_commerce": [
        "retail", "distribution", "hospitality", "professional_services",
    ],
}

# Build a reverse lookup: industry key -> segment key (first mapping wins).
INDUSTRY_TO_SEGMENT = {}
for _seg_key, _industries in SEGMENT_TO_INDUSTRIES.items():
    for _ind in _industries:
        if _ind not in INDUSTRY_TO_SEGMENT:
            INDUSTRY_TO_SEGMENT[_ind] = _seg_key

# Extra aliases/keys the engine may use.
INDUSTRY_TO_SEGMENT.update({
    "distribution": "multi_location_retail_commerce",
    "fmcg": "multi_location_retail_commerce",
    "oil_gas": "logistics_supply_chain",  # field logistics & equipment tracking
})


# ---------------------------------------------------------------------------
# Accessor functions
# ---------------------------------------------------------------------------
def get_segment(segment_key: str) -> Optional[dict]:
    """Get a target segment definition by canonical key."""
    key = segment_key.lower().strip().replace(" ", "_")
    return TARGET_SEGMENTS.get(key)


def get_segments() -> list:
    """Get all segment keys sorted by priority rank."""
    return sorted(TARGET_SEGMENTS.keys(), key=lambda k: TARGET_SEGMENTS[k]["priority_rank"])


def get_segment_for_industry(industry: str) -> Optional[str]:
    """Get the target segment key for a given industry key (or alias)."""
    from services.industry_profiles import INDUSTRY_ALIASES

    key = (industry or "").lower().strip().replace(" ", "_")
    if key in INDUSTRY_ALIASES:
        key = INDUSTRY_ALIASES[key]
    return INDUSTRY_TO_SEGMENT.get(key)


def get_industries_for_segment(segment_key: str) -> list:
    """Get the list of industry keys belonging to a segment."""
    return SEGMENT_TO_INDUSTRIES.get(segment_key, [])


def get_all_primary_industries() -> set:
    """Get the set of all industry keys covered by the 5 priority segments."""
    return set().union(*SEGMENT_TO_INDUSTRIES.values())


def get_scope_summary() -> dict:
    """Return a summary useful for dashboards/admin: segment -> industries + priority."""
    summary = {}
    for key in get_segments():
        seg = TARGET_SEGMENTS[key]
        summary[key] = {
            "name": seg["name"],
            "priority": seg["priority"],
            "priority_rank": seg["priority_rank"],
            "industries": SEGMENT_TO_INDUSTRIES.get(key, []),
            "primary_offers": seg["primary_offers"],
            "weave_potential": seg["weave_potential"],
        }
    return summary