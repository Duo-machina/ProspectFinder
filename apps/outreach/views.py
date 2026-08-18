from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import OutreachDraft, OutreachSequence, OutreachActivity
from .serializers import OutreachDraftSerializer, OutreachSequenceSerializer, OutreachActivitySerializer


class OutreachDraftViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing outreach drafts.
    """
    queryset = OutreachDraft.objects.select_related('lead').all()
    serializer_class = OutreachDraftSerializer
    filterset_fields = ['lead', 'status', 'channel']
    search_fields = ['lead__company__name', 'subject', 'body']
    ordering_fields = ['created_at', 'sent_at']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve outreach draft"""
        draft = self.get_object()
        draft.approve()
        return Response({'message': 'Draft approved', 'status': draft.status})
    
    @action(detail=True, methods=['post'])
    def mark_sent(self, request, pk=None):
        """Mark draft as sent"""
        draft = self.get_object()
        sent_by = request.data.get('sent_by', request.user.username if request.user.is_authenticated else 'system')
        draft.mark_sent(sent_by)
        return Response({'message': 'Draft marked as sent', 'status': draft.status})
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        """Generate outreach draft for a lead using AI"""
        lead_id = request.data.get('lead_id')
        channel = request.data.get('channel', 'email')
        
        if not lead_id:
            return Response({'error': 'lead_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from apps.scoring.models import Lead
            lead = Lead.objects.get(id=lead_id)
            
            # Import AI outreach generation service
            from services.outreach_generator import OutreachGenerator
            
            generator = OutreachGenerator()
            draft_data = generator.generate_outreach(lead, channel)
            
            # Create draft
            draft = OutreachDraft.objects.create(
                lead=lead,
                subject=draft_data.get('subject', ''),
                body=draft_data.get('body', ''),
                channel=channel,
                ai_generated=True,
                ai_model_used=draft_data.get('model', 'unknown')
            )
            
            serializer = self.get_serializer(draft)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Lead.DoesNotExist:
            return Response({'error': 'Lead not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class OutreachSequenceViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing outreach sequences.
    """
    queryset = OutreachSequence.objects.all()
    serializer_class = OutreachSequenceSerializer
    filterset_fields = ['active']
    search_fields = ['name', 'description']
    ordering = ['-created_at']


class OutreachActivityViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing outreach activities.
    """
    queryset = OutreachActivity.objects.select_related('lead').all()
    serializer_class = OutreachActivitySerializer
    filterset_fields = ['lead', 'activity_type', 'channel', 'responded']
    search_fields = ['lead__company__name', 'description']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
