from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Contact
from .serializers import ContactSerializer


class ContactViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing contacts.
    """
    queryset = Contact.objects.select_related('company').all()
    serializer_class = ContactSerializer
    filterset_fields = ['company', 'is_decision_maker', 'verified', 'source']
    search_fields = ['first_name', 'last_name', 'email', 'job_title']
    ordering_fields = ['created_at', 'last_name']
    ordering = ['-created_at']
    
    @action(detail=False, methods=['get'])
    def decision_makers(self, request):
        """
        Get all decision-maker contacts.
        """
        decision_makers = self.queryset.filter(is_decision_maker=True)
        serializer = self.get_serializer(decision_makers, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_role(self, request):
        """
        Get contacts by job title pattern.
        """
        role_pattern = request.query_params.get('role', '')
        if not role_pattern:
            return Response({'error': 'role parameter is required'}, status=400)
        
        contacts = self.queryset.filter(job_title__icontains=role_pattern)
        serializer = self.get_serializer(contacts, many=True)
        return Response(serializer.data)
