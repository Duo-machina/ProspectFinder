"""
URL configuration for the dashboard app.
Covers the main UI page and every sub-API used by the dashboard JS.
"""
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # ── Main dashboard page ──────────────────────────────────────
    path('', views.DashboardView.as_view(), name='index'),

    # ── Aggregate stats APIs ─────────────────────────────────────
    path('stats/', views.pipeline_stats, name='stats'),

    # ── Per-campaign pipeline status ─────────────────────────────
    path('campaigns/<int:campaign_id>/pipeline/', views.campaign_progress, name='campaign-pipeline'),

    # ── Live data feeds ──────────────────────────────────────────
    path('leads/recent/', views.recent_leads, name='recent-leads'),
    path('search-jobs/', views.search_job_list, name='search-jobs'),
    path('enrichments/', views.enrichment_list, name='enrichments'),
    path('outreach/', views.outreach_list, name='outreach'),

    # ── Lead requalification ─────────────────────────────────────
    path('requalify/', views.requalify_leads, name='requalify-leads'),
]
