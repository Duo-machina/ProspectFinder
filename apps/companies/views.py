from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Company
from .serializers import CompanySerializer


class CompanyViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing companies.
    """
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    filterset_fields = ['industry', 'country', 'website_verified']
    search_fields = ['name', 'legal_name', 'domain', 'description']
    ordering_fields = ['name', 'created_at', 'employee_count']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['post'])
    def research(self, request, pk=None):
        """
        Trigger company research/enrichment.
        This will start the Celery task for company enrichment.
        """
        company = self.get_object()
        
        # Import here to avoid circular imports
        from apps.enrichment.tasks import enrich_company_task
        
        # Trigger the enrichment task
        task = enrich_company_task.delay(company.id)
        
        return Response({
            'message': 'Company research started',
            'company_id': company.id,
            'task_id': task.id
        })
    
    @action(detail=False, methods=['get'])
    def deduplicate(self, request):
        """
        Find potential duplicate companies based on domain similarity.
        """
        from django.db.models import Q
        
        # Simple deduplication based on name similarity
        companies = Company.objects.all()
        potential_duplicates = []
        
        for company in companies:
            similar = Company.objects.filter(
                ~Q(id=company.id),
                name__icontains=company.name.split()[0]  # Simple first word match
            ).exclude(domain=company.domain)
            
            if similar.exists():
                potential_duplicates.append({
                    'company': company.id,
                    'potential_duplicates': list(similar.values_list('id', flat=True))
                })
        
        return Response({'potential_duplicates': potential_duplicates})
