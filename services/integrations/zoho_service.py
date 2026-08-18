"""
Zoho CRM integration service for lead synchronization.
"""
import os
import requests
from typing import Dict, Optional
from django.conf import settings
from apps.integrations.zoho.models import ZohoIntegration, ZohoSyncLog
from apps.scoring.models import Lead


class ZohoService:
    """Service for interacting with Zoho CRM API"""
    
    def __init__(self):
        self.integration = self._get_integration()
        self.base_url = f"{self.integration.api_domain}/crm/v2"
    
    def _get_integration(self) -> ZohoIntegration:
        """Get or create Zoho integration"""
        integration, created = ZohoIntegration.objects.get_or_create(
            id=1,
            defaults={
                'client_id': os.environ.get('ZOHO_CLIENT_ID', ''),
                'client_secret': os.environ.get('ZOHO_CLIENT_SECRET', ''),
                'refresh_token': os.environ.get('ZOHO_REFRESH_TOKEN', ''),
                'api_domain': os.environ.get('ZOHO_API_DOMAIN', 'https://www.zohoapis.com')
            }
        )
        
        # Update with environment variables if they exist
        if not created:
            integration.client_id = os.environ.get('ZOHO_CLIENT_ID', integration.client_id)
            integration.client_secret = os.environ.get('ZOHO_CLIENT_SECRET', integration.client_secret)
            integration.refresh_token = os.environ.get('ZOHO_REFRESH_TOKEN', integration.refresh_token)
            integration.save()
        
        return integration
    
    def test_connection(self) -> bool:
        """Test Zoho CRM connection"""
        try:
            self._ensure_valid_token()
            # Use the Leads module endpoint (covered by ZohoCRM.modules.all scope)
            # rather than /users which requires the ZohoCRM.users.READ scope
            response = requests.get(
                f"{self.base_url}/Leads?per_page=1",
                headers=self._get_auth_headers()
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Zoho connection test failed: {str(e)}")
            return False
    
    def refresh_access_token(self):
        """Refresh Zoho access token using refresh token"""
        try:
            # OAuth token endpoint is on the accounts domain, not the API domain
            accounts_domain = self.integration.api_domain.replace('www.zohoapis', 'accounts.zoho')
            url = f"{accounts_domain}/oauth/v2/token"
            
            data = {
                'refresh_token': self.integration.refresh_token,
                'client_id': self.integration.client_id,
                'client_secret': self.integration.client_secret,
                'grant_type': 'refresh_token'
            }
            
            response = requests.post(url, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            
            # Update integration with new token
            from django.utils import timezone
            from datetime import timedelta
            
            self.integration.access_token = token_data['access_token']
            self.integration.token_expiry = timezone.now() + timedelta(seconds=token_data['expires_in'])
            self.integration.status = 'active'
            self.integration.last_error = ''
            self.integration.save()
            
            print("Zoho token refreshed successfully")
            
        except Exception as e:
            self.integration.status = 'error'
            self.integration.last_error = str(e)
            self.integration.save()
            raise Exception(f"Failed to refresh Zoho token: {str(e)}")
    
    def _ensure_valid_token(self):
        """Ensure we have a valid access token"""
        if not self.integration.is_token_valid():
            self.refresh_access_token()
    
    def _get_auth_headers(self) -> Dict:
        """Get authorization headers"""
        return {
            'Authorization': f'Zoho-oauthtoken {self.integration.access_token}',
            'Content-Type': 'application/json'
        }
    
    def create_lead(self, lead: Lead) -> str:
        """Create a lead in Zoho CRM"""
        try:
            self._ensure_valid_token()
            
            # Create sync log
            sync_log = ZohoSyncLog.objects.create(
                entity_type='lead',
                entity_id=str(lead.id),
                direction='to_zoho',
                status='pending'
            )
            sync_log.mark_started()
            
            # Prepare lead data
            lead_data = self._prepare_lead_data(lead)
            
            # Make API request
            response = requests.post(
                f"{self.base_url}/Leads",
                headers=self._get_auth_headers(),
                json={'data': [lead_data]}
            )
            
            response.raise_for_status()
            response_data = response.json()
            
            # Extract Zoho lead ID
            zoho_lead_id = response_data['data'][0]['details']['id']
            
            # Mark sync as successful
            sync_log.mark_success(zoho_lead_id, response_data)
            
            # Update integration sync time
            from django.utils import timezone
            self.integration.last_sync_at = timezone.now()
            self.integration.save()
            
            return zoho_lead_id
            
        except Exception as e:
            if sync_log:
                sync_log.mark_error(str(e))
            raise Exception(f"Failed to create lead in Zoho: {str(e)}")
    
    def _prepare_lead_data(self, lead: Lead) -> Dict:
        """Prepare lead data for Zoho CRM"""
        company = lead.company
        contact = lead.primary_contact
        
        data = {
            'Company': company.name,
            'Industry': company.industry,
            'Website': f"https://{company.domain}" if company.domain else '',
            'City': company.city,
            'Description': lead.identified_problem,
            'Lead_Source': 'ProspectFinder Intelligence',
            'Product_Interest': lead.recommended_solution,
        }
        
        # Add contact information if available
        if contact:
            data['First_Name'] = contact.first_name
            data['Last_Name'] = contact.last_name
            data['Email'] = contact.email
            data['Phone'] = contact.phone
            data['Designation'] = contact.job_title
        elif company.email:
            # A company inbox is still a legitimate outreach route; do not send an
            # empty-contact record to Zoho.
            data['Last_Name'] = 'Team'
            data['Email'] = company.email
            data['Phone'] = company.phone
        
        # Add custom fields for intelligence scoring data
        data['Opportunity_Score'] = getattr(company, 'opportunity_score', lead.score)
        data['Lead_Score'] = lead.score
        data['Problem_Fit'] = lead.problem_fit
        data['Company_Fit'] = lead.company_fit
        data['Timing_Fit'] = lead.timing_fit
        data['Buying_Signal'] = self._get_primary_signal(company)
        data['Identified_Problem'] = lead.identified_problem
        data['Recommended_Solution'] = lead.recommended_solution
        data['Lead_Engine_ID'] = str(lead.id)
        
        return data
    
    def _get_primary_signal(self, company) -> str:
        """Get primary buying signal for company"""
        from apps.signals.models import Evidence
        
        recent_evidence = company.evidence.filter(
            confidence__gte=0.7
        ).order_by('-discovered_at').first()
        
        if recent_evidence:
            return recent_evidence.evidence_type
        
        return ''
    
    def update_lead(self, lead: Lead, zoho_lead_id: str):
        """Update existing lead in Zoho CRM"""
        try:
            self._ensure_valid_token()
            
            sync_log = ZohoSyncLog.objects.create(
                entity_type='lead',
                entity_id=str(lead.id),
                zoho_entity_id=zoho_lead_id,
                direction='to_zoho',
                status='pending'
            )
            sync_log.mark_started()
            
            lead_data = self._prepare_lead_data(lead)
            
            response = requests.put(
                f"{self.base_url}/Leads/{zoho_lead_id}",
                headers=self._get_auth_headers(),
                json={'data': [lead_data]}
            )
            
            response.raise_for_status()
            
            sync_log.mark_success(zoho_lead_id, response.json())
            
        except Exception as e:
            if sync_log:
                sync_log.mark_error(str(e))
            raise Exception(f"Failed to update lead in Zoho: {str(e)}")
    
    def find_lead_by_company(self, company_name: str) -> Optional[str]:
        """Find existing lead in Zoho by company name"""
        try:
            self._ensure_valid_token()
            
            response = requests.get(
                f"{self.base_url}/Leads/search",
                headers=self._get_auth_headers(),
                params={'criteria': f'(Company:equals:{company_name})'}
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('data'):
                    return data['data'][0]['id']
            
            return None
            
        except Exception as e:
            print(f"Error finding lead in Zoho: {str(e)}")
            return None
