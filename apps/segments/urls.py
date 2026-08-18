from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TargetSegmentViewSet

router = DefaultRouter()
router.register(r'segments', TargetSegmentViewSet, basename='segment')

urlpatterns = [
    path('', include(router.urls)),
]