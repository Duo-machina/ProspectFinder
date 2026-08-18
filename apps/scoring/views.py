from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Lead, LeadFeedback
from .serializers import LeadSerializer, LeadFeedbackSerializer
from django.conf import settings
from services.integrations.hubspot_service import HubSpotService
from services.integrations.zoho_service import ZohoService


class LeadViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing leads.
    """
    queryset = Lead.objects.select_related('company', 'campaign', 'primary_contact').all()
    serializer_class = LeadSerializer
    filterset_fields = ['campaign', 'company', 'status', 'recommended_solution']
    search_fields = ['company__name', 'identified_problem', 'recommended_solution']
    ordering_fields = ['score', 'created_at']
    ordering = ['-score', '-created_at']
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve lead for Zoho sync"""
        lead = self.get_object()
        if lead.status != 'qualified':
            return Response({'error': 'Only qualified leads can be approved'}, status=status.HTTP_400_BAD_REQUEST)
        if not (
            lead.company.email or lead.company.phone
            or (lead.primary_contact and (
                lead.primary_contact.email or lead.primary_contact.phone or lead.primary_contact.linkedin_url
            ))
        ):
            return Response(
                {'error': 'A public company/decision-maker email, phone or LinkedIn route is required before approval'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        lead.approve()
        return Response({'message': 'Lead approved', 'status': lead.status})
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject lead"""
        lead = self.get_object()
        reason = request.data.get('reason', '')
        lead.reject(reason)
        return Response({'message': 'Lead rejected', 'status': lead.status})
    
    @action(detail=True, methods=['post'])
    def sync_zoho(self, request, pk=None):
        """Sync lead to Zoho CRM"""
        lead = self.get_object()
        
        if lead.status not in ('approved', 'qualified'):
            return Response(
                {'error': 'Only approved or qualified leads can be synced to CRM'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from services.integrations.zoho_service import ZohoService
        
        try:
            zoho_service = ZohoService()
            zoho_lead_id = zoho_service.create_lead(lead)
            lead.sync_to_zoho(zoho_lead_id)
            
            return Response({
                'message': 'Lead synced to Zoho successfully',
                'zoho_lead_id': zoho_lead_id,
                'crm': 'zoho'
            })
        except Exception as e:
            return Response(
                {'error': f'Failed to sync to Zoho: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['post'])
    def sync_hubspot(self, request, pk=None):
        """Sync lead to HubSpot CRM"""
        lead = self.get_object()
        
        if lead.status not in ('approved', 'qualified'):
            return Response(
                {'error': 'Only approved or qualified leads can be synced to CRM'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from services.integrations.hubspot_service import HubSpotService
        
        try:
            hubspot_service = HubSpotService()
            hubspot_contact_id = hubspot_service.sync_lead(lead)
            lead.sync_to_hubspot(hubspot_contact_id)
            
            return Response({
                'message': 'Lead synced to HubSpot successfully',
                'hubspot_contact_id': hubspot_contact_id,
                'crm': 'hubspot'
            })
        except Exception as e:
            return Response(
                {'error': f'Failed to sync to HubSpot: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['post'])
    def sync_crm(self, request, pk=None):
        """Sync lead to chosen CRM (provider: 'zoho' or 'hubspot')"""
        crm_provider = request.data.get('provider') or getattr(settings, 'CRM_PROVIDER', 'hubspot').lower()
        if crm_provider == 'zoho':
            return self.sync_zoho(request, pk)
        else:
            return self.sync_hubspot(request, pk)
    
    @action(detail=False, methods=['get'])
    def high_quality(self, request):
        """Get high-quality leads (score >= 15)"""
        min_score = request.query_params.get('min_score', 15)
        leads = self.queryset.filter(score__gte=min_score, status='qualified')
        serializer = self.get_serializer(leads, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_campaign(self, request):
        """Get leads by campaign"""
        campaign_id = request.query_params.get('campaign_id')
        if not campaign_id:
            return Response({'error': 'campaign_id parameter is required'}, status=400)
        
        leads = self.queryset.filter(campaign_id=campaign_id)
        serializer = self.get_serializer(leads, many=True)
        return Response(serializer.data)


class LeadFeedbackViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing lead feedback.
    """
    queryset = LeadFeedback.objects.select_related('lead').all()
    serializer_class = LeadFeedbackSerializer
    filterset_fields = ['outcome', 'lead']
    search_fields = ['lead__company__name', 'reasons']
    ordering = ['-created_at']
