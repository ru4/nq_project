from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.viewsets import ModelViewSet

from .models import Client, Doctor, Report, User, TestsIssueReport, place_of_issue_CHOICES, marital_status_CHOICES, \
    fittness_CHOICES, positivity_CHOICES, normality_CHOICES, status_CHOICES
from .serializers import ClientSerializer, DoctorSerializer, ReportSerializer, UserSerializer, \
    TestsIssueReportSerializer
from rest_framework import filters, permissions, status

from rest_framework import parsers, renderers
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.compat import coreapi, coreschema
from rest_framework.response import Response
from rest_framework.schemas import ManualSchema
from rest_framework.schemas import coreapi as coreapi_schema
from rest_framework.views import APIView
from django.utils.translation import gettext_lazy as _
from django_countries import countries


class ObtainAuthToken(APIView):
    throttle_classes = ()
    permission_classes = ()
    parser_classes = (parsers.FormParser, parsers.MultiPartParser, parsers.JSONParser,)
    renderer_classes = (renderers.JSONRenderer,)
    serializer_class = AuthTokenSerializer

    if coreapi_schema.is_enabled():
        schema = ManualSchema(
            fields=[
                coreapi.Field(
                    name="username",
                    required=True,
                    location='form',
                    schema=coreschema.String(
                        title="Username",
                        description="Valid username for authentication",
                    ),
                ),
                coreapi.Field(
                    name="password",
                    required=True,
                    location='form',
                    schema=coreschema.String(
                        title="Password",
                        description="Valid password for authentication",
                    ),
                ),
            ],
            encoding="application/json",
        )

    def get_serializer_context(self):
        return {
            'request': self.request,
            'format': self.format_kwarg,
            'view': self
        }

    def get_serializer(self, *args, **kwargs):
        kwargs['context'] = self.get_serializer_context()
        return self.serializer_class(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'user': user.username})


obtain_auth_token = ObtainAuthToken.as_view()


class ClientViewSet(ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'normalized_name', '=passport_no']

    def get_permissions(self):
        if self.action == "create" or self.action == "update":
            """Returns the permission based on the type of action"""
            if self.request.user.role != User.ADMIN:
                raise PermissionDenied({"detail": _("غير مصرح لك!")})

        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DoctorViewSet(ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']

    def get_permissions(self):
        if self.action == "create" or self.action == "update":
            """Returns the permission based on the type of action"""
            if self.request.user.role != User.ADMIN:
                raise PermissionDenied({"detail": _("غير مصرح لك!")})

        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DoctorViewSetForFormList(ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']
    paginator = None  # -- add this

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ReportViewSet(ModelViewSet):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['report_client']
    search_fields = ['=report_uid']
    lookup_field = "report_uid"

    def get_permissions(self):
        if self.action == "create" or self.action == "update":
            """Returns the permission based on the type of action"""
            if self.request.user.role != User.ADMIN:
                raise PermissionDenied({"detail": _("غير مصرح لك!")})

        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class TestsIssueReportViewSet(ModelViewSet):
    queryset = TestsIssueReport.objects.all()
    serializer_class = TestsIssueReportSerializer
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['report']
    search_fields = ['=issue_uid']
    lookup_field = "issue_uid"

    def get_permissions(self):
        if self.action == "create" or self.action == "update":
            """Returns the permission based on the type of action"""
            if self.request.user.role != User.ADMIN:
                raise PermissionDenied({"detail": _("غير مصرح لك!")})

        if self.action == "retrieve":
            pin = self.request.GET.get("pin")
            issue_uid = self.kwargs.get('issue_uid')
            issue = ''
            try:
                issue = TestsIssueReport.objects.filter(issue_uid=issue_uid, random_pin=pin)
            except Exception as e:
                raise ValidationError({"detail": e})

            if issue:
                return [permissions.AllowAny()]
            else:
                raise ValidationError({"detail": _("الكود او رمز التحقق خاطئ!")})

        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class UserViewSet(ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['=username']

    def get_permissions(self):
        if self.action == "create" or self.action == "update":
            """Returns the permission based on the type of action"""
            if self.request.user.role != User.ADMIN:
                raise PermissionDenied({"detail": _("غير مصرح لك!")})

        return [permissions.IsAuthenticated()]


class ChoicesInfo(APIView):
    """
    View to list all users in the system.

    * Requires token authentication.
    * Only admin users are able to access this view.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, format=None):
        """
        Return a list of all users.
        """
        nationality = countries.countries
        place_of_issue = {value: name for value, name in place_of_issue_CHOICES}
        marital_status = {value: name for value, name in marital_status_CHOICES}
        fittness = {value: name for value, name in fittness_CHOICES}
        positivity = {value: name for value, name in positivity_CHOICES}
        normality = {value: name for value, name in normality_CHOICES}
        status = {value: name for value, name in status_CHOICES}

        data = {
            "nationality": nationality,
            "place_of_issue": place_of_issue,
            "marital_status": marital_status,
            "fittness": fittness,
            "positivity": positivity,
            "normality": normality,
            "status": status,
        }

        return Response(data)
