"""
Lead scoring service for calculating lead scores based on evidence and company data.
"""
from typing import Dict, List, Optional
from apps.scoring.models import Lead
from apps.companies.models import Company
from apps.contacts.models import Contact
from apps.signals.models import Evidence
from services.industry_profiles import get_industry_profile
from services.target_segments import get_segment_for_industry


class LeadScorer:
    """Calculate lead scores using the 20-point model + Lead Opportunity Score"""

    def classify_segment(self, company: Company) -> Optional[str]:
        """
        Classify a company into its target segment based on industry.
        Sets company.segment FK if a priority segment matches, otherwise leaves it null.
        Returns the segment key or None.
        """
        segment_key = get_segment_for_industry(company.industry)
        if not segment_key:
            if company.segment:
                company.segment = None
                company.save(update_fields=['segment'])
            return None

        # Import lazily to avoid circular imports at module load
        from apps.segments.models import TargetSegment
        segment = TargetSegment.objects.filter(key=segment_key).first()
        if segment and company.segment_id != segment.id:
            company.segment = segment
            company.save(update_fields=['segment'])
        return segment_key

    def calculate_lead_score(self, company: Company, campaign, evidence_list: list = None) -> Dict:
        # Also classify the company's segment (idempotent, best-effort)
        try:
            self.classify_segment(company)
        except Exception:
            pass

        # Compute + persist the Lead Opportunity Score
        try:
            opportunity = self.calculate_opportunity_score(company, evidence_list)
            company.opportunity_score = opportunity['total_score']
            company.scoring_breakdown = opportunity
            company.save(update_fields=['opportunity_score', 'scoring_breakdown'])
        except Exception:
            pass

        if evidence_list is None:
            evidence_list = list(company.evidence.all())

        self._structured_data = company.structured_data.order_by('-last_analyzed_at').first()
        
        # Calculate individual components
        problem_fit = self._calculate_problem_fit(company, campaign, evidence_list)
        company_fit = self._calculate_company_fit(company, campaign)
        decision_maker_fit = self._calculate_decision_maker_fit(company, campaign)
        timing_fit = self._calculate_timing_fit(evidence_list)
        
        # Calculate confidence multiplier
        confidence_multiplier = self._calculate_confidence_multiplier(company, evidence_list)
        
        # Calculate total score
        base_score = problem_fit + company_fit + decision_maker_fit + timing_fit
        final_score = int(round(base_score * confidence_multiplier))
        final_score = min(final_score, 20)  # Cap at 20
        
        return {
            'problem_fit': problem_fit,
            'company_fit': company_fit,
            'decision_maker_fit': decision_maker_fit,
            'timing_fit': timing_fit,
            'confidence_multiplier': confidence_multiplier,
            'total_score': final_score
        }

    def calculate_opportunity_score(self, company: Company, evidence_list: list = None) -> Dict:
        """
        Calculate the Lead Opportunity Score (0-100 + up to +5 automation bonus).
        This is the richer scoring model used for prioritization and qualification,
        alongside the 20-point Lead score.
        """
        if evidence_list is None:
            evidence_list = list(company.evidence.all())

        self._structured_data = company.structured_data.order_by('-last_analyzed_at').first()

        # --- ICP match (0-20) ---
        segment_key = get_segment_for_industry(company.industry)
        icp_match = 0
        if segment_key:
            icp_match = 20  # Full segment/industry alignment
            # Bonus if we actually have the company classified
            if company.segment and company.segment.key == segment_key:
                icp_match = 20

        # --- Company size (0-10) ---
        employee_count = company.employee_count or getattr(self._structured_data, 'team_size_estimate', None)
        company_size = 0
        if employee_count:
            if 20 <= employee_count <= 500:  # Sweet spot
                company_size = 10
            elif employee_count > 500:
                company_size = 5
            else:
                company_size = 3

        # --- Operational complexity (0-10) ---
        complexity = 0
        text = self._company_text(company)
        multi_location = any(term in text for term in ('branches', 'locations', 'multiple sites', 'warehouse', 'facilities'))
        if multi_location:
            complexity += 5
        if company.city:
            complexity += 2
        if company.description:
            complexity += 3

        # --- Technology need (0-10) ---
        tech_need = 0
        tech_keywords = ['automation', 'integrat', 'platform', 'software', 'digital', 'erp', 'api', 'infrastructure', 'data']
        hits = sum(1 for k in tech_keywords if k in text)
        tech_need = min(hits, 5)  # 0-5 from keywords
        if company.segment and company.segment.search_queries:
            # Segment clearly targets tech/automation problems
            tech_need = min(tech_need + 3, 10)
        # Hiring engineers is a strong signal
        if any('hiring' in e.evidence_type.lower() or 'engineering' in e.evidence_type.lower() for e in evidence_list):
            tech_need = min(tech_need + 2, 10)

        # --- Buying trigger (0-20) ---
        trigger = 0
        high_value = ['expansion', 'hiring', 'funding', 'new_branch', 'acquisition', 'growth']
        high_value_detected = 0
        for e in evidence_list:
            et = e.evidence_type.lower()
            if any(s in et for s in high_value):
                high_value_detected += 1
                if e.is_recent(days=90):
                    trigger += 10  # Recent strong trigger
                else:
                    trigger += 5
        trigger = min(trigger + min(high_value_detected, 4), 20)
        if not evidence_list:
            trigger = 0

        # --- Decision-maker found (0-10) ---
        dm = 0
        contacts = company.contacts.filter(is_decision_maker=True)
        if contacts.exists():
            dm += 5
        if contacts.filter(verified=True).exists():
            dm += 3
        if contacts.filter(email__isnull=False).exclude(email='').exists():
            dm += 2

        # --- Budget potential (0-10) ---
        budget = 0
        if company.revenue_estimate:
            budget = 6
        if employee_count and employee_count >= 50:
            budget = min(budget + 4, 10)
        elif employee_count and employee_count >= 20:
            budget = min(budget + 2, 10)

        # --- Solution fit (0-10) ---
        solution_fit = 0
        if company.segment and company.segment.primary_offers:
            # Segment primary offers are a good fit signal
            solution_fit = 7
        industry_profile = get_industry_profile(company.industry)
        if industry_profile and industry_profile.get('solutions'):
            solution_fit = min(solution_fit + 3, 10)

        # --- Automation & Agentic fit (bonus, 0-5) ---
        automation_fit = 0
        if company.segment:
            weave_val = (company.segment.weave_potential or '').lower()
            if 'very' in weave_val:
                automation_fit = 5
            elif 'high' in weave_val:
                automation_fit = 4
        # Multi-step automation keywords add to automation fit
        automation_keywords = ['automation', 'workflow', 'customer service', 'dispatch', 'reporting', 'support']
        if any(k in text for k in automation_keywords):
            automation_fit = min(automation_fit + 1, 5)

        # --- Contactability (0-5) ---
        contactability = 0
        if company.email:
            contactability += 2
        if company.phone:
            contactability += 1
        if company.linkedin_url:
            contactability += 1
        if contacts.filter(email__isnull=False).exclude(email='').exists():
            contactability += 1

        # --- Total (cap at 100 + up to 5 bonus = 105 max, present as 0-100 base + bonus) ---
        base_total = (
            icp_match + company_size + complexity + tech_need +
            trigger + dm + budget + solution_fit + contactability
        )
        total = min(base_total + automation_fit, 105)

        return {
            'total_score': min(total, 100),  # Report base score capped at 100
            'base_score': base_total,
            'automation_bonus': automation_fit,
            'weave_bonus': automation_fit,  # Backward compatibility
            'icp_match': icp_match,
            'company_size': company_size,
            'operational_complexity': complexity,
            'technology_need': tech_need,
            'buying_trigger': trigger,
            'decision_maker_found': dm,
            'budget_potential': budget,
            'solution_fit': solution_fit,
            'contactability': contactability,
            'segment_key': segment_key,
        }

    def _calculate_problem_fit(self, company: Company, campaign, evidence_list: list) -> int:
        """
        Calculate problem fit score (0-5).
        Measures how well company problems match target service offerings.
        """
        score = 0
        
        # Check if company has identified problems
        description_lower = self._company_text(company)
        if description_lower:
            
            # Check for pain points in description
            for pain_point in campaign.pain_points:
                if self._matches_pain_point(description_lower, pain_point):
                    score += 1
        
        # Check evidence for problem indicators
        problem_evidence = [e for e in evidence_list if any(keyword in e.evidence_type.lower() for keyword in [
            'manual', 'customer', 'technology', 'operational', 'automation', 'compliance'
        ])]
        
        if problem_evidence:
            score += min(len(problem_evidence), 2)  # Max 2 points from evidence
        
        # Check industry alignment
        industry_profile = get_industry_profile(company.industry)
        if industry_profile:
            # Check if company industry has relevant pain points
            matching_pain_points = set(campaign.pain_points) & set(industry_profile.get('pain_points', []))
            score += min(len(matching_pain_points), 2)  # Max 2 points from industry match
        
        return min(score, 5)
    
    def _calculate_company_fit(self, company: Company, campaign) -> int:
        """
        Calculate company fit score (0-5).
        Measures company size, complexity, and operational maturity.
        """
        score = 0
        
        # Campaign industry and geography are stronger fit signals than a generic
        # keyword that happened to appear on the website.
        if company.industry and company.industry.lower() == campaign.industry.lower():
            score += 2

        locations = [location.lower() for location in (campaign.locations or [])]
        if locations and (company.country.lower() in locations or company.city.lower() in locations):
            score += 1

        # Employee size scoring
        employee_count = company.employee_count or getattr(self._structured_data, 'team_size_estimate', None)
        if employee_count:
            if campaign.company_size_min and employee_count >= campaign.company_size_min:
                score += 1
            if campaign.company_size_max and employee_count <= campaign.company_size_max:
                score += 1
            if 20 <= employee_count <= 500:  # Sweet spot for B2B
                score += 1
        
        # Multiple locations indicate complexity
        if company.city or company.description:
            # Simple heuristic for multi-location
            if any(term in self._company_text(company) for term in ('branches', 'locations', 'multiple sites')):
                score += 1
        
        # Technology maturity indicators
        if company.linkedin_url or company.website_verified:
            score += 1

        if company.email:
            score += 1
        
        return min(score, 5)

    def _company_text(self, company: Company) -> str:
        """Return normalized company and website text used by scoring."""
        structured = getattr(self, '_structured_data', None)
        parts = [company.description or '']
        if structured:
            parts.extend([
                structured.business_description or '',
                ' '.join(structured.services_offered or []),
                ' '.join(structured.products_offered or []),
                ' '.join(structured.open_positions or []),
            ])
        return ' '.join(parts).lower()

    @staticmethod
    def _matches_pain_point(text: str, pain_point: str) -> bool:
        phrase = ' '.join((pain_point or '').lower().split())
        if not phrase:
            return False
        if phrase in text:
            return True
        terms = [term for term in phrase.split() if len(term) > 3]
        return len(terms) >= 2 and sum(term in text for term in terms) >= max(2, len(terms) // 2)
    
    def _calculate_decision_maker_fit(self, company: Company, campaign) -> int:
        """
        Calculate decision maker fit score (0-5).
        Measures availability and accessibility of decision makers.
        """
        score = 0
        
        # Check for target roles
        target_roles = campaign.target_roles if campaign.target_roles else ['CEO', 'COO', 'CTO']
        contacts = company.contacts.filter(is_decision_maker=True)
        
        # Check if we have any decision makers
        if contacts.exists():
            score += 1
        
        # Check if we have target roles
        for contact in contacts:
            if contact.is_target_role(target_roles):
                score += 1
                break
        
        # Check for verified contacts
        verified_contacts = contacts.filter(verified=True)
        if verified_contacts.exists():
            score += 1
        
        # Check for contact information
        if contacts.filter(email__isnull=False).exclude(email='').exists():
            score += 1
        
        # Check for LinkedIn profiles
        if contacts.filter(linkedin_url__isnull=False).exclude(linkedin_url='').exists():
            score += 1

        if company.email:
            score += 1
        if company.phone:
            score += 1

        return min(score, 5)
    
    def _calculate_timing_fit(self, evidence_list: list) -> int:
        """
        Calculate timing fit score (0-5).
        Measures urgency and buying signals.
        """
        score = 0
        
        # High-value signals
        high_value_signals = ['expansion', 'hiring', 'funding', 'new_branch', 'acquisition', 'growth']
        
        for evidence in evidence_list:
            if any(signal in evidence.evidence_type.lower() for signal in high_value_signals):
                score += 1
                if evidence.is_recent(days=90):  # Recent signal gets extra point
                    score += 1
        
        # Check for multiple signals
        if len(evidence_list) >= 3:
            score += 1
        
        # Check for recent activity
        recent_evidence = [e for e in evidence_list if e.is_recent(days=180)]
        if len(recent_evidence) >= 2:
            score += 1
        
        return min(score, 5)
    
    def _calculate_confidence_multiplier(self, company: Optional[Company], evidence_list: list) -> float:
        """
        Calculate confidence multiplier (0.0 to 1.0).
        Measures reliability of company data and evidence.
        """
        # Baseline confidence from verified company attributes
        base_confidence = 0.65
        if company:
            if company.email or company.phone:
                base_confidence += 0.1
            if company.website_verified or company.description:
                base_confidence += 0.05
            if getattr(self, '_structured_data', None):
                base_confidence += 0.05

        if not evidence_list:
            return min(base_confidence, 0.85)

        # Average confidence from evidence
        total_confidence = sum(getattr(e, 'confidence', 0.5) for e in evidence_list)
        avg_confidence = total_confidence / len(evidence_list)

        # Blend base company confidence with evidence confidence
        blended = (base_confidence * 0.4) + (avg_confidence * 0.6)

        # Boost confidence if multiple distinct evidence sources exist
        if len(evidence_list) >= 3:
            blended = min(blended + 0.1, 1.0)

        return max(min(round(blended, 2), 1.0), 0.5)
    
    def generate_lead_reasoning(self, scoring_result: Dict, company: Company, evidence_list: list) -> str:
        """
        Generate human-readable reasoning for the lead score.
        """
        reasoning_parts = []
        
        # Problem fit reasoning
        if scoring_result['problem_fit'] >= 4:
            reasoning_parts.append("Strong problem alignment with service offerings")
        elif scoring_result['problem_fit'] >= 2:
            reasoning_parts.append("Moderate problem alignment")
        else:
            reasoning_parts.append("Limited problem alignment")
        
        # Company fit reasoning
        if scoring_result['company_fit'] >= 4:
            reasoning_parts.append("Company size and complexity indicate good fit")
        elif scoring_result['company_fit'] >= 2:
            reasoning_parts.append("Company profile shows reasonable fit")
        else:
            reasoning_parts.append("Company profile shows limited fit")
        
        # Decision maker reasoning
        if scoring_result['decision_maker_fit'] >= 4:
            reasoning_parts.append("Decision makers identified and contactable")
        elif scoring_result['decision_maker_fit'] >= 2:
            reasoning_parts.append("Some decision maker information available")
        else:
            reasoning_parts.append("Limited decision maker information")
        
        # Timing reasoning
        if scoring_result['timing_fit'] >= 4:
            reasoning_parts.append("Strong buying signals and good timing")
        elif scoring_result['timing_fit'] >= 2:
            reasoning_parts.append("Some buying signals detected")
        else:
            reasoning_parts.append("Limited buying signals")
        
        # Evidence summary
        if evidence_list:
            signal_types = [e.evidence_type for e in evidence_list]
            reasoning_parts.append(f"Detected signals: {', '.join(signal_types[:3])}")
        
        return '. '.join(reasoning_parts) + '.'
    
    def recommend_solution(self, company: Company, scoring_result: Dict) -> str:
        """
        Recommend the best solution based on lead analysis.
        Prefers segment primary offers, then industry profile, then heuristics.
        """
        # Segment primary offer is the strongest signal
        if company.segment and company.segment.primary_offers:
            return company.segment.primary_offers[0]

        # Industry profile fallback
        industry_profile = get_industry_profile(company.industry)
        if industry_profile and industry_profile.get('solutions'):
            return industry_profile['solutions'][0]

        # Heuristic fallback
        if scoring_result.get('problem_fit', 0) >= 4 and scoring_result.get('timing_fit', 0) >= 4:
            return 'Workflow Automation'  # High urgency and problem fit suggests workflow automation
        elif scoring_result.get('company_fit', 0) >= 4:
            return 'Custom Infrastructure'  # Complex company needs custom solutions
        else:
            return 'Process Automation'  # Default to automation
