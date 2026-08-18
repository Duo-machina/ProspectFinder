"""
API URL configuration for prospect_intelligence_engine project.
"""
from django.urls import path, include

urlpatterns = [
    path('segments/', include('apps.segments.urls')),
    path('campaigns/', include('apps.campaigns.urls')),
    path('companies/', include('apps.companies.urls')),
    path('contacts/', include('apps.contacts.urls')),
    path('leads/', include('apps.scoring.urls')),  # Leads are managed by scoring app
    path('discovery/', include('apps.discovery.urls')),
    path('signals/', include('apps.signals.urls')),
    path('outreach/', include('apps.outreach.urls')),
    path('integrations/zoho/', include('apps.integrations.zoho.urls')),
]
