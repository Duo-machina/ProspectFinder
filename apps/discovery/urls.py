from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SearchJobViewSet, SearchResultViewSet

router = DefaultRouter()
router.register(r'jobs', SearchJobViewSet, basename='search-job')
router.register(r'results', SearchResultViewSet, basename='search-result')

urlpatterns = [
    path('', include(router.urls)),
]
