from datetime import date, datetime, timedelta

from actstream import action
from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.files.storage import default_storage
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.db import IntegrityError, transaction
from django.db.models import Count, Exists, Max, OuterRef, Q
from django.db.models.fields import NOT_PROVIDED
from django.db.models.functions import TruncDate
from django.utils.translation import activate
from django.utils.translation import gettext_lazy as _
from django_filters.rest_framework import DjangoFilterBackend
from django_otp.plugins.otp_totp.models import TOTPDevice
from rest_framework import filters, permissions, status
from rest_framework.decorators import action as rest_action
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from . import permissions as app_permissions
from .email import send_login_notification
from .serializers import *
from .utilis import get_client_ip, get_user_totp_device

##############################################
############AUTH##############################
##############################################


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    refresh["username"] = user.username
    refresh["role"] = user.role
    refresh["must_change_password"] = user.must_change_password
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": {
            "username": user.username,
            "role": user.role,
            "must_change_password": user.must_change_password,
        },
    }


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        user = authenticate(username=username, password=password)

        if not user:
            return Response(
                {"detail": _("اسم المستخدم أو كلمة المرور غير صحيحة")},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not user.is_active:
            return Response(
                {"detail": _("الحساب غير نشط")}, status=status.HTTP_400_BAD_REQUEST
            )

        device = TOTPDevice.objects.filter(user=user, confirmed=True).first()

        # no device yet — need to set up TOTP
        if not device:
            refresh = RefreshToken.for_user(user)
            refresh["totp_verified"] = False
            refresh["setup_required"] = True
            action.send(
                user,
                verb=_("logged in"),
                useragent=request.META.get("HTTP_USER_AGENT", "Unknown"),
                userip=get_client_ip(request),
            )
            return Response(
                {
                    "totp_required": True,
                    "setup_required": True,
                    "pre_auth_token": str(refresh.access_token),
                }
            )

        # has device — needs TOTP verification
        refresh = RefreshToken.for_user(user)
        refresh["totp_verified"] = False
        refresh["setup_required"] = False

        # send_login_notification(user, request, refresh, _("توكن جديد"))

        action.send(
            user,
            verb=_("logged in"),
            useragent=request.META.get("HTTP_USER_AGENT", "Unknown"),
            userip=get_client_ip(request),
        )

        return Response(
            {
                "totp_required": True,
                "setup_required": False,
                "pre_auth_token": str(refresh.access_token),
            }
        )


class TOTPVerifyView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        pre_auth_token = request.data.get("pre_auth_token")
        totp_code = request.data.get("totp_code")

        try:
            token = AccessToken(pre_auth_token)
            if token.get("totp_verified") is not False:
                raise ValueError("Invalid token type")
            if token.get("setup_required") is not False:
                raise ValueError("Setup token cannot be used for verify")
            user_id = token["user_id"]
        except (TokenError, ValueError, Exception):
            return Response(
                {"detail": _("رمز المصادقة غير صالح أو منتهي الصلاحية")},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.get(id=user_id)
        device = TOTPDevice.objects.filter(user=user, confirmed=True).first()

        if not device or not device.verify_token(totp_code):
            return Response(
                {"detail": _("رمز OTP غير صحيح")}, status=status.HTTP_400_BAD_REQUEST
            )

        update_last_login(None, user)
        return Response(get_tokens_for_user(user))


class TOTPSetupView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        """Get QR code for TOTP setup using pre_auth_token."""
        pre_auth_token = request.query_params.get("pre_auth_token")

        try:
            token = AccessToken(pre_auth_token)
            if not token.get("setup_required"):
                raise ValueError("Invalid token type")
            user_id = token["user_id"]
        except Exception:
            return Response(
                {"detail": _("رمز المصادقة غير صالح")},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.get(id=user_id)
        TOTPDevice.objects.filter(user=user, confirmed=False).delete()
        device = TOTPDevice.objects.create(user=user, name="default", confirmed=False)

        return Response({"config_url": device.config_url})

    def post(self, request):
        """Confirm TOTP setup and return full tokens."""
        pre_auth_token = request.data.get("pre_auth_token")
        totp_code = request.data.get("totp_code")

        try:
            token = AccessToken(pre_auth_token)
            if not token.get("setup_required"):
                raise ValueError("Invalid token type")
            user_id = token["user_id"]
        except Exception:
            return Response(
                {"detail": _("رمز المصادقة غير صالح")},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.get(id=user_id)
        device = TOTPDevice.objects.filter(user=user, confirmed=False).first()

        if not device or not device.verify_token(totp_code):
            return Response(
                {"detail": _("رمز OTP غير صحيح")}, status=status.HTTP_400_BAD_REQUEST
            )

        device.confirmed = True
        device.save()
        update_last_login(None, user)

        return Response(get_tokens_for_user(user))


class LogoutView(APIView):
    permission_classes = [app_permissions.IsAuthenticatedAndPasswordChanged]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            pass

        action.send(
            request.user,
            verb=_("logged out"),
            useragent=request.META.get("HTTP_USER_AGENT", "Unknown"),
            userip=get_client_ip(request),
        )

        return Response({"detail": _("تم تسجيل الخروج")})


class SafeTokenRefreshView(TokenRefreshView):
    permission_classes = [permissions.AllowAny]


class ModerationViewSetMixin:
    excluded_fields = []

    def perform_update(self, serializer):
        instance = self.get_object()
        proposed_data = {}
        validated_data = serializer.validated_data

        # Exclude specific fields
        for field in self.excluded_fields:
            proposed_data.pop(field, None)

        for field_name, new_value in validated_data.items():
            old_value = getattr(instance, field_name)

            # Convert ImageFieldFile to string for comparison and storage
            if hasattr(old_value, "name") and isinstance(
                old_value, models.fields.files.FieldFile
            ):
                old_value_comparable = old_value.name
            else:
                old_value_comparable = old_value

            if new_value == old_value_comparable:
                continue

            if isinstance(
                new_value, (date, datetime)
            ):  # Convert date and datetime fields
                proposed_data[field_name] = [
                    new_value.isoformat(),
                    getattr(old_value, "isoformat", lambda: None)(),
                ]
                # Convert to string (ISO 8601)
            # Handle ForeignKey fields
            elif isinstance(
                new_value, models.Model
            ):  # If it's a ForeignKey (or any model instance)

                proposed_data[field_name] = [
                    new_value.pk,
                    getattr(old_value, "pk", None),
                ]  # Serialize by using the primary key
            # Handle ImageField/FileField
            elif isinstance(
                new_value, InMemoryUploadedFile
            ):  # If it's an uploaded file
                # Backup the current file (original value)
                # Create a temporary FileField to handle the file without altering the instance
                field_obj = instance._meta.get_field(field_name)
                upload_to = (
                    field_obj.upload_to
                )  # Get the 'upload_to' logic from the original field

                # Use default storage to get the temporary file's URL
                temp_name = default_storage.save(
                    f"{upload_to}/{new_value.name}", new_value
                )

                # Use the generated URL in the proposed data
                proposed_data[field_name] = [
                    temp_name,
                    old_value.name if old_value else "",
                ]

            else:
                proposed_data[field_name] = [new_value, old_value]

        # Create a Moderation entry
        content_type = ContentType.objects.get_for_model(instance)
        Moderation.objects.create(
            content_type=content_type,
            object_id=instance.pk,
            proposed_data=proposed_data,
            created_by=self.request.user,
        )

        # Set instance status to "under moderation"
        instance.moderation_status = 0
        instance.save()

        return instance


class ModerationViewSet(ModelViewSet):
    queryset = Moderation.objects.all()
    serializer_class = ModerationSerializer

    def get_queryset(self):
        # Subquery to fetch the latest moderation object for each model type
        latest_moderations = (
            Moderation.objects.filter(status="pending")
            .values("content_type", "object_id")  # Group by content type and object ID
            .annotate(
                latest_id=Max("id")
            )  # Get the latest moderation ID for each group
            .values_list(
                "latest_id", flat=True
            )  # Extract the IDs of the latest entries
        )
        return Moderation.objects.filter(id__in=latest_moderations)

    @rest_action(detail=False, methods=["get"], url_path="for-content-object")
    def for_content_object(self, request):
        """Retrieve all moderations for a specific content object."""
        content_type_id = request.query_params.get("content_type_id")
        object_id = request.query_params.get("object_id")

        if not content_type_id or not object_id:
            return Response(
                {"error": "Both 'content_type_id' and 'object_id' are required."},
                status=400,
            )

        try:
            content_type = ContentType.objects.get(id=content_type_id)
        except ContentType.DoesNotExist:
            raise ValidationError({"detail": _("Invalid content_type_id provided")})

        #####
        queryset = Moderation.objects.filter(
            content_type=content_type, object_id=object_id
        )

        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @rest_action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        moderation = self.get_object()
        try:
            target = moderation.content_object.report_client
        except AttributeError:
            target = moderation.content_object

        with transaction.atomic():
            moderation.approve(request.user)
            model_type = moderation.content_type.model_class().__name__.lower()
            action.send(
                request.user,
                verb=_("approved update on %s" % model_type),
                target=target,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return Response({"status": "approved"})

    @rest_action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        moderation = self.get_object()
        try:
            target = moderation.content_object.report_client
        except AttributeError:
            target = moderation.content_object

        with transaction.atomic():
            moderation.reject(request.user)
            model_type = moderation.content_type.model_class().__name__.lower()
            action.send(
                request.user,
                verb=_("rejected update on %s" % model_type),
                target=target,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return Response({"status": "rejected"})


class CustomSearchFilter(filters.SearchFilter):
    def get_search_fields(self, view, request):
        q = request.query_params.get("search")
        if q:
            action.send(
                request.user,
                verb=_("searched for %s" % q),
                useragent=request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(request),
            )

        return super().get_search_fields(view, request)


class ClientViewSet(ModerationViewSetMixin, ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    filter_backends = [CustomSearchFilter]
    search_fields = ["name", "name_en", "normalized_name", "=passport_no"]

    def list(self, request, *args, **kwargs):
        self.serializer_class = ClientListSerializer
        search_param = request.query_params.get("search", None)

        queryset = (
            self._handle_search(search_param, request.user)
            if search_param
            else self.filter_queryset(self.get_queryset())
        )
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page or queryset, many=True)

        # Return paginated response or just a plain response
        return (
            self.get_paginated_response(serializer.data)
            if page
            else Response(serializer.data)
        )

    def _handle_search(self, search_param, user):
        """Handle the search parameter and return the appropriate queryset."""
        try:
            passport_numbers = json.loads(search_param)
            if isinstance(passport_numbers, list):
                return self._get_queryset_for_passport_list(passport_numbers, user)
        except json.JSONDecodeError:
            pass  # If the search_param isn't a valid JSON list, treat it as a single term

        # If no valid passport number list, fall back to basic queryset filtering
        return self.filter_queryset(self.get_queryset())

    def _get_queryset_for_passport_list(self, passport_numbers, user):
        """Return a queryset for the given passport numbers, including placeholders for non-existing clients."""
        clients = [
            self._get_or_create_client(passport_no) for passport_no in passport_numbers
        ]

        # Log the search action with truncated list if more than 15 passport numbers
        self._log_search_action(passport_numbers, user)

        return clients

    def _get_or_create_client(self, passport_no):
        """Fetch the client by passport number or create a temporary client if not found."""
        client = Client.objects.filter(passport_no=passport_no).first()
        if client:
            return client
        # Create a temporary client if not found
        return Client(passport_no=passport_no, nationality="YE")

    def _log_search_action(self, passport_numbers, user):
        """Log the search action for the user."""
        truncated_passports = ", ".join(map(str, passport_numbers[:15]))
        if len(passport_numbers) > 15:
            truncated_passports += "..."
        action.send(
            user,
            verb=_("searched for %s" % truncated_passports),
            useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(self.request),
        ),

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()

        # Create an activity stream action
        # action.send(request.user, verb=f'deleted {instance}', )
        # self.perform_destroy(instance)

        return Response(status=status.HTTP_204_NO_CONTENT)

    def perform_destroy(self, instance):
        instance.delete()

    def get_permissions(self):
        if self.action == "create" or self.action == "update":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsRECEPTIONIST(),
                app_permissions.IsOtpVerified(),
            ]

        elif self.action == "block":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsDOCTOR(),
                app_permissions.IsOtpVerified(),
            ]

        elif self.action == "unblock" or self.action == "blocked_clients":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsAdmin(),
                app_permissions.IsOtpVerified(),
            ]

        else:
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
            ]

    def perform_create(self, serializer):
        # Perform validation checks
        self._check_client_not_blocked(serializer)
        self._check_passport_no_integrity(serializer)

        # Attempt to save the client
        try:
            return self._create_client(serializer)
        except IntegrityError as e:
            self._handle_integrity_error(e)

    def _check_client_not_blocked(self, serializer):
        """Raise an error if the client is blocked."""
        if not self.isblocked(serializer):
            raise serializers.ValidationError({"detail": [_("العميل محظور")]})

    def _check_passport_no_integrity(self, serializer):
        """Raise an error if passport number integrity is violated."""
        if not self.passport_no_integrity_check(serializer):
            raise serializers.ValidationError({"passport_no": [_("already exists!")]})

    def _create_client(self, serializer):
        """Create the client within an atomic transaction."""
        with transaction.atomic():
            client = serializer.save(created_by=self.request.user)
            action.send(
                self.request.user,
                verb=_("created client"),
                target=client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return client

    def _handle_integrity_error(self, error):
        """Raise a validation error for IntegrityError."""
        raise serializers.ValidationError({"passport_no": [str(error)]})

    @rest_action(detail=True, methods=["post"])
    def block(self, request, *args, **kwargs):
        status = request.data.get("status")
        note = request.data.get("note")
        instance = self.get_object()
        instance.status = status
        instance.notes = note

        with transaction.atomic():
            instance.save()

            # Find all reports related to this client
            reports = Report.objects.filter(report_client=instance)

            # Update all related TestsIssueReport instances
            TestsIssueReport.objects.filter(report__in=reports).update(status=0)

            action.send(
                self.request.user,
                verb=_("blocked client"),
                target=instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return Response({"detail": _("تم حظر العميل!")})

    @rest_action(detail=True, methods=["post"])
    def unblock(self, request, *args, **kwargs):
        status = request.data.get("status")
        instance = self.get_object()
        instance.status = status
        # instance.notes = ''
        with transaction.atomic():
            instance.save()
            action.send(
                self.request.user,
                verb=_("unblocked client"),
                target=instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return Response({"detail": _("تم الغاء حظر العميل!")})

    @rest_action(detail=False, methods=["get"])
    def blocked_clients(self, request):
        queryset = Client.objects.filter(status=0).order_by("-modified")
        queryset = self.filter_queryset(queryset)
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = ClientListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def perform_update(self, serializer):
        # Ensure passport number integrity
        self._check_passport_no_integrity(serializer)

        instance = serializer.instance

        if instance.status == 0:
            raise ValidationError({"detail": "لا يمكنك تعديل عميل محظور!"})

        changed_fields = self._get_changed_fields(serializer, instance)

        # Determine if the update can bypass moderation
        can_direct_update = self._can_bypass_moderation(changed_fields, instance)

        if can_direct_update and instance.moderation_status == 1:
            self._direct_update_instance(serializer, instance)
        else:
            self._moderated_update(serializer, instance)

    def _check_passport_no_integrity(self, serializer):
        """Raise an error if passport number integrity is violated."""
        if not self.passport_no_integrity_check(serializer):
            raise serializers.ValidationError({"passport_no": [_("already exists!")]})

    def _get_changed_fields(self, serializer, instance):
        """Identify the fields that have been changed."""
        return {
            field
            for field, new_value in serializer.validated_data.items()
            if getattr(instance, field, None) != new_value
        }

    def _can_bypass_moderation(self, changed_fields, instance):
        """Check if the update can bypass moderation."""
        direct_update_fields = {
            "application_no",
            "letter_no",
            "letter_date",
            "office",
            "agent",
        }
        return all(
            field in direct_update_fields and not getattr(instance, field, None)
            for field in changed_fields
        )

    def _direct_update_instance(self, serializer, instance):
        """Perform a direct update to the instance."""
        with transaction.atomic():
            for field, value in serializer.validated_data.items():
                setattr(instance, field, value)
            instance.save()
            action.send(
                self.request.user,
                verb=_("add initial office details to client"),
                target=instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

    def _moderated_update(self, serializer, instance):
        """Perform a moderated update."""
        with transaction.atomic():
            action.send(
                self.request.user,
                verb=_("updated client"),
                target=instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            super().perform_update(serializer)

    def passport_no_integrity_check(self, serializer):
        # Check if passport_no is unique across all clients
        data = serializer.validated_data
        if data.get("passport_no"):
            clients = Client.objects.filter(passport_no=data["passport_no"])
            if serializer.instance:
                clients = clients.exclude(id=serializer.instance.id)
            if clients.exists():
                return False
        return True

    def isblocked(self, serializer):
        data = serializer.validated_data
        if data.get("name"):
            clients = Client.objects.filter(name=data["name"], status=0)
            if clients.exists():
                return False
        if data.get("passport_no"):
            clients = Client.objects.filter(
                passport_no=data.get("passport_no"), status=0
            )
            if clients.exists():
                return False

        return True


class ClientHeightViewSet(ModelViewSet):  # sampleViewSet
    queryset = ClientHeight.objects.all()
    serializer_class = ClientHeightSerializer
    filter_backends = [CustomSearchFilter, DjangoFilterBackend]

    search_fields = ["blood_test_uid"]
    filterset_fields = ["client"]
    lookup_field = "blood_test_uid"

    def get_permissions(self):
        if self.action == "create" or self.action == "update":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
                app_permissions.IsLAB(),
            ]
        if self.action == "list":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
                app_permissions.IsLABOrDOCTOR(),
            ]
        else:
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
            ]

    def perform_create(self, serializer):
        client = serializer.validated_data["client"]
        if client.status == 0:
            raise ValidationError({"detail": "لا يمكنك انشاء عينة لعميل محظور!"})

        today = date.today()
        if ClientHeight.objects.filter(client=client, created__date=today).exists():
            raise ValidationError({"detail": "تم اخذ عينة للعميل بالفعل!"})

        with transaction.atomic():
            instance = serializer.save(created_by=self.request.user)
            action.send(
                self.request.user,
                verb=_("took blood sample"),
                action_object=instance,
                target=instance.client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return instance

    def perform_update(self, serializer):
        client = serializer.validated_data["client"]
        if client.status == 0:
            raise ValidationError({"detail": "لا يمكنك تعديل عينة لعميل محظور!"})

        with transaction.atomic():
            instance = serializer.save(modified_by=self.request.user)
            action.send(
                self.request.user,
                verb=_("updated height"),
                action_object=instance,
                target=instance.client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return instance


class DoctorViewSetForFormList(ModelViewSet):
    queryset = User.objects.filter(role=5)
    serializer_class = UserSerializer
    filter_backends = [CustomSearchFilter]
    search_fields = ["name"]
    paginator = None  # -- add this


class ReportViewSet(ModerationViewSetMixin, ModelViewSet):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    filter_backends = [CustomSearchFilter, DjangoFilterBackend]
    filterset_fields = ["report_client"]
    search_fields = ["=report_uid", "=height_blood_client__blood_test_uid"]
    lookup_field = "report_uid"

    def get_queryset(self):
        queryset = super().get_queryset()
        queryset = queryset.prefetch_related("reports_issues").all()
        return queryset

    def get_permissions(self):
        return [
            app_permissions.IsAuthenticatedAndPasswordChanged(),
            app_permissions.IsOtpVerified(),
            app_permissions.IsDOCTOR(),
        ]

    def perform_create(self, serializer):

        is_admin = app_permissions.IsAdmin().has_permission(self.request, self)
        is_doctor = app_permissions.IsDOCTOR().has_permission(self.request, self)

        # to check if there is already a report with the same blood sample:
        height_blood_sample_uid = serializer.initial_data.get("height_blood_sample_uid")

        report_client = ClientHeight.objects.get(
            blood_test_uid=height_blood_sample_uid
        ).client

        if report_client.status == 0:
            raise ValidationError({"detail": "لا يمكنك انشاء فحص لعميل محظور!"})

        if Report.objects.filter(
            height_blood_client__blood_test_uid=height_blood_sample_uid
        ).exists():
            raise ValidationError({"detail": "يوجد بالفعل فحص لنفس هذه العينة!"})

        # if user.groups.filter(name='doctor').exists():
        serializer.validated_data["report_doctor2"] = self.request.user

        # this is the blood sample
        height_blood_client = ClientHeight.objects.get(
            blood_test_uid=height_blood_sample_uid
        )

        serializer.validated_data["report_client"] = report_client
        serializer.validated_data["height_blood_client"] = height_blood_client

        if not is_admin and not is_doctor:
            serializer.validated_data["report_date"] = (
                height_blood_client.created.date()
            )
        with transaction.atomic():
            instance = serializer.save(created_by=self.request.user)
            action.send(
                self.request.user,
                verb=_("created test"),
                action_object=instance,
                target=instance.report_client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            )
        return instance

    def perform_update(self, serializer):

        # Manual Validation
        report_client_id = serializer.initial_data.get("report_client")
        if report_client_id:
            report_client = Client.objects.get(pk=report_client_id)
            if report_client.status == 0:
                raise ValidationError({"detail": "لا يمكنك تعديل فحص لعميل محظور!"})

        is_admin = app_permissions.IsAdmin().has_permission(self.request, self)
        is_doctor = app_permissions.IsDOCTOR().has_permission(self.request, self)
        # only admin or doctor can add custom report date
        if not is_admin and not is_doctor:
            serializer.validated_data.pop("report_date", None)

        with transaction.atomic():

            instance = serializer.instance
            action.send(
                self.request.user,
                verb=_("updated test"),
                action_object=instance,
                target=instance.report_client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            # Call the super method to handle the actual update logic (moderation)
            return instance


class TestsIssueReportViewSet(ModelViewSet):
    queryset = TestsIssueReport.objects.all()
    serializer_class = TestsIssueReportSerializer
    filter_backends = [CustomSearchFilter, DjangoFilterBackend]
    filterset_fields = ["report"]
    search_fields = ["=issue_uid"]
    lookup_field = "issue_uid"

    # the report visible publicly
    @rest_action(detail=True, methods=["post"])
    def report_out(self, request, *args, **kwargs):

        pin = request.data.get("pin")
        issue_uid = self.kwargs.get("issue_uid")
        # Do something with pin and auth

        issue = (
            TestsIssueReport.objects.exclude(status=0)
            .filter(issue_uid=issue_uid, random_pin=pin)
            .first()
        )
        if not issue:
            raise ValidationError({"detail": "الكود او رمز التحقق خاطئ!"})

        action.send(
            issue,
            verb=_("report was viewed externally"),
            target=issue.report.report_client,
            useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(self.request),
        ),

        serializer = IssueOutSerializer(issue)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        # do your customization here
        pin = self.request.GET.get("pin")
        issue_uid = self.kwargs.get("issue_uid")
        is_english = self.request.GET.get("is_english") == "true"

        if is_english:
            activate("en")
        else:
            activate("ar")

        try:
            issue = TestsIssueReport.objects.get(issue_uid=issue_uid, random_pin=pin)
        except Exception as e:
            raise ValidationError({"detail": "الكود او رمز التحقق خاطئ!"})

        action.send(
            self.request.user,
            verb=_("viewed report"),
            action_object=issue,
            target=issue.report.report_client,
            useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(self.request),
        ),

        serializer = self.get_serializer(issue)
        data = serializer.data
        # del data["client_data"]["photo"]
        return Response(data)

    def get_permissions(self):
        if self.action == "report_out":
            return [permissions.AllowAny()]
        if self.action == "create" or self.action == "update":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
                app_permissions.IsDOCTOR(),
            ]
        return [
            app_permissions.IsAuthenticatedAndPasswordChanged(),
            app_permissions.IsOtpVerified(),
        ]

    def check_all_client_details(self, client):

        if not all([client.photo, client.mobile, client.dob]):
            return False
        return True

    def check_all_client_office_details(self, client):

        if not client or not all(
            [
                client.application_no,
                client.letter_no,
                client.letter_date,
                client.office,
                client.agent,
            ]
        ):
            return False
        return True

    def check_client_reviews_approved(self, client):
        if client.moderation_status == 0:
            return False
        return True

    def check_report_reviews_approved(self, report):
        if report.moderation_status == 0:
            return False
        return True

    def check_the_clients_internal_note_is_passed(self, client):
        internal_notes_status_1 = InternalNote.objects.filter(client=client, status=1)
        if internal_notes_status_1:
            return False
        return True

    def perform_create(self, serializer):
        # Check if the associated client has all required fields non-empty
        report = serializer.validated_data["report"]
        client = report.report_client
        is_english = serializer.validated_data.get("is_english", False)

        if client.status == 0:
            raise ValidationError({"detail": "لا يمكنك انشاء تقرير لعميل محظور!"})

        if not self.check_all_client_details(client):
            raise ValidationError({"detail": "يجب اكمال بيانات العميل اولا!"})

        if not is_english and not self.check_all_client_office_details(client):
            raise ValidationError({"detail": "يجب اكمال بيانات المكتب والوكيل اولا!"})

        # check report_date is not older than letter_date
        if not is_english and client.letter_date:
            if report.report_date < client.letter_date:
                raise ValidationError(
                    {"detail": "تاريخ الفحص لا يمكن أن يكون قبل تاريخ الخطاب!"}
                )
        if not self.check_client_reviews_approved(client):
            raise ValidationError({"detail": "يجب مراجعة التعديلات على العميل اولا!"})

        if not self.check_report_reviews_approved(report):
            raise ValidationError({"detail": "يجب مراجعة التعديلات على الفحص اولا!"})

        if not self.check_the_clients_internal_note_is_passed(client):
            raise ValidationError(
                {"detail": "يجب انهاء جميع الملاحظات على العميل اولا!"}
            )

        with transaction.atomic():
            report_client_data = ClientSerializer(client).data

            # to avoid storing signed url in the report, we will store the file name and get the url when needed
            report_client_data["photo"] = client.photo.name if client.photo else None
            report_client_data["passport"] = (
                client.passport.name if client.passport else None
            )

            report = serializer.save(
                created_by=self.request.user, client_data=report_client_data
            )
            action.send(
                self.request.user,
                verb=_("created report"),
                action_object=report,
                target=report.report.report_client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return report

    def perform_update(self, serializer):
        with transaction.atomic():
            instance = serializer.save(modified_by=self.request.user)
            action.send(
                self.request.user,
                verb=_("updated report"),
                action_object=instance,
                target=instance.report.report_client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return instance


class ClientActionViewSet(ModelViewSet):
    queryset = Action.objects.all()
    serializer_class = ActionSerializer

    def get_queryset(self):

        queryset = self.queryset
        target_id = self.request.GET.get("id")

        if target_id:
            # ctype = ContentType.objects.get(model="client")
            queryset = queryset.filter(
                target_object_id=target_id, target_content_type__model="client"
            )

            return queryset
        else:
            raise ValidationError({"detail": _("حدث خطأ في عرض سجلات العميل")})

    def get_permissions(self):
        return [
            app_permissions.IsAuthenticatedAndPasswordChanged(),
            app_permissions.IsOtpVerified(),
            app_permissions.IsAdmin(),
        ]


# client statistics
class ClientByOfficeAgentViewSet(ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientStatisticSerializer
    filter_backends = [CustomSearchFilter, DjangoFilterBackend]
    filterset_fields = ["office", "agent"]

    # to set the pagination to 100 instead of the global 20
    class CustomLimitPagination(LimitOffsetPagination):
        default_limit = 100

    pagination_class = CustomLimitPagination

    def get_serializer(self, *args, **kwargs):
        # Get the current offset from pagination
        offset = 0
        if self.paginator and self.request:
            offset = self.paginator.get_offset(self.request)

        kwargs["context"] = {"index_offset": offset + 1}  # Start from offset + 1
        kwargs["many"] = True
        return super().get_serializer(*args, **kwargs)

    def get_queryset(self):

        queryset = self.queryset
        from_date = self.request.GET.get("fromDate")
        to_date = self.request.GET.get("toDate")

        if from_date:
            queryset = queryset.filter(created__gte=from_date)

        if to_date:
            queryset = queryset.filter(created__lte=to_date)

        return queryset

    def get_permissions(self):
        return [
            app_permissions.IsAuthenticatedAndPasswordChanged(),
            app_permissions.IsOtpVerified(),
            app_permissions.IsAdmin(),
        ]


class ActionViewSet(ModelViewSet):
    queryset = Action.objects.all()
    serializer_class = ActionSerializer
    filter_backends = [filters.SearchFilter]

    search_fields = ["verb"]

    def get_queryset(self):

        queryset = self.queryset
        actor_id = self.request.GET.get("actor")
        from_date = self.request.GET.get("fromDate")
        to_date = self.request.GET.get("toDate")

        if actor_id:
            queryset = queryset.filter(
                actor_object_id=actor_id, actor_content_type__model="user"
            )
        if from_date:
            queryset = queryset.filter(timestamp__gte=from_date)

        if to_date:
            queryset = queryset.filter(timestamp__lte=to_date)

        return queryset

    def get_permissions(self):
        return [
            app_permissions.IsAuthenticatedAndPasswordChanged(),
            app_permissions.IsOtpVerified(),
            app_permissions.IsAdmin(),
        ]


class InternalNoteViewSet(ModelViewSet):
    queryset = InternalNote.objects.all()
    serializer_class = InternalNoteSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["client", "status"]
    paginator = None  # -- add this

    def get_permissions(self):
        return [
            app_permissions.IsAuthenticatedAndPasswordChanged(),
            app_permissions.IsOtpVerified(),
        ]

    @rest_action(detail=True, methods=["post"])
    def toggle_note_status(self, request, *args, **kwargs):
        status = request.data.get("status")
        instance = self.get_object()
        instance.status = status
        # instance.notes = ''
        with transaction.atomic():
            if status == 1:
                action.send(
                    request.user,
                    verb="reactivate task: [%s]" % instance.note,
                    target=instance.client,
                    useragent=self.request.META.get(
                        "HTTP_USER_AGENT", "Unknown Device"
                    ),
                    userip=get_client_ip(self.request),
                ),

                instance.client.has_active_internal_note = True
            else:
                action.send(
                    request.user,
                    verb="completed task: [%s]" % instance.note,
                    target=instance.client,
                    useragent=self.request.META.get(
                        "HTTP_USER_AGENT", "Unknown Device"
                    ),
                    userip=get_client_ip(self.request),
                ),

                active_notes = (
                    instance.client.internal_notes.filter(status=1)
                    .exclude(pk=instance.pk)
                    .exists()
                )
                instance.client.has_active_internal_note = active_notes

            instance.client.save()
            instance.save()

        return Response({"detail": _("تم تغيير حالة الملاحظة!")})

    def perform_create(self, serializer):
        instance = serializer.save(created_by=self.request.user)

        with transaction.atomic():
            instance.client.has_active_internal_note = True
            instance.client.save()
            action.send(
                self.request.user,
                verb="created task: [%s]" % instance.note,
                target=instance.client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return super().perform_create(serializer)


class UserViewSet(ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filter_backends = [CustomSearchFilter]
    search_fields = ["=username"]

    def perform_create(self, serializer):
        password = serializer.validated_data.pop("password", None)
        password2 = serializer.validated_data.pop("password2", None)

        if password != password2:
            raise serializers.ValidationError(
                {"password": [_("كلمة السر غير متطابقة")]}
            )

        with transaction.atomic():
            user = serializer.save()
            user.set_password(password)
            user.must_change_password = True

            user.save()
            action.send(
                self.request.user,
                verb=_("created user"),
                target=user,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

    def perform_update(self, serializer):
        password = serializer.validated_data.pop("password", None)
        password2 = serializer.validated_data.pop("password2", None)

        if password != password2:
            raise serializers.ValidationError(
                {"password": [_("كلمة السر غير متطابقة")]}
            )

        for key, value in serializer.validated_data.items():
            setattr(serializer.instance, key, value)

        if password is not None:
            serializer.instance.set_password(password)

        with transaction.atomic():
            serializer.save()
            action.send(
                self.request.user,
                verb=_("updated user"),
                target=serializer.instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

            return super().perform_update(serializer)

    def partial_update(self, request, *args, **kwargs):
        reset2fa = request.data.get("reset2fa")
        force_change_password = request.data.get("force_change_password")

        instance = self.get_object()
        if reset2fa:
            device = get_user_totp_device(self, instance)
            if device:
                with transaction.atomic():
                    device.delete()
                    action.send(
                        request.user,
                        verb=_("reset two steps auth"),
                        target=instance,
                        useragent=self.request.META.get(
                            "HTTP_USER_AGENT", "Unknown Device"
                        ),
                        userip=get_client_ip(self.request),
                    ),

            return Response({"detail": _("تم اعادة ضبط التحقق بخطوتين!")})

        elif force_change_password:
            with transaction.atomic():
                instance.must_change_password = True
                instance.save()
                action.send(
                    request.user,
                    verb=_("forced password change"),
                    target=instance,
                    useragent=self.request.META.get(
                        "HTTP_USER_AGENT", "Unknown Device"
                    ),
                    userip=get_client_ip(self.request),
                ),

            return Response({"detail": _("تم تفعيل إجبار تغيير كلمة المرور!")})
        else:
            return super().partial_update(request, *args, **kwargs)

    def get_permissions(self):
        return [
            app_permissions.IsAuthenticatedAndPasswordChanged(),
            app_permissions.IsOtpVerified(),
            app_permissions.IsAdmin(),
        ]


class ChangePasswordView(APIView):
    skip_password_change_check = True

    permission_classes = [
        app_permissions.IsAuthenticatedAndPasswordChanged,
        app_permissions.IsOtpVerified,
    ]

    def post(self, request):
        user = request.user
        password = request.data.get("password")
        password2 = request.data.get("password2")

        if not password or password != password2:
            raise ValidationError({"password": [_("كلمة السر غير متطابقة")]})

        # Run the same validators Django uses everywhere
        try:
            validate_password(password, user=user)
        except DjangoValidationError as e:
            raise ValidationError({"password": list(e.messages)})

        if user.check_password(password):
            raise ValidationError(
                {"password": [_("لا يمكن استخدام كلمة المرور الحالية")]}
            )

        with transaction.atomic():
            user.set_password(password)
            user.must_change_password = False
            user.save()
            action.send(
                request.user,
                verb=_("changed password"),
                target=user,
                useragent=request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(request),
            )

        return Response({"detail": _("تم تغيير كلمة السر بنجاح")})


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
        nationality = COUNTRIES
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


class ReportDefaultValues(APIView):
    def get(self, request):
        default_values = {
            f.name: f.default
            for f in Report._meta.get_fields()
            if hasattr(f, "default") and f.default != NOT_PROVIDED
        }
        return Response(default_values)


class OfficeViewSet(ModelViewSet):
    queryset = Office.objects.all()
    serializer_class = OfficeSerializer

    filter_backends = (filters.SearchFilter,)
    search_fields = ["name"]  # Allow searching by the office name

    @rest_action(detail=True, methods=["post"])
    def change_status(self, request, *args, **kwargs):
        status = request.data.get("status")
        instance = self.get_object()
        instance.status = status
        instance.save()
        if status == 1:
            action.send(
                self.request.user,
                verb=_("enabled office"),
                target=instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

        else:
            action.send(
                self.request.user,
                verb=_("disabled office"),
                target=instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

        return Response({"detail": _("تم تغيير حالة المكتب!")})

    # get all active offices
    @rest_action(detail=False, methods=["get"])
    def active(self, request):
        queryset = self.queryset.filter(status=1)
        queryset = self.filter_queryset(queryset)
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def get_permissions(self):
        if self.action == "update" or self.action == "create" or self.action == "list":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
                app_permissions.IsAdmin(),
            ]

        elif self.action == "active":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
                app_permissions.IsRECEPTIONIST(),
            ]

        return [
            app_permissions.IsAuthenticatedAndPasswordChanged(),
            app_permissions.IsOtpVerified(),
            app_permissions.IsAdmin(),
        ]

    def perform_create(self, serializer):
        # Assign the currently authenticated user to the created_by field
        instance = serializer.save(created_by=self.request.user)
        action.send(
            self.request.user,
            verb=_("created office"),
            target=instance,
            useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(self.request),
        ),

    def perform_update(self, serializer):
        # Assign the currently authenticated user to the modified_by field
        instance = serializer.save(modified_by=self.request.user)
        action.send(
            self.request.user,
            verb=_("updated office"),
            target=instance,
            useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(self.request),
        ),


class AgentViewSet(ModelViewSet):
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer

    filter_backends = (filters.SearchFilter,)
    search_fields = ["name"]  # Allow searching by the office name

    @rest_action(detail=True, methods=["post"])
    def change_status(self, request, *args, **kwargs):
        status = request.data.get("status")
        instance = self.get_object()
        instance.status = status
        instance.save()
        if status == 1:
            action.send(
                self.request.user,
                verb=_("enabled agent"),
                target=instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

        else:
            action.send(
                self.request.user,
                verb=_("disabled agent"),
                target=instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

        return Response({"detail": _("تم تغيير حالة المندوب!")})

    # get all active agents
    @rest_action(detail=False, methods=["get"])
    def active(self, request):
        queryset = self.queryset.filter(status=1)
        queryset = self.filter_queryset(queryset)
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)

            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def get_permissions(self):
        if self.action == "update" or self.action == "create" or self.action == "list":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
                app_permissions.IsAdmin(),
            ]

        elif self.action == "active":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
                app_permissions.IsRECEPTIONIST(),
            ]

        return [
            app_permissions.IsAuthenticatedAndPasswordChanged(),
            app_permissions.IsOtpVerified(),
            app_permissions.IsAdmin(),
        ]

    def perform_create(self, serializer):
        # Assign the currently authenticated user to the created_by field

        instance = serializer.save(created_by=self.request.user)
        action.send(
            self.request.user,
            verb=_("created agent"),
            target=instance,
            useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(self.request),
        ),

    def perform_update(self, serializer):
        # Assign the currently authenticated user to the modified_by field
        instance = serializer.save(modified_by=self.request.user)
        action.send(
            self.request.user,
            verb=_("updated agent"),
            target=instance,
            useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(self.request),
        ),


class OccupationViewSet(ModelViewSet):
    queryset = Occupation.objects.all()
    serializer_class = OccupationSerializer

    filter_backends = (filters.SearchFilter,)
    search_fields = ["name", "name_en"]  # Allow searching by the occupation name

    @rest_action(detail=True, methods=["post"])
    def change_status(self, request, *args, **kwargs):
        status = request.data.get("status")
        instance = self.get_object()
        instance.status = status
        instance.save()
        if status == 1:
            action.send(
                self.request.user,
                verb=_("enabled occupation"),
                target=instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

        else:
            action.send(
                self.request.user,
                verb=_("disabled occupation"),
                target=instance,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            ),

        return Response({"detail": _("تم تغيير حالة المهنة!")})

    @rest_action(detail=False, methods=["get"])
    def active(self, request):
        queryset = self.queryset.filter(status=1)
        queryset = self.filter_queryset(queryset)
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def get_permissions(self):
        if self.action in ("update", "create", "list"):
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
                app_permissions.IsAdmin(),
            ]
        elif self.action == "active":
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
                app_permissions.IsOtpVerified(),
                app_permissions.IsRECEPTIONIST(),
            ]
        return [
            app_permissions.IsAuthenticatedAndPasswordChanged(),
            app_permissions.IsOtpVerified(),
            app_permissions.IsAdmin(),
        ]

    def perform_create(self, serializer):
        instance = serializer.save(created_by=self.request.user)
        action.send(
            self.request.user,
            verb=_("created occupation"),
            target=instance,
            useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(self.request),
        ),

    def perform_update(self, serializer):
        instance = serializer.save(modified_by=self.request.user)
        action.send(
            self.request.user,
            verb=_("updated occupation"),
            target=instance,
            useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(self.request),
        ),


class PlaceOfIssueChoicesView(APIView):

    def get(self, request):
        choices = [
            {"value": value, "label": str(_(label))}
            for value, label in place_of_issue_CHOICES
        ]
        return Response(choices, status=status.HTTP_200_OK)


###########################
### for dashboard analytics
###########################
class AllCountsView(APIView):
    def get(self, request):
        counts = {
            "clients": Client.objects.count(),
            "tests": Report.objects.count(),
            "report_issues": TestsIssueReport.objects.count(),
            "blood_samples": ClientHeight.objects.count(),
        }
        return Response(counts)


class ClientReportCountPerDay(APIView):
    def get(self, request):
        # Get the date range for the last 30 days
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=29)

        # Query and aggregate data for clients
        client_count_per_day = (
            Client.objects.filter(created__date__range=[start_date, end_date])
            .annotate(date=TruncDate("created"))
            .values("date")
            .annotate(count=Count("id"))
        )

        # Query and aggregate data for reports
        report_count_per_day = (
            Report.objects.filter(created__date__range=[start_date, end_date])
            .annotate(date=TruncDate("created"))
            .values("date")
            .annotate(count=Count("id"))
        )

        # Query and aggregate data for test issue reports
        test_issue_report_count_per_day = (
            TestsIssueReport.objects.filter(created__date__range=[start_date, end_date])
            .annotate(date=TruncDate("created"))
            .values("date")
            .annotate(count=Count("id"))
        )

        # Prepare dictionaries for client, report, and test issue report data
        client_data = {
            str(entry["date"]): entry["count"] for entry in client_count_per_day
        }
        report_data = {
            str(entry["date"]): entry["count"] for entry in report_count_per_day
        }
        test_issue_report_data = {
            str(entry["date"]): entry["count"]
            for entry in test_issue_report_count_per_day
        }

        # Generate a list of the last 30 days
        categories = [
            (start_date + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(30)
        ]
        categories.reverse()
        # Prepare series data
        series = [
            {
                "name": "العملاء",
                "data": [client_data.get(date, 0) for date in categories],
            },
            {
                "name": "الفحوصات",
                "data": [report_data.get(date, 0) for date in categories],
            },
            {
                "name": "التقارير",
                "data": [test_issue_report_data.get(date, 0) for date in categories],
            },
        ]

        # Prepare response data
        response_data = {"xaxis": {"categories": categories}, "series": series}

        return Response(response_data)


class ExtraCountsView(APIView):
    def get(self, request):
        counts = {
            "pending_moderation": Client.objects.filter(moderation_status=0).count(),
            "active_notes": InternalNote.objects.filter(status=1).count(),
            "blocked_clients": Client.objects.filter(status=0).count(),
            "unfit": Report.objects.filter(result=1).count(),
            "fit": Report.objects.filter(result=0).count(),
        }
        return Response(counts)


class ClientsByPlaceOfIssueView(APIView):
    permission_classes = [
        app_permissions.IsAuthenticatedAndPasswordChanged,
        app_permissions.IsOtpVerified,
        app_permissions.IsAdmin,
    ]

    def get(self, request):
        data = (
            Client.objects.exclude(place_of_issue="")
            .exclude(status=0)
            .exclude(place_of_issue__isnull=True)
            .values("place_of_issue")
            .annotate(count=Count("id"))
            .order_by("-count")
        )
        return Response(list(data))


class TopOccupationsView(APIView):
    permission_classes = [
        app_permissions.IsAuthenticatedAndPasswordChanged,
        app_permissions.IsOtpVerified,
        app_permissions.IsAdmin,
    ]

    def get(self, request):
        data = (
            Occupation.objects.filter(clients__isnull=False)
            .annotate(client_count=Count("clients"))
            .order_by("-client_count")[:20]
        )
        return Response(
            [{"id": o.id, "name": o.name, "client_count": o.client_count} for o in data]
        )


class ActiveNotesView(APIView):
    permission_classes = [
        app_permissions.IsAuthenticatedAndPasswordChanged,
        app_permissions.IsOtpVerified,
        app_permissions.IsAdmin,
    ]

    def get(self, request):
        notes = (
            InternalNote.objects.filter(status=1)
            .select_related("client")
            .order_by("-created")[:20]
        )
        data = [
            {
                "id": note.id,
                "note": note.note,
                "client": note.client.id,
                "client_name": note.client.name or note.client.name_en,
                "client_passport": note.client.passport_no,
            }
            for note in notes
        ]
        return Response(data)


class TopOfficesView(APIView):
    permission_classes = [
        app_permissions.IsAuthenticatedAndPasswordChanged,
        app_permissions.IsOtpVerified,
        app_permissions.IsAdmin,
    ]

    def get(self, request):
        from django.utils.timezone import now

        first_day = now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        offices = (
            Office.objects.filter(client__created__gte=first_day)
            .annotate(client_count=Count("client"))
            .order_by("-client_count")[:10]
        )
        data = [
            {"id": office.id, "name": office.name, "client_count": office.client_count}
            for office in offices
        ]
        return Response(data)


class ReportsByOfficeView(APIView):
    permission_classes = [
        app_permissions.IsAuthenticatedAndPasswordChanged,
        app_permissions.IsOtpVerified,
        app_permissions.IsAdmin,
    ]

    def get(self, request):
        offices = (
            Office.objects.filter(client__reports__isnull=False)
            .annotate(count=Count("client__reports", distinct=True))
            .order_by("-count")[:10]
        )
        data = [{"name": office.name, "count": office.count} for office in offices]
        return Response(data)


class BloodTestStatsView(APIView):
    permission_classes = [
        app_permissions.IsAuthenticatedAndPasswordChanged,
        app_permissions.IsOtpVerified,
        app_permissions.IsAdmin,
    ]

    def get(self, request):
        stats = Report.objects.aggregate(
            hiv=Count("id", filter=Q(hiv=1)),
            hbsag=Count("id", filter=Q(hbsag=1)),
            hcv=Count("id", filter=Q(hcv=1)),
            vdrl=Count("id", filter=Q(vdrl=1)),
            mps=Count("id", filter=Q(mps=1)),
        )
        return Response(stats)


class ClientsWithoutClientHeightViewSet(ListAPIView):
    serializer_class = ClientListSerializer

    def get_queryset(self):
        return (
            Client.objects.filter(status=1)
            .annotate(
                has_height=Exists(ClientHeight.objects.filter(client=OuterRef("pk")))
            )
            .filter(has_height=False)
        )


class ClientsWithoutTestReport(ListAPIView):
    serializer_class = ClientListSerializer

    def get_queryset(self):
        return (
            Client.objects.filter(status=1)
            .annotate(
                no_reports=Exists(
                    ClientHeight.objects.filter(has_report=False, client=OuterRef("pk"))
                )
            )
            .filter(no_reports=True)
        )


#########END OF DASHBOARD ANALYTICS VIEWS#########
