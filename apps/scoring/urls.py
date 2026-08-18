from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LeadViewSet, LeadFeedbackViewSet

router = DefaultRouter()
router.register(r'', LeadViewSet, basename='lead')
router.register(r'feedback', LeadFeedbackViewSet, basename='lead-feedback')

urlpatterns = [
    path('', include(router.urls)),
]
