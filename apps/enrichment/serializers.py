from rest_framework import serializers
from .models import WebsiteEnrichment, CompanyData


class WebsiteEnrichmentSerializer(serializers.ModelSerializer):
    """
    Serializer for WebsiteEnrichment model.
    """
    company_name = serializers.SerializerMethodField()
    
    class Meta:
        model = WebsiteEnrichment
        fields = [
            'id', 'company', 'company_name', 'url', 'status', 'pages_crawled',
            'pages_analyzed', 'homepage_content', 'about_content', 'services_content',
            'careers_content', 'contact_content', 'error_message', 'started_at',
            'completed_at', 'duration_seconds', 'created_at'
        ]
        read_only_fields = ['created_at', 'started_at', 'completed_at', 'duration_seconds']
    
    def get_company_name(self, obj):
        return obj.company.name


class CompanyDataSerializer(serializers.ModelSerializer):
    """
    Serializer for CompanyData model.
    """
    company_name = serializers.SerializerMethodField()
    
    class Meta:
        model = CompanyData
        fields = [
            'id', 'company', 'company_name', 'business_description', 'services_offered',
            'products_offered', 'team_size_estimate', 'key_personnel', 'technologies_used',
            'technology_stack', 'has_careers_page', 'open_positions', 'has_blog',
            'has_news_section', 'contact_methods', 'last_analyzed_at'
        ]
        read_only_fields = ['last_analyzed_at']
    
    def get_company_name(self, obj):
        return obj.company.name
