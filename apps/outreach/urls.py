from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OutreachDraftViewSet, OutreachSequenceViewSet, OutreachActivityViewSet

router = DefaultRouter()
router.register(r'drafts', OutreachDraftViewSet, basename='outreach-draft')
router.register(r'sequences', OutreachSequenceViewSet, basename='outreach-sequence')
router.register(r'activities', OutreachActivityViewSet, basename='outreach-activity')

urlpatterns = [
    path('', include(router.urls)),
]
