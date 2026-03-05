from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProfileViewSet, JobPostingViewSet, ApplicationViewSet, CompanyViewSet, NotificationViewSet, ComplaintViewSet

router = DefaultRouter()
router.register(r'profiles', ProfileViewSet, basename='profile')
router.register(r'companies', CompanyViewSet, basename='company')
router.register(r'jobs', JobPostingViewSet)
router.register(r'applications', ApplicationViewSet, basename='application')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'complaints', ComplaintViewSet, basename='complaint')

urlpatterns = [
    path('', include(router.urls)),
]
