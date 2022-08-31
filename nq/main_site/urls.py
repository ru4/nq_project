from django.urls import path, re_path
from rest_framework.routers import DefaultRouter

from .serializers_views import *

router = DefaultRouter()
router.register(r'doctor-list', DoctorViewSetForFormList, basename='doctor-list')
router.register(r'doctor', DoctorViewSet, basename='doctor')
router.register(r'client', ClientViewSet, basename='client')
router.register(r'report', ReportViewSet, basename='report')
router.register(r'report-issue', TestsIssueReportViewSet, basename='report-issue')
router.register(r'user', UserViewSet, basename='user')

urlpatterns = [
    path('choices/', ChoicesInfo.as_view(), name='choices')
]

urlpatterns += router.urls
