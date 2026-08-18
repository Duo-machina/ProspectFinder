"""
HubSpot CRM integration service for lead and contact synchronization.
Uses HubSpot CRM API v3 with Private App Access Token.
"""
import os
import requests
from typing import Dict, Optional
from django.conf import settings
from apps.scoring.models import Lead


class HubSpotService:
    """Service for interacting with HubSpot CRM API (v3)"""

    def __init__(self, access_token: Optional[str] = None):
        self.access_token = (
            access_token
            or os.environ.get('HUBSPOT_ACCESS_TOKEN', '')
            or getattr(settings, 'HUBSPOT_ACCESS_TOKEN', '')
        )
        self.base_url = "https://api.hubapi.com/crm/v3/objects"

    def _get_headers(self) -> Dict[str, str]:
        """Get standard authorization headers for HubSpot API"""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

    def test_connection(self) -> bool:
        """Test HubSpot CRM connection with access token"""
        if not self.access_token:
            print("HubSpot connection test failed: No access token configured.")
            return False

        try:
            url = f"{self.base_url}/contacts?limit=1"
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"HubSpot connection test error: {str(e)}")
            return False

    def sync_lead(self, lead: Lead) -> str:
        """
        Sync an approved Lead to HubSpot as a Contact (and Company).
        Returns the created/updated HubSpot Contact ID.
        """
        if not self.access_token:
            raise ValueError("HubSpot Access Token is not configured. Set HUBSPOT_ACCESS_TOKEN in .env")

        company = lead.company
        contact = lead.primary_contact

        # 1. Create or Find Company in HubSpot
        hubspot_company_id = None
        if company:
            try:
                company_payload = {
                    "properties": {
                        "name": company.name,
                        "domain": company.domain or "",
                        "city": company.city or "",
                        "industry": company.industry or "",
                        "numberofemployees": str(company.employee_count or ""),
                        "description": (company.description or "")[:500],
                    }
                }
                comp_res = requests.post(
                    f"{self.base_url}/companies",
                    headers=self._get_headers(),
                    json=company_payload,
                    timeout=10,
                )
                if comp_res.status_code in (200, 201):
                    hubspot_company_id = comp_res.json().get("id")
            except Exception as ce:
                print(f"HubSpot company creation warning: {ce}")

        # 2. Prepare Contact properties
        first_name = contact.first_name if contact else ""
        last_name = contact.last_name if contact else (company.name if company else "Lead")
        email = (contact.email if contact and contact.email else (company.email if company else ""))
        phone = (contact.phone if contact and contact.phone else (company.phone if company else ""))
        job_title = contact.job_title if contact else ""

        contact_properties = {
            "firstname": first_name or "Team",
            "lastname": last_name or "Contact",
            "company": company.name if company else "",
            "website": f"https://{company.domain}" if company and company.domain else "",
            "city": company.city if company else "",
            "lead_source": "ProspectFinder Intelligence",
            "hs_lead_status": "OPEN",
        }

        if email:
            contact_properties["email"] = email
        if phone:
            contact_properties["phone"] = phone
        if job_title:
            contact_properties["jobtitle"] = job_title

        # Add notes / problem overview
        notes = (
            f"Opportunity Score: {getattr(company, 'opportunity_score', lead.score)}/100 | "
            f"Lead Score: {lead.score}/20\n"
            f"Identified Problem: {lead.identified_problem}\n"
            f"Recommended Solution: {lead.recommended_solution}\n"
            f"Outreach Angle: {lead.outreach_angle}"
        )
        contact_properties["message"] = notes[:1000]

        # 3. Create Contact
        contact_payload = {"properties": contact_properties}
        response = requests.post(
            f"{self.base_url}/contacts",
            headers=self._get_headers(),
            json=contact_payload,
            timeout=10,
        )

        if response.status_code in (200, 201):
            contact_data = response.json()
            hubspot_contact_id = contact_data.get("id")
            return str(hubspot_contact_id)
        elif response.status_code == 409:
            # Contact already exists in HubSpot
            res_json = response.json()
            existing_id = res_json.get("message", "").split("ID: ")[-1].strip()
            return existing_id or "existing_contact"
        else:
            raise Exception(f"HubSpot API error ({response.status_code}): {response.text}")
