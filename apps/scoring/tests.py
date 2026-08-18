from django.test import TestCase

from apps.campaigns.models import Campaign
from apps.companies.models import Company
from apps.signals.models import Evidence
from apps.scoring.tasks import (
    _build_identified_problem,
    _looks_like_operating_company,
    _sells_the_solution,
)


class ProblemSpecificityTests(TestCase):
    def test_build_identified_problem_uses_company_specific_ai_evidence(self):
        campaign = Campaign.objects.create(
            name='Logistics prospecting',
            industry='transportation',
            pain_points=['driver onboarding and background verification', 'real-time shipment tracking inquiries'],
            minimum_score=12,
        )
        company = Company.objects.create(
            name='Bluewave Logistics',
            domain='bluewave.com',
            industry='transportation',
            country='Nigeria',
            city='Lagos',
        )
        Evidence.objects.create(
            company=company,
            evidence_type='audit_finding',
            title='Preliminary Technical Audit',
            description='Observed Bottlenecks: Dispatch team still enters driver data manually in spreadsheets and reconciles vehicle status across WhatsApp, email, and Excel. Hypothesized Leakage: Delays in driver verification can slow onboarding, increase fraud risk, and reduce fleet utilization.',
            source_url='https://bluewave.com',
            source_name='AI Preliminary Audit',
            confidence=0.9,
        )

        result = _build_identified_problem(company, campaign, list(company.evidence.all()))

        self.assertIn('dispatch team still enters driver data manually', result.lower())
        self.assertNotIn('driver onboarding and background verification', result.lower())

    def test_build_identified_problem_prefers_structured_data(self):
        campaign = Campaign.objects.create(
            name='Logistics prospecting',
            industry='transportation',
            pain_points=['manual dispatch'],
            minimum_score=12,
        )
        company = Company.objects.create(
            name='Bluewave Logistics',
            domain='bluewave.com',
            industry='transportation',
            country='Nigeria',
            city='Lagos',
        )
        from apps.enrichment.models import CompanyData
        CompanyData.objects.create(
            company=company,
            business_description='Bluewave runs a fleet of 40 trucks across Lagos and Abuja.',
            services_offered=['Freight forwarding', 'Warehousing'],
        )

        result = _build_identified_problem(company, campaign, [])

        self.assertIn('fleet of 40 trucks', result.lower())
        self.assertIn('freight forwarding', result.lower())


class OperatingCompanyGateTests(TestCase):
    def test_rejects_vendor_domain(self):
        company = Company.objects.create(
            name='Appian',
            domain='appian.com',
            industry='technology',
            description='Low-code automation platform',
        )
        self.assertFalse(_looks_like_operating_company(company))

    def test_accepts_operating_company(self):
        company = Company.objects.create(
            name='Bluewave Logistics',
            domain='bluewave.com',
            industry='transportation',
            country='Nigeria',
            description='Freight forwarding and warehousing across Nigeria.',
        )
        self.assertTrue(_looks_like_operating_company(company))

    def test_sells_the_solution_detects_vendor(self):
        company = Company.objects.create(
            name='Tapnet',
            domain='tapnet.co.za',
            industry='transportation',
            description='Tapnet is a logistics automation company. We provide workflow automation software and our platform helps logistics teams.',
        )
        self.assertTrue(_sells_the_solution(company))

    def test_sells_the_solution_accepts_operator(self):
        company = Company.objects.create(
            name='Bluewave Logistics',
            domain='bluewave.com',
            industry='transportation',
            description='Freight forwarding and warehousing across Nigeria.',
        )
        self.assertFalse(_sells_the_solution(company))