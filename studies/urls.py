"""
URL configuration for studies app
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StudyViewSet, ParticipantViewSet, ReportViewSet

router = DefaultRouter()
router.register(r'studies', StudyViewSet, basename='study')
router.register(r'participants', ParticipantViewSet, basename='participant')
router.register(r'reports', ReportViewSet, basename='report')

urlpatterns = [
    path('', include(router.urls)),
]

