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

        # 1. Clean up excluded fields from the incoming data
        for field in self.excluded_fields:
            validated_data.pop(field, None)

        for field_name, new_value in validated_data.items():
            old_value = getattr(instance, field_name)

            # --- STEP A: NORMALIZE OLD VALUE ---
            # Get a JSON-serializable version of what's currently in the DB
            if isinstance(old_value, models.Model):
                old_value_val = old_value.pk
            elif hasattr(old_value, "name") and isinstance(
                old_value, models.fields.files.FieldFile
            ):
                old_value_val = old_value.name if old_value else ""
            elif isinstance(old_value, (date, datetime)):
                old_value_val = old_value.isoformat()
            else:
                old_value_val = old_value

            # --- STEP B: NORMALIZE NEW VALUE ---
            # Get a JSON-serializable version of what the user sent
            if isinstance(new_value, models.Model):
                new_value_val = new_value.pk
            elif isinstance(new_value, InMemoryUploadedFile):
                # Handle File Upload logic
                field_obj = instance._meta.get_field(field_name)
                upload_to = field_obj.upload_to

                # Save to storage and get the path
                temp_name = default_storage.save(
                    f"{upload_to}/{new_value.name}", new_value
                )
                new_value_val = temp_name
            elif isinstance(new_value, (date, datetime)):
                new_value_val = new_value.isoformat()
            else:
                # This handles None (cleared fields) naturally
                new_value_val = new_value

            # --- STEP C: COMPARE & STORE ---
            # If the normalized values match, no moderation is needed for this field
            if new_value_val == old_value_val:
                continue

            # Store the [New, Old] pair as simple JSON-friendly types
            proposed_data[field_name] = [new_value_val, old_value_val]

        # 2. Create the Moderation entry only if there are changes
        if proposed_data:
            content_type = ContentType.objects.get_for_model(instance)

            # auto-approve if the user updating is the same as the one who created it
            # or if the user is a doctor (since they are trusted to make direct updates)
            if (
                instance.created_by == self.request.user
                or self.request.user.role == User.DOCTOR
            ):
                moderation = Moderation.objects.create(
                    content_type=content_type,
                    object_id=instance.pk,
                    proposed_data=proposed_data,
                    created_by=self.request.user,
                )
                moderation.approve(self.request.user)
                # no need to set moderation_status to 0 since it's auto-approved
            else:
                Moderation.objects.create(
                    content_type=content_type,
                    object_id=instance.pk,
                    proposed_data=proposed_data,
                    created_by=self.request.user,
                )
                # 3. Mark instance as pending moderation and save
                instance.moderation_status = 0
                instance.save()

        return instance


class ModerationViewSet(ModelViewSet):
    queryset = Moderation.objects.all()
    serializer_class = ModerationSerializer

    @rest_action(detail=False, methods=["get"], url_path="pending_moderations")
    def pending_moderations(self, request):
        """List all pending moderations."""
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
        queryset = Moderation.objects.filter(id__in=latest_moderations)

        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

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
    queryset = Client.objects.select_related("occupation_ref", "office", "agent").all()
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
                app_permissions.IsRECEPTIONIST(),
            ]

        elif self.action == "block":
            return [
                app_permissions.IsDOCTOR(),
            ]

        elif self.action == "unblock" or self.action == "blocked_clients":
            return [
                app_permissions.IsAdmin(),
            ]

        else:
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
            ]

    def perform_create(self, serializer):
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

        instance = serializer.instance

        changed_fields = self._get_changed_fields(serializer, instance)

        # Determine if the update can bypass moderation
        can_direct_update = self._can_bypass_moderation(changed_fields, instance)

        if can_direct_update and instance.moderation_status == 1:
            self._direct_update_instance(serializer, instance)
        else:
            self._moderated_update(serializer, instance)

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


class ClientHeightViewSet(ModelViewSet):  # sampleViewSet
    queryset = ClientHeight.objects.select_related("client").all()
    serializer_class = ClientHeightSerializer
    filter_backends = [CustomSearchFilter, DjangoFilterBackend]

    search_fields = ["blood_test_uid"]
    filterset_fields = ["client"]
    lookup_field = "blood_test_uid"

    def get_permissions(self):
        if self.action == "create" or self.action == "update":
            return [
                app_permissions.IsLAB(),
            ]
        if self.action == "list":
            return [
                app_permissions.IsLABOrDOCTOR(),
            ]
        else:
            return [
                app_permissions.IsAuthenticatedAndPasswordChanged(),
            ]

    def perform_create(self, serializer):
        with transaction.atomic():
            instance = serializer.save(created_by=self.request.user)
            action.send(
                self.request.user,
                verb=_("took blood sample"),
                action_object=instance,
                target=instance.client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            )

    def perform_update(self, serializer):
        with transaction.atomic():
            instance = serializer.save(modified_by=self.request.user)
            action.send(
                self.request.user,
                verb=_("updated height"),
                action_object=instance,
                target=instance.client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            )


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
        # Start with the base queryset from the Mixin
        queryset = super().get_queryset()

        # Optimize with joins (select_related) and pre-fetching (prefetch_related)
        return queryset.select_related(
            "report_client",  # Joins the Client table
            "report_doctor2",  # Joins the User table (Doctor)
            "height_blood_client",  # Joins the ClientHeight table
            "created_by",  # Joins the User table (Creator)
        ).prefetch_related(
            "reports_issues"  # Fetches related issues in a separate batch query
        )

    def get_permissions(self):
        return [
            app_permissions.IsDOCTOR(),
        ]

    def perform_create(self, serializer):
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

    def perform_update(self, serializer):
        # The serializer.validate already popped 'report_date' if user isn't authorized
        with transaction.atomic():
            instance = serializer.instance
            action.send(
                self.request.user,
                verb=_("updated test"),
                action_object=instance,
                target=instance.report_client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            )
            return super().perform_update(serializer)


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

        data = request.data.copy()
        data["issue_uid"] = self.kwargs.get("issue_uid")

        # 1. We still use the 'Lookup' logic we built earlier
        # (Pass the request data to verify the PIN and UID)
        lookup_serializer = IssueLookupSerializer(data=data)
        lookup_serializer.is_valid(raise_exception=True)

        issue = lookup_serializer.context.get("issue_instance")

        # 2. Use the PUBLIC (Stripped) Serializer for the response
        response_serializer = IssueOutSerializer(issue)

        # 3. Log the action (Side Effect)
        action.send(
            issue,
            verb=_("report was viewed externally"),
            target=issue.report.report_client,
            useragent=request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(request),
        )

        return Response(response_serializer.data)

    def retrieve(self, request, *args, **kwargs):
        # Handle Language
        lang = "en" if request.GET.get("is_english") == "true" else "ar"
        activate(lang)

        instance = self.get_object()
        serializer = self.get_serializer(instance)
        issue = serializer.instance

        # Log internal view
        action.send(
            request.user,
            verb=_("viewed report"),
            action_object=issue,
            target=issue.report.report_client,
            useragent=request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(request),
        )

        return Response(serializer.data)

    def get_permissions(self):
        if self.action == "report_out":
            return [permissions.AllowAny()]
        if self.action in ["create", "update"]:
            return [app_permissions.IsDOCTOR()]
        return [app_permissions.IsAuthenticatedAndPasswordChanged()]

    def perform_create(self, serializer):
        report = serializer.validated_data["report"]
        client = report.report_client

        with transaction.atomic():
            # We prepare the snapshot of the client data at this moment
            client_data = ClientSerializer(client).data
            client_data["photo"] = client.photo.name if client.photo else None
            client_data["passport"] = client.passport.name if client.passport else None

            # Save with snapshots and audit data
            instance = serializer.save(
                created_by=self.request.user, client_data=client_data
            )

            action.send(
                self.request.user,
                verb=_("created report"),
                action_object=instance,
                target=client,
                useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
                userip=get_client_ip(self.request),
            )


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
    permission_classes = [app_permissions.IsAdmin]

    def _log_action(self, verb, target):
        action.send(
            self.request.user,
            verb=verb,
            target=target,
            useragent=self.request.META.get("HTTP_USER_AGENT", "Unknown Device"),
            userip=get_client_ip(self.request),
        )

    def perform_create(self, serializer):
        user = serializer.save()
        self._log_action(_("created user"), user)

    def perform_update(self, serializer):
        user = serializer.save()
        self._log_action(_("updated user"), user)

    @rest_action(detail=True, methods=["post"])
    def reset_2fa(self, request, pk=None):
        instance = self.get_object()
        device = get_user_totp_device(self, instance)
        if device:
            with transaction.atomic():
                device.delete()
                self._log_action(_("reset two steps auth"), instance)
        return Response({"detail": _("تم اعادة ضبط التحقق بخطوتين!")})

    @rest_action(detail=True, methods=["post"])
    def force_password_change(self, request, pk=None):
        instance = self.get_object()
        with transaction.atomic():
            instance.must_change_password = True
            instance.save()
            self._log_action(_("forced password change"), instance)
        return Response({"detail": _("تم تفعيل إجبار تغيير كلمة المرور!")})


class ChangePasswordView(APIView):
    skip_password_change_check = True

    permission_classes = [
        app_permissions.IsAuthenticatedAndPasswordChanged,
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
                app_permissions.IsAdmin(),
            ]

        elif self.action == "active":
            return [
                app_permissions.IsRECEPTIONIST(),
            ]

        return [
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
                app_permissions.IsAdmin(),
            ]

        elif self.action == "active":
            return [
                app_permissions.IsRECEPTIONIST(),
            ]

        return [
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
                app_permissions.IsAdmin(),
            ]
        elif self.action == "active":
            return [
                app_permissions.IsRECEPTIONIST(),
            ]
        return [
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
