from django.urls import path, re_path
from rest_framework.routers import DefaultRouter
from .serializers_views import *

router = DefaultRouter()
router.register(r"doctor-list", DoctorViewSetForFormList, basename="doctor-list")
router.register(r"sample", ClientHeightViewSet, basename="sample")
# router.register(r'doctor', DoctorViewSet, basename='doctor')
router.register(r"client", ClientViewSet, basename="client")
router.register(r"client-logs", ClientActionViewSet, basename="client-logs")

router.register(r"report", ReportViewSet, basename="report")
router.register(r"report-issue", TestsIssueReportViewSet, basename="report-issue")
router.register(r"user", UserViewSet, basename="user")
router.register(r"activity", ActionViewSet, basename="activity")


router.register(r"internal-note", InternalNoteViewSet, basename="internal-note")

router.register(r"office", OfficeViewSet, basename="office")
router.register(r"agent", AgentViewSet, basename="agent")
router.register(r"occupation", OccupationViewSet, basename="occupation")

router.register(r"moderations", ModerationViewSet, basename="moderation")

# Models urls
urlpatterns = [
    path(
        "client-by/",
        ClientByOfficeAgentViewSet.as_view({"get": "list"}, name="client-by"),
        name="client-by",
    ),
    path(
        "place-of-issue-choices/",
        PlaceOfIssueChoicesView.as_view(),
        name="place-of-issue-choices",
    ),
    path("report-default-values/", ReportDefaultValues.as_view()),
    path("count-per-day/", ClientReportCountPerDay.as_view(), name="count-per-day"),
    path("choices/", ChoicesInfo.as_view(), name="choices"),
    path(
        "users/change-password/", ChangePasswordView.as_view(), name="change-password"
    ),
]


# Dashboard urls
urlpatterns += [
    path("all-counts/", AllCountsView.as_view(), name="all-counts"),
    path(
        "client-without-bloodtest/",
        ClientsWithoutClientHeightViewSet.as_view(),
        name="client-without-bloodtest",
    ),
    path(
        "client-without-testreport/",
        ClientsWithoutTestReport.as_view(),
        name="client-without-testreport",
    ),
    path("all-counts/", AllCountsView.as_view(), name="all-counts"),
    path("extra-counts/", ExtraCountsView.as_view(), name="extra-counts"),
    path("active-notes/", ActiveNotesView.as_view(), name="active-notes"),
    path("top-offices/", TopOfficesView.as_view(), name="top-offices"),
    path("reports-by-office/", ReportsByOfficeView.as_view(), name="reports-by-office"),
    path("blood-test-stats/", BloodTestStatsView.as_view(), name="blood-test-stats"),
    path(
        "clients-by-place/",
        ClientsByPlaceOfIssueView.as_view(),
        name="clients-by-place",
    ),
    path("top-occupations/", TopOccupationsView.as_view(), name="top-occupations"),
]

# Auth urls
urlpatterns += [
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/totp/verify/", TOTPVerifyView.as_view(), name="totp-verify"),
    path("auth/totp/setup/", TOTPSetupView.as_view(), name="totp-setup"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("auth/token/refresh/", SafeTokenRefreshView.as_view(), name="token-refresh"),
]

urlpatterns += router.urls
