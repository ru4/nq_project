from datetime import datetime, timedelta, date

from actstream import action
from django.contrib.auth.models import update_last_login
from django.db import transaction, IntegrityError
from django.db.models import Exists, OuterRef, Count
from django.db.models.fields import NOT_PROVIDED
from django.db.models.functions import TruncDate
from django.utils.translation import gettext_lazy as _
from django_countries import countries
from django_filters.rest_framework import DjangoFilterBackend
from moderation.constants import MODERATION_STATUS_PENDING
from rest_framework import filters
from rest_framework import parsers, renderers
from rest_framework import status
from rest_framework import views, permissions
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.compat import coreapi, coreschema
from rest_framework.decorators import action as rest_action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.schemas import ManualSchema
from rest_framework.schemas import coreapi as coreapi_schema
from rest_framework.status import HTTP_200_OK
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from . import permissions as app_permissions
from .serializers import *
from .utilis import get_user_totp_device, auto_approve_initial_office_details


class TOTPCreateView(views.APIView):
    """
    Use this endpoint to set up a new TOTP device
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, format=None):
        user = request.user
        device = get_user_totp_device(self, user)
        if not device:
            device = user.totpdevice_set.create(confirmed=False)
        url = device.config_url

        return Response(url, status=status.HTTP_201_CREATED)


class TOTPVerifyView(APIView):
    """
    Api to verify/enable a TOTP device
    """
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request, token, format=None):
        user = request.user
        device = get_user_totp_device(self, user)
        if not device:
            raise ValidationError({"detail": _("This user has not setup two factor authentication")})

        if not device == None and device.verify_token(token):
            if not device.confirmed:
                device.confirmed = True
                device.save()
                # user.is_two_factor_enabled = True
                # user.save()
            token, created = Token.objects.get_or_create(user=user)
            return Response({'token': token.key, 'user': {'username': user.username, 'role': user.role}})

        raise ValidationError({"detail": _("رمز خاطئ")})


class Logout(APIView):
    """
    Api to verify/enable a TOTP device
    """
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        user = request.user
        device = get_user_totp_device(self, user)

        device.confirmed = False
        device.save()
        action.send(user, verb=_('logged out'))

        return Response(dict(detail="logged out!"), status=HTTP_200_OK)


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

        # to inforce otp login
        device = get_user_totp_device(self, user)
        if not device:
            return Response({"detail": _("يجب اضافة جهاز اولا!"),
                             'token': token.key, 'user': user.username, 'is_add_device': 1})
            # raise ValidationError({"detail": _("يجب اضافة جهاز اولا!"), 'add_device': 1})

        device.confirmed = False
        device.save()
        action.send(user, verb=_('logged in'))
        update_last_login(None, user)
        return Response({'token': token.key, 'user': {'username': user.username, 'role': user.role}})


class CustomSearchFilter(filters.SearchFilter):
    def get_search_fields(self, view, request):
        q = request.query_params.get('search')
        if q:
            action.send(request.user, verb=_('searched for %s' % q))

        return super().get_search_fields(view, request)


class ClientViewSet(ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    filter_backends = [CustomSearchFilter]
    search_fields = ['name', 'normalized_name', '=passport_no']

    def list(self, request, *args, **kwargs):
        self.serializer_class = ClientListSerializer
        search_param = request.query_params.get('search', None)

        if search_param:
            try:
                # Try to parse as JSON
                import json
                passport_numbers = json.loads(search_param)
                if isinstance(passport_numbers, list):
                    # It's a list of passport numbers
                    queryset = self.get_queryset_for_passport_list(passport_numbers)

                    if len(passport_numbers) > 15:
                        truncated_passport_numbers = ', '.join(map(str, passport_numbers[:15])) + '...'
                    else:
                        truncated_passport_numbers = ', '.join(map(str, passport_numbers))

                    action.send(request.user, verb=_('multi searched for %s' % truncated_passport_numbers))
                    # action.send(request.user, verb=_('multi searched for %s' % passport_numbers))

                else:
                    # It's a single number or string, use default filtering
                    queryset = self.filter_queryset(self.get_queryset())
            except json.JSONDecodeError:
                # It's not valid JSON, treat as a single search term
                queryset = self.filter_queryset(self.get_queryset())
        else:
            queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def get_queryset_for_passport_list(self, passport_numbers):
        # Create a list to hold all clients (found or not)
        all_clients = []

        for passport_no in passport_numbers:
            client = Client.objects.filter(passport_no=passport_no).first()
            if client:
                all_clients.append(client)
            else:
                # Create a dummy client with "NA" values
                all_clients.append(Client(
                    pk=0,
                    name="",
                    normalized_name="",
                    passport_no=passport_no
                ))

        return all_clients

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()

        # Create an activity stream action
        # action.send(request.user, verb=f'deleted {instance}', )
        # self.perform_destroy(instance)

        return Response(status=status.HTTP_204_NO_CONTENT)

    def perform_destroy(self, instance):
        instance.delete()

    def get_permissions(self):
        if self.action == 'create' or self.action == 'update':
            return [permissions.IsAuthenticated(), app_permissions.IsRECEPTIONIST(), app_permissions.IsOtpVerified()]

        # elif self.action == 'list':
        #     return [permissions.IsAuthenticated(), app_permissions.IsLAB(),
        #             app_permissions.IsRECEPTIONIST(), app_permissions.IsOtpVerified()]

        elif self.action == 'block':
            return [permissions.IsAuthenticated(), app_permissions.IsDOCTOR(), app_permissions.IsOtpVerified()]

        elif self.action == 'unblock':
            return [permissions.IsAuthenticated(), app_permissions.IsAdmin(), app_permissions.IsOtpVerified()]


        else:
            return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified()]

    def perform_create(self, serializer):

        if not self.isblock(serializer):
            raise serializers.ValidationError({
                "name": [
                    _("العميل محظور")
                ]
            })

        elif not self.passport_no_integrity_check(serializer):
            raise serializers.ValidationError({
                "passport_no": [
                    _("already exists!")
                ]
            })
        try:
            with transaction.atomic():
                client = serializer.save(created_by=self.request.user)
                action.send(self.request.user, verb=_('created client'), target=client)
                client.moderated_object.approve(by=self.request.user, reason='Created!')
                return client

        except IntegrityError as e:
            error_message = str(e)
            raise serializers.ValidationError({
                "passport_no": [
                    error_message
                ]
            })

    @rest_action(detail=True, methods=['post'])
    def block(self, request, *args, **kwargs):
        status = request.data.get('status')
        note = request.data.get('note')
        instance = self.get_object()
        instance.status = status
        instance.notes = note
        instance.save()
        instance.moderated_object.approve(by=self.request.user, reason='client blocked!')
        action.send(self.request.user, verb=_('blocked client'), target=instance)

        return Response({"detail": _("تم حظر العميل!")})

    @rest_action(detail=True, methods=['post'])
    def unblock(self, request, *args, **kwargs):
        status = request.data.get('status')
        pk = kwargs.get('pk')
        instance = Client.objects.get(pk=pk)
        instance.status = status
        instance.notes = ''
        instance.save()
        instance.moderated_object.approve(by=self.request.user, reason='client unblocked!')
        action.send(self.request.user, verb=_('unblocked client'), target=instance)

        return Response({"detail": _("تم الغاء حظر العميل!")})

    @rest_action(detail=False, methods=['get'])
    def blocked_clients(self, request):
        queryset = Client.objects.filter(status=0).order_by('-modified')
        queryset = self.filter_queryset(queryset)
        page = self.paginate_queryset(queryset)

        if page is not None:
            # serializer = self.get_serializer(page, many=True)
            serializer = ClientListSerializer(page, many=True)

            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def get_queryset(self):
        queryset = super().get_queryset()
        queryset = self.serializer_class.setup_eager_loading(queryset)

        # queryset = queryset.all()
        return queryset

    def perform_update(self, serializer):
        if not self.passport_no_integrity_check(serializer):
            raise serializers.ValidationError({
                "passport_no": [
                    _("already exists!")
                ]
            })

        try:
            with transaction.atomic():
                prev_status = serializer.instance.moderated_object.status
                instance = serializer.save(modified_by=self.request.user)
                is_office_initial = auto_approve_initial_office_details(instance, self.request.user, prev_status)
                if is_office_initial:
                    action.send(self.request.user, verb=_('add initial office details to client'), target=instance)
                else:
                    action.send(self.request.user, verb=_('updated client'), target=instance)
                return instance
        except IntegrityError as e:
            error_message = str(e)
            raise serializers.ValidationError({
                "passport_no": [
                    error_message
                ]
            })

    def passport_no_integrity_check(self, serializer):
        # Implement your custom integrity check logic here
        # Example: Ensure a certain field is unique
        data = serializer.validated_data
        if data.get('passport_no'):
            clients = Client.objects.filter(passport_no=data['passport_no'])
            if serializer.instance:
                clients = clients.exclude(id=serializer.instance.id)
            if clients.exists():
                return False
        return True

    def isblock(self, serializer):
        data = serializer.validated_data
        if data.get('name'):
            clients = Client.objects.filter(name=data['name'], status=0)
            if clients.exists():
                return False
        if data.get('passport_no'):
            clients = Client.objects.filter(passport_no=data.get('passport_no'), status=0)
            if clients.exists():
                return False

        return True


class ClientHeightViewSet(ModelViewSet):  # sampleViewSet
    queryset = ClientHeight.objects.all()
    serializer_class = ClientHeightSerializer
    filter_backends = [CustomSearchFilter, DjangoFilterBackend]

    search_fields = ['blood_test_uid']
    filterset_fields = ['client']
    lookup_field = "blood_test_uid"

    def get_permissions(self):
        if self.action == 'create' or self.action == 'update':
            return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(),
                    app_permissions.IsLAB()]
        if self.action == 'list':
            return [permissions.IsAuthenticated(), 
                    app_permissions.IsOtpVerified(), app_permissions.IsLABOrDOCTOR()]
        else:
            return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified()]

    def perform_create(self, serializer):
        client = serializer.validated_data['client']
        today = date.today()
        # today = timezone.now().date()
        if ClientHeight.objects.filter(client=client, created__date=today).exists():
            raise ValidationError({"detail": "تم اخذ عينة للعميل بالفعل!"})

        with transaction.atomic():
            instance = serializer.save(created_by=self.request.user)
            action.send(self.request.user, verb=_('took blood sample'), action_object=instance, target=instance.client)
            return instance

    def perform_update(self, serializer):
        with transaction.atomic():
            instance = serializer.save(modified_by=self.request.user)
            action.send(self.request.user, verb=_('updated height'), target=instance)
            return instance


class DoctorViewSetForFormList(ModelViewSet):
    queryset = User.objects.filter(role=5)
    serializer_class = UserSerializer
    filter_backends = [CustomSearchFilter]
    search_fields = ['name']
    paginator = None  # -- add this


class ReportViewSet(ModelViewSet):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    filter_backends = [CustomSearchFilter, DjangoFilterBackend]
    filterset_fields = ['report_client']
    search_fields = ['=report_uid', '=height_blood_client__blood_test_uid']
    lookup_field = "report_uid"

    def get_queryset(self):
        queryset = super().get_queryset()
        queryset = queryset.prefetch_related('reports_issues').all()
        return queryset

    def get_permissions(self):
        return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(), app_permissions.IsDOCTOR()]

    def perform_create(self, serializer):
        with transaction.atomic():
            is_admin = app_permissions.IsAdmin().has_permission(self.request, self)

            # to check if there is already a report with the same blood sample:
            height_blood_sample_uid = serializer.initial_data.get('height_blood_sample_uid')

            if Report.objects.filter(height_blood_client__blood_test_uid=height_blood_sample_uid).exists():
                raise ValidationError({"detail": "يوجد بالفعل فحص لنفس هذه العينة!"})

            # if user.groups.filter(name='doctor').exists():
            serializer.validated_data['report_doctor2'] = self.request.user

            # report_client_dict = {}

            report_client = ClientHeight.objects.get(blood_test_uid=height_blood_sample_uid).client
            height_blood_client = ClientHeight.objects.get(blood_test_uid=height_blood_sample_uid)

            serializer.validated_data['report_client'] = report_client
            serializer.validated_data['height_blood_client'] = height_blood_client

            if not is_admin:
                serializer.validated_data['report_date'] = height_blood_client.created.date()

            test = serializer.save(created_by=self.request.user)
            action.send(self.request.user, verb=_('created test'), action_object=test,
                        target=test.report_client)
            test.moderated_object.approve(by=self.request.user, reason='Created!')
            return test

    def perform_update(self, serializer):
        with transaction.atomic():
            is_admin = app_permissions.IsAdmin().has_permission(self.request, self)
            if not is_admin:
                serializer.validated_data.pop('report_date', None)

            instance = serializer.save(modified_by=self.request.user)
            action.send(self.request.user, verb=_('updated test'), action_object=instance,
                        target=instance.report_client)
            return instance


class TestsIssueReportViewSet(ModelViewSet):
    queryset = TestsIssueReport.objects.all()
    serializer_class = TestsIssueReportSerializer
    filter_backends = [CustomSearchFilter, DjangoFilterBackend]
    filterset_fields = ['report']
    search_fields = ['=issue_uid']
    lookup_field = "issue_uid"

    def get_client_ip(self):
        x_forwarded_for = self.request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            # X-Forwarded-For might contain multiple IP addresses, in case of multiple proxies.
            # The first one is the original client's IP address.
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = self.request.META.get('REMOTE_ADDR')
        return ip

    @rest_action(detail=True, methods=['post'])
    def report_out(self, request, *args, **kwargs):

        pin = request.data.get('pin')
        issue_uid = self.kwargs.get('issue_uid')
        # Do something with pin and auth
        try:
            issue = TestsIssueReport.objects.get(issue_uid=issue_uid, random_pin=pin)
        except Exception as e:
            raise ValidationError({"detail": "الكود او رمز التحقق خاطئ!"})

        ip = self.get_client_ip()
        action.send(issue, verb=_('report was viewed from %s' % ip),
                    target=issue.report.report_client)

        serializer = IssueOutSerializer(issue)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        # do your customization here
        pin = self.request.GET.get("pin")
        issue_uid = self.kwargs.get('issue_uid')

        try:
            issue = TestsIssueReport.objects.get(issue_uid=issue_uid, random_pin=pin)
        except Exception as e:
            raise ValidationError({"detail": "الكود او رمز التحقق خاطئ!"})

        action.send(self.request.user, verb=_('viewed report'), action_object=issue,
                    target=issue.report.report_client)

        serializer = self.get_serializer(issue)
        data = serializer.data
        del data['client_data']['photo']
        return Response(data)

    def get_permissions(self):
        if self.action == 'report_out':
            return [permissions.AllowAny()]
        if self.action == 'create' or self.action == 'update':
            return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(),
                    app_permissions.IsDOCTOR()]
        return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified()]
    
    def check_all_client_details(self, client):
        
        if not client or not all([client.application_no, client.letter_no, client.letter_date, client.office]):
            return False
        if not all([client.photo, client.mobile]):
            return False
        return True

    def check_client_reviews_approved(self, client):
        if client.moderated_object.status == MODERATION_STATUS_PENDING:
            return False
        return True

    def check_report_reviews_approved(self, report):
        if report.moderated_object.status == MODERATION_STATUS_PENDING:
            return False
        return True

    def check_the_clients_internal_note_is_passed(self, client):
        internal_notes_status_1 = InternalNote.objects.filter(client=client, status=1)
        if internal_notes_status_1:
            return False
        return True

    def perform_create(self, serializer):
        # Check if the associated client has all required fields non-empty
        report = serializer.validated_data['report']
        client = report.report_client

        if not self.check_all_client_details(client):
            raise ValidationError({"detail": "يجب اكمال بيانات العميل اولا!"})

        if not self.check_client_reviews_approved(client):
            raise ValidationError({"detail": "يجب مراجعة التعديلات على العميل اولا!"})

        if not self.check_report_reviews_approved(report):
            raise ValidationError({"detail": "يجب مراجعة التعديلات على الفحص اولا!"})

        if not self.check_the_clients_internal_note_is_passed(client):
            raise ValidationError({"detail": "يجب انهاء جميع الملاحظات على العميل اولا!"})

        with transaction.atomic():
            report_client_data = ClientSerializer(client).data

            report = serializer.save(created_by=self.request.user, client_data=report_client_data)
            action.send(self.request.user, verb=_('created report'), action_object=report,
                        target=report.report.report_client)
            return report

    def perform_update(self, serializer):
        with transaction.atomic():
            instance = serializer.save(modified_by=self.request.user)
            action.send(self.request.user, verb=_('updated report'), action_object=instance,
                        target=instance.report.report_client)
            return instance


class ClientActionViewSet(ModelViewSet):
    queryset = Action.objects.all()
    serializer_class = ActionSerializer

    def get_queryset(self):

        queryset = self.queryset
        target_id = self.request.GET.get('id')

        if target_id:
            # ctype = ContentType.objects.get(model="client")
            queryset = queryset.filter(target_object_id=target_id, target_content_type__model='client')

            return queryset
        else:
            raise ValidationError({"detail": _("حدث خطأ في عرض سجلات العميل")})

    def get_permissions(self):
        return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(), app_permissions.IsAdmin()]


class ActionViewSet(ModelViewSet):
    queryset = Action.objects.all()
    serializer_class = ActionSerializer
    filter_backends = [filters.SearchFilter]

    search_fields = ['verb']

    def get_queryset(self):

        queryset = self.queryset
        actor_id = self.request.GET.get('actor')
        from_date = self.request.GET.get('fromDate')
        to_date = self.request.GET.get('toDate')

        if actor_id:
            queryset = queryset.filter(actor_object_id=actor_id, actor_content_type__model='user')
        if from_date:
            queryset = queryset.filter(timestamp__gte=from_date)

        if to_date:
            queryset = queryset.filter(timestamp__lte=to_date)

        return queryset

    def get_permissions(self):
        return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(), app_permissions.IsAdmin()]


class InternalNoteViewSet(ModelViewSet):
    queryset = InternalNote.objects.all()
    serializer_class = InternalNoteSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['client', 'status']
    paginator = None  # -- add this

    def get_permissions(self):
        return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(), ]
        # return [permissions.AllowAny()]

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        new_status = request.data.get('status')

        if new_status == 1:
            action.send(request.user, verb='reactivate task: [%s]' % instance.note, target=instance.client)
        else:
            action.send(request.user, verb='completed task: [%s]' % instance.note, target=instance.client)

        return super().partial_update(request, *args, **kwargs)

    def perform_create(self, serializer):
        instance = serializer.save(created_by=self.request.user)

        action.send(self.request.user, verb='created task: [%s]' % instance.note, target=instance.client)

        return super().perform_create(serializer)


class UserViewSet(ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filter_backends = [CustomSearchFilter]
    search_fields = ['=username']

    def perform_create(self, serializer):
        password = serializer.validated_data.pop('password', None)
        password2 = serializer.validated_data.pop('password2', None)

        if password != password2:
            raise serializers.ValidationError({
                "password": [
                    _("كلمة السر غير متطابقة")
                ]
            })

        with transaction.atomic():
            user = serializer.save()
            user.set_password(password)
            user.save()
            action.send(self.request.user, verb=_('created user'), target=user)

    def perform_update(self, serializer):
        password = serializer.validated_data.pop('password', None)
        password2 = serializer.validated_data.pop('password2', None)

        if password != password2:
            raise serializers.ValidationError({
                "password": [
                    _("كلمة السر غير متطابقة")
                ]
            })

        for (key, value) in serializer.validated_data.items():
            setattr(serializer.instance, key, value)

        if password is not None:
            serializer.instance.set_password(password)

        with transaction.atomic():
            serializer.save()
            action.send(self.request.user, verb=_('updated user'), target=serializer.instance)

    def partial_update(self, request, *args, **kwargs):
        reset2fa = request.data.get("reset2fa")
        instance = self.get_object()
        if reset2fa:
            device = get_user_totp_device(self, instance)
            if device:
                with transaction.atomic():
                    device.delete()
                    action.send(request.user, verb=_('reset two steps auth'), target=instance)

            return Response({"detail": _("تم اعادة ضبط التحقق بخطوتين!")})
        else:
            return super().partial_update(request, *args, **kwargs)

    def get_permissions(self):
        return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(), app_permissions.IsAdmin()] 

class ModeratedObjectViewSet(ModelViewSet):
    queryset = ModeratedObject.objects.filter(status=MODERATION_STATUS_PENDING).exclude(content_type_id__isnull=True)
    serializer_class = ModeratedObjectSerializer
    filter_backends = [filters.OrderingFilter]
    # ordering_fields = ['updated']  # Fields you want to allow ordering on
    ordering = ['updated']

    def partial_update(self, request, *args, **kwargs):
        approve = request.data.get("approve")
        reject = request.data.get("reject")
        instance = self.get_object()
        is_report_client = hasattr(instance.content_object, 'report_client')
        obj_type = str(instance.content_type).split("|")[-1].strip()
        if approve:
            with transaction.atomic():
                instance.approve(by=self.request.user)
                target = instance.content_object.report_client if is_report_client else instance.content_object
                action.send(request.user, verb=_('approved %s' % obj_type), target=target)

        if reject:
            with transaction.atomic():
                instance.reject(by=self.request.user)
                target = instance.content_object.report_client if is_report_client else instance.content_object
                action.send(request.user, verb=_('reject %s' % obj_type), target=target)

        return Response({"detail": _("تم")})

    def get_permissions(self):

        return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(), app_permissions.IsAdmin()]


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


##for dashboard analytics

class ClientReportCountPerDay(APIView):
    def get(self, request):
        # Get the date range for the last 30 days
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=29)

        # Query and aggregate data for clients
        client_count_per_day = Client.objects.filter(created__date__range=[start_date, end_date]) \
            .annotate(date=TruncDate('created')) \
            .values('date') \
            .annotate(count=Count('id'))

        # Query and aggregate data for reports
        report_count_per_day = Report.objects.filter(created__date__range=[start_date, end_date]) \
            .annotate(date=TruncDate('created')) \
            .values('date') \
            .annotate(count=Count('id'))

        # Query and aggregate data for test issue reports
        test_issue_report_count_per_day = TestsIssueReport.objects.filter(created__date__range=[start_date, end_date]) \
            .annotate(date=TruncDate('created')) \
            .values('date') \
            .annotate(count=Count('id'))

        # Prepare dictionaries for client, report, and test issue report data
        client_data = {str(entry['date']): entry['count'] for entry in client_count_per_day}
        report_data = {str(entry['date']): entry['count'] for entry in report_count_per_day}
        test_issue_report_data = {str(entry['date']): entry['count'] for entry in test_issue_report_count_per_day}

        # Generate a list of the last 30 days
        categories = [(start_date + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(30)]
        categories.reverse()
        # Prepare series data
        series = [
            {
                'name': 'العملاء',
                'data': [client_data.get(date, 0) for date in categories]
            },
            {
                'name': 'الفحوصات',
                'data': [report_data.get(date, 0) for date in categories]
            },
            {
                'name': 'التقارير',
                'data': [test_issue_report_data.get(date, 0) for date in categories]
            }
        ]

        # Prepare response data
        response_data = {
            'xaxis': {
                'categories': categories
            },
            'series': series
        }

        return Response(response_data)


class ClientsWithoutClientHeightViewSet(ModelViewSet):
    serializer_class = ClientListSerializer

    def get_queryset(self):
        return Client.objects.filter(status=1).annotate(
            has_height=Exists(ClientHeight.objects.filter(client=OuterRef('pk')))
        ).filter(has_height=False)


class ClientsWithoutTestReport(ModelViewSet):
    serializer_class = ClientListSerializer

    def get_queryset(self):
        return Client.objects.filter(status=1).annotate(
            no_reports=Exists(ClientHeight.objects.filter(has_report=False, client=OuterRef('pk')))
        ).filter(no_reports=True)


class ReportDefaultValues(APIView):
    def get(self, request):
        default_values = {f.name: f.default for f in Report._meta.get_fields() if
                          hasattr(f, 'default') and f.default != NOT_PROVIDED}
        return Response(default_values)



class OfficeViewSet(ModelViewSet):
    queryset = Office.objects.all()
    serializer_class = OfficeSerializer

    filter_backends = (filters.SearchFilter,)
    search_fields = ['name']  # Allow searching by the office name

    @rest_action(detail=True, methods=['post'])
    def change_status(self, request, *args, **kwargs):
        status = request.data.get('status')
        instance = self.get_object()
        instance.status = status
        instance.save()
        if status == 1:
            action.send(self.request.user, verb=_('enabled office'), target=instance)
        else:
            action.send(self.request.user, verb=_('disabled office'), target=instance)

        return Response({"detail": _("تم تغيير حالة المكتب!")})

    @rest_action(detail=False, methods=['get'])
    def active(self, request):
        queryset =  self.queryset.filter(status=1)
        queryset = self.filter_queryset(queryset)
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
        

    def get_permissions(self):
        if self.action == 'update' or self.action == 'create' or self.action == 'list':
             return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(),
                    app_permissions.IsAdmin()]
        
        elif self.action == 'active':
                return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(),
                    app_permissions.IsRECEPTIONIST()]
        
        return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(),
                    app_permissions.IsAdmin()]
    
    def perform_create(self, serializer):
        # Assign the currently authenticated user to the created_by field
        instance= serializer.save(created_by=self.request.user)
        action.send(self.request.user, verb=_('created office'), target=instance)
    def perform_update(self, serializer):
        # Assign the currently authenticated user to the modified_by field
        instance = serializer.save(modified_by=self.request.user)
        action.send(self.request.user, verb=_('updated office'), target=instance)

class AgentViewSet(ModelViewSet):
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer

    @rest_action(detail=True, methods=['post'])
    def change_status(self, request, *args, **kwargs):
        status = request.data.get('status')
        instance = self.get_object()
        instance.status = status
        instance.save()
        if status == 1:
            action.send(self.request.user, verb=_('enabled agent'), target=instance)
        else:
            action.send(self.request.user, verb=_('disabled agent'), target=instance)

        return Response({"detail": _("تم تغيير حالة المندوب!")})

    @rest_action(detail=False, methods=['get'])
    def active(self, request):
        queryset =    self.queryset.filter(status=1)
        queryset = self.filter_queryset(queryset)
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)

            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
        
    
    def get_permissions(self):
        if self.action == 'update' or self.action == 'create' or self.action == 'list':
             return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(),
                    app_permissions.IsAdmin()]
        
        elif self.action == 'active':
                return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(),
                    app_permissions.IsRECEPTIONIST()]
        
        return [permissions.IsAuthenticated(), app_permissions.IsOtpVerified(),
                    app_permissions.IsAdmin()]
    
    def perform_create(self, serializer):
        # Assign the currently authenticated user to the created_by field

        instance = serializer.save(created_by=self.request.user)
        action.send(self.request.user, verb=_('created agent'), target=instance)

    def perform_update(self, serializer):
        # Assign the currently authenticated user to the modified_by field
        instance = serializer.save(modified_by=self.request.user)
        action.send(self.request.user, verb=_('updated agent'), target=instance)

##dashboard
class AllCountsView(APIView):
    def get(self, request):
        counts = {
            'clients': Client.objects.count(),
            'tests': Report.objects.count(),
            'report_issues': TestsIssueReport.objects.count(),
            'blood_samples': ClientHeight.objects.count(),
        }
        return Response(counts)


class Upgrade(APIView):
    def get(self, request):
        # reports = Report.objects.filter(client_data__isnull=True)
        # for report in reports:
        #     client = report.report_client
        #     report.client_data = ClientSerializer(client).data
        #     if not report.b_sugar:
        #         report.b_sugar = "97"
        #
        #     report_prev_status = report.moderated_object.status
        #     report.save()
        #     if report_prev_status != MODERATION_STATUS_PENDING:
        #         report.moderated_object.approve(by=report.created_by,
        #                                         reason='Added initial office details!')

        return Response("ok")


class PlaceOfIssueChoicesView(APIView):
    def get(self, request):
        choices = [
            {'value': value, 'label': str(_(label))}
            for value, label in place_of_issue_CHOICES
        ]
        return Response(choices, status=status.HTTP_200_OK)
