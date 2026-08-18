from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import ZohoIntegration, ZohoSyncLog
from .serializers import ZohoIntegrationSerializer, ZohoSyncLogSerializer


class ZohoIntegrationViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing Zoho integration.
    """
    queryset = ZohoIntegration.objects.all()
    serializer_class = ZohoIntegrationSerializer
    filterset_fields = ['status']
    ordering = ['-created_at']
    
    @action(detail=False, methods=['post'])
    def test_connection(self, request):
        """Test Zoho CRM connection"""
        try:
            from services.integrations.zoho_service import ZohoService
            service = ZohoService()
            is_valid = service.test_connection()
            
            if is_valid:
                return Response({'status': 'success', 'message': 'Connection successful'})
            else:
                return Response(
                    {'status': 'error', 'message': 'Connection failed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Exception as e:
            return Response(
                {'status': 'error', 'message': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def refresh_token(self, request):
        """Refresh Zoho access token"""
        try:
            from services.integrations.zoho_service import ZohoService
            service = ZohoService()
            service.refresh_access_token()
            
            return Response({'status': 'success', 'message': 'Token refreshed successfully'})
        except Exception as e:
            return Response(
                {'status': 'error', 'message': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ZohoSyncLogViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing Zoho sync logs.
    """
    queryset = ZohoSyncLog.objects.all()
    serializer_class = ZohoSyncLogSerializer
    filterset_fields = ['entity_type', 'direction', 'status']
    search_fields = ['entity_id', 'zoho_entity_id']
    ordering_fields = ['created_at', 'started_at']
    ordering = ['-created_at']
