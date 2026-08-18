from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Campaign
from .serializers import CampaignSerializer

class CampaignViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing campaigns.
    """
    queryset = Campaign.objects.all()
    serializer_class = CampaignSerializer
    filterset_fields = ['status', 'industry', 'segment']
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'name']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        """
        Improve weak campaigns using segment + industry profiles.
        Segment profile is the primary source; industry profile fills remaining gaps.
        """
        from services.industry_profiles import get_industry_profile

        data = serializer.validated_data
        industry = data.get('industry')
        segment = data.get('segment')

        # --- Merge segment defaults (primary) ---
        if segment:
            if not data.get('search_terms'):
                data['search_terms'] = list(segment.search_queries or [])

            existing = data.get('pain_points', [])
            defaults = list(segment.pain_points or [])
            data['pain_points'] = list(set(existing + defaults))

            if not data.get('buying_signals'):
                data['buying_signals'] = list(segment.buying_signals or [])

            if not data.get('target_roles'):
                buyers = (segment.buyers or {}).get('primary', [])
                data['target_roles'] = list(buyers)

            existing = data.get('solutions', [])
            defaults = list(segment.primary_offers or [])
            data['solutions'] = list(set(existing + defaults))

        # --- Merge industry defaults (fills gaps where segment didn't) ---
        if industry:
            profile = get_industry_profile(industry)

            if not data.get('search_terms'):
                data['search_terms'] = profile.get('search_terms', [])

            if not data.get('pain_points') or len(data.get('pain_points', [])) < 3:
                existing = data.get('pain_points', [])
                defaults = profile.get('pain_points', [])
                data['pain_points'] = list(set(existing + defaults))

            if not data.get('buying_signals'):
                data['buying_signals'] = profile.get('signals', [])

            if not data.get('solutions') or len(data.get('solutions', [])) < 2:
                existing = data.get('solutions', [])
                defaults = profile.get('solutions', [])
                data['solutions'] = list(set(existing + defaults))

        serializer.save(**data)

    @action(detail=True, methods=['post'])
    def run(self, request, pk=None):
        """
        Trigger campaign execution.
        This will start the Celery task chain for lead discovery.
        Allows re-running campaigns from any state.
        """
        campaign = self.get_object()

        # Prevent concurrent duplicate runs
        if campaign.status == 'running':
            return Response(
                {'error': 'Campaign is already running. Wait for it to complete or pause it first.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Import here to avoid circular imports
        from apps.discovery.tasks import discover_campaign_task
        from apps.scoring.tasks import requalify_campaign_leads_task

        # Reset campaign state for re-run
        campaign.reset_for_rerun()

        # Trigger the discovery task
        task = discover_campaign_task.delay(campaign.id)
        requalify_campaign_leads_task.delay(campaign.id)

        return Response({
            'message': 'Campaign started successfully',
            'campaign_id': campaign.id,
            'task_id': task.id
        })

    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        """Pause a running campaign"""
        campaign = self.get_object()
        if campaign.status == 'running':
            campaign.status = 'paused'
            campaign.save()
            return Response({'message': 'Campaign paused'})
        return Response(
            {'error': 'Only running campaigns can be paused'},
            status=status.HTTP_400_BAD_REQUEST
        )