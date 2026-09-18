import json
import os
import time
from datetime import date

from actstream.models import Action
from django.contrib.auth.password_validation import validate_password
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db.models import Q
from django.db.models.fields.files import FileField, ImageField
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from .models import *
from .models import Client
from .utilis import get_signed_url, get_user_totp_device
from .validators import AgeRangeOrResidentValidator, HeightOrResidentValidator


class TempFileMoverMixin:
    """
    Mixin for ModelSerializers to handle moving temporary files to their 
    permanent model field storage locations securely and uniquely.
    """
    def _move_temp_file_by_class(self, key, field_name):
        """
        Moves the temporary file using the destination Model Class field configuration.
        Returns the new relative path string if successful, otherwise None.
        """
        try:
            temp = TempFile.objects.get(key=key)
            
            # 1. Open and extract the raw binary data stream safely
            temp.file.open('rb')
            file_content = temp.file.read()
            
            # 2. Extract configuration dynamically from the serializer's target Model Meta
            model_class = self.Meta.model
            field_obj = model_class._meta.get_field(field_name)
            upload_to = field_obj.upload_to  
            
            # 3. Generate a timestamped unique filename to dodge cache & collisions
            original_raw_name = os.path.basename(temp.file.name)
            name_part, ext_part = os.path.splitext(original_raw_name)
            
            timestamp = int(time.time())
            unique_filename = f"{timestamp}_{slugify(name_part)}{ext_part}"
            new_name = f"{upload_to}/{unique_filename}"
            
            # 4. Save to final destination storage provider
            default_storage.save(new_name, ContentFile(file_content))
            temp.file.close()
            
            # 5. Clean up temporary footprint
            temp.file.delete(save=False)
            temp.delete()
            
            return new_name
        except TempFile.DoesNotExist:
            return None
        

class ModerationSerializer(serializers.ModelSerializer):
    proposed_data = serializers.SerializerMethodField()
    model_type = (
        serializers.SerializerMethodField()
    )  # Add a custom field for model type
    created_by = serializers.CharField(read_only=True, source="created_by.username")
    name = serializers.SerializerMethodField()

    class Meta:
        model = Moderation
        fields = [
            "id",
            "name",
            "content_type",
            "content_type_id",
            "object_id",
            "proposed_data",
            "created_by",
            "status",
            "created_at",
            "updated_at",
            "model_type",
        ]

    def get_model_type(self, obj):
        """
        Returns the name of the model associated with the moderation object.
        """
        return (
            obj.content_type.model_class().__name__.lower()
        )  # Return model name in lowercase

    def get_name(self, obj):
        # Return the string representation of the related object
        return str(obj.content_object) if obj.content_object else None

    def get_proposed_data(self, obj):
        model_class = obj.content_type.model_class()
        proposed_data = obj.proposed_data

        changes = {}

        # Iterate over proposed data fields and compare with the original data
        for field, value in proposed_data.items():
            # Get the field definition
            field_obj = model_class._meta.get_field(field)
            old_value = value[1]
            new_value = value[0]

            ## value[1] is the original value, value[0] is the proposed value

            # Add to the changes dictionary if there's a difference
            # Skip unchanged fields (including dates and any other fields)
            if old_value == new_value:
                continue

            # Get the original value for comparison if the original instance exists
            if isinstance(field_obj, (FileField, ImageField)):
                # Extract the file URL or None if no file is present
                old_value = get_signed_url(old_value) if old_value else None
                new_value = get_signed_url(new_value) if new_value else None

            # Handle ForeignKey fields
            elif isinstance(field_obj, models.ForeignKey):

                try:
                    related_instance = field_obj.related_model.objects.get(id=old_value)
                    old_value = str(
                        related_instance
                    )  # Use the string representation of the new related instance
                except field_obj.related_model.DoesNotExist:
                    old_value = None

                try:
                    related_instance = field_obj.related_model.objects.get(id=new_value)
                    new_value = str(
                        related_instance
                    )  # Use the string representation of the new related instance
                except field_obj.related_model.DoesNotExist:
                    new_value = None

            # Handle fields with choices
            elif hasattr(field_obj, "choices") and field_obj.choices:
                choices_dict = dict(field_obj.choices)
                old_value = choices_dict.get(old_value)
                new_value = choices_dict.get(new_value)

            # Get the field type
            field_type = field_obj.get_internal_type()

            changes[field] = {
                "original": old_value,
                "proposed": new_value,
                "field_type": field_type,  # Add the field type
                "verbose_name": field_obj.verbose_name,  # Add verbose_name to changes
            }

        return changes


class ActionSerializer(serializers.ModelSerializer):
    actor = serializers.CharField(
        read_only=True,
    )
    target = serializers.CharField(
        read_only=True,
    )
    action_object = serializers.CharField(
        read_only=True,
    )
    target_url = serializers.SerializerMethodField()
    timesince = serializers.SerializerMethodField(read_only=True)
    data = serializers.SerializerMethodField()

    class Meta:
        model = Action
        fields = (
            "id",
            "actor",
            "verb",
            "action_object",
            "target",
            "public",
            "description",
            "timesince",
            "timestamp",
            "target_url",
            "data",
        )

    def get_timesince(self, obj):
        return obj.timesince()

    def get_data(self, obj):
        # This converts the string to an object before it ever leaves Django
        if isinstance(obj.data, str):
            return json.loads(obj.data)
        return obj.data

    def get_target_url(self, obj):
        if isinstance(
            obj.target, Client
        ):  # Replace 'Client' with your actual client model
            return (
                "/client/detail/%s/" % obj.target.pk
            )  # Replace with your actual URL name
        return ""


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=False,
        validators=[validate_password],
    )
    password2 = serializers.CharField(
        write_only=True, required=False, label="تأكيد كلمة المرور"
    )

    # Efficiently get name and roles
    full_name = serializers.ReadOnlyField(source="get_full_name")
    role_display = serializers.CharField(source="get_role_display", read_only=True)
    two_step_ver = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "mobile",
            "role",
            "role_display",
            "is_active",
            "password",
            "password2",
            "two_step_ver",
            "last_login",
            "date_joined",
            "must_change_password",
        )
        extra_kwargs = {
            "first_name": {"required": True},
            "last_name": {"required": True},
        }

    def get_two_step_ver(self, obj):
        return get_user_totp_device(self, obj) is not None

    def validate(self, attrs):
        password = attrs.get("password")
        password2 = attrs.get("password2")

        # Only validate matching if a password is being set
        if password or password2:
            if password != password2:
                raise serializers.ValidationError(
                    {"password": _("كلمة السر غير متطابقة")}
                )

        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        validated_data.pop("password2")  # Not needed for model

        user = User.objects.create_user(**validated_data)
        if password:
            user.set_password(password)
            # We also set the requirement to change password on first login
            user.must_change_password = True
            user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        validated_data.pop("password2", None)

        user = super().update(instance, validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user


class ClientSerializer(TempFileMoverMixin, serializers.ModelSerializer):
    
    photo_key = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    passport_key = serializers.UUIDField(write_only=True, required=False, allow_null=True)

    passport_no = serializers.CharField(
        validators=[
            UniqueValidator(
                queryset=Client.objects.all(), message="هذا الجواز موجود مسبقاً"
            )
        ]
    )
    reports = serializers.StringRelatedField(many=True, read_only=True)
    heights = serializers.StringRelatedField(many=True, read_only=True)
    reports_count = serializers.SerializerMethodField(read_only=True)
    reports_issues_count = serializers.SerializerMethodField(read_only=True)
    normalized_name = serializers.CharField(read_only=True)

    office_name = serializers.ReadOnlyField(source="office.name", default=None)
    agent_name = serializers.ReadOnlyField(source="agent.name", default=None)
    occupation_name = serializers.ReadOnlyField(
        source="occupation_ref.name", default=None
    )

    marital_status_display = serializers.CharField(
        source="get_marital_status_display", read_only=True
    )
    nationality_display = serializers.CharField(
        source="get_nationality_display", read_only=True
    )

    occupation_ref = serializers.PrimaryKeyRelatedField(
        queryset=Occupation.objects.all(),
        required=True,
        error_messages={"required": "هذا الحقل مطلوب.", "null": "هذا الحقل مطلوب."},
    )

    class Meta:
        model = Client
        fields = [
            "id",
            "name",
            "name_en",
            "height",
            "normalized_name",
            "mobile",
            "passport_no",
            "dob",
            "date_of_issue",
            "place_of_issue",
            "nationality",
            "marital_status",
            "occupation",
            "reports",
            "heights",
            "created_by",
            "status",
            "reports_count",
            "reports_issues_count",
            "last_report_date",
            "photo",
            "passport",
            "application_no",
            "letter_no",
            "letter_date",
            "created",
            "notes",
            "has_active_internal_note",
            "office",
            "occupation_ref",
            "occupation_name",
            "agent",
            "office_name",
            "agent_name",
            "moderation_status",
            "marital_status_display",
            "nationality_display",
            
            # Temporary fields for file handling
            'photo_key',
            'passport_key',
        ]
        read_only_fields = [
            "moderation_status",
            "last_report_date",
            "height",
            "has_active_internal_note",
        ]

        validators = [AgeRangeOrResidentValidator()]

       
    def get_reports_count(self, obj):
        return obj.reports.count()

    def get_reports_issues_count(self, obj):
        return TestsIssueReport.objects.filter(report__in=obj.reports.all()).count()

    def validate(self, data):
        # 1. UNIFIED FILE HANDLING FOR BOTH CREATE AND UPDATE
        # Pop keys so view's _get_changed_fields loop doesn't crash on non-existent attributes
        photo_key = data.pop('photo_key', None)
        passport_key = data.pop('passport_key', None)

        if photo_key:
            new_photo_path = self._move_temp_file_by_class(photo_key, 'photo')
            if new_photo_path:
                data['photo'] = new_photo_path  # Available for create OR detected by update moderation mixin

        if passport_key:
            new_passport_path = self._move_temp_file_by_class(passport_key, 'passport')
            if new_passport_path:
                data['passport'] = new_passport_path  # Available for create OR detected by update moderation mixin
                
        # insure at least one of the name fields is provided (either in incoming data or existing instance)
        name = data.get("name") or getattr(self.instance, "name", None)
        name_en = data.get("name_en") or getattr(self.instance, "name_en", None)

        if not name and not name_en:
            raise serializers.ValidationError(
                {"name": ["يجب إدخال الاسم بالعربي أو الإنجليزي على الأقل"]},
            )

        # If this requires checking a related object or complex logic:
        if self.is_client_blocked(data):
            raise serializers.ValidationError({"detail": "العميل محظور"})

        return data

    def is_client_blocked(self, attrs):
        """
        Check if the name OR the passport belong to ANY blocked client (status=0).
        """
        name = attrs.get("name", getattr(self.instance, "name", None))
        passport_no = attrs.get(
            "passport_no", getattr(self.instance, "passport_no", None)
        )

        if not name and not passport_no:
            return False

        # check if (Name matches OR Passport matches)
        blocked_exists = Client.objects.filter(
            Q(name=name) | Q(passport_no=passport_no), status=0
        ).exists()

        return blocked_exists 

class ClientStatisticSerializer(serializers.ModelSerializer):
    index = serializers.SerializerMethodField()

    class Meta:
        model = Client
        fields = [
            "index",
            "id",
            "name",
            "name_en",
            "mobile",
            "passport_no",
            "dob",
            "created",
            "moderation_status",
        ]
        read_only = True  # Makes all fields read-only

    def get_index(self, obj):
        if hasattr(self, "_index"):
            self._index += 1
        else:
            self._index = self.context.get("index_offset", 1)
        return self._index


class ClientListSerializer(serializers.ModelSerializer):

    normalized_name = serializers.CharField(read_only=True)

    office_name = serializers.CharField(read_only=True, source="office.name")
    agent_name = serializers.CharField(read_only=True, source="agent.name")
    occupation_name = serializers.CharField(
        read_only=True, source="occupation_ref.name"
    )

    class Meta:
        model = Client
        fields = [
            "id",
            "name",
            "name_en",
            "normalized_name",
            "mobile",
            "passport_no",
            "dob",
            "date_of_issue",
            "place_of_issue",
            "nationality",
            "marital_status",
            "occupation",
            "created_by",
            "status",
            "photo",
            "application_no",
            "letter_no",
            "letter_date",
            "created",
            "notes",
            "has_active_internal_note",
            "office",
            "agent",
            "office_name",
            "agent_name",
            "occupation_ref",
            "occupation_name",
            "last_report_date",
            "moderation_status",
        ]
        read_only_fields = [
            "moderation_status",
            "last_report_date",
            "has_active_internal_note",
        ]


class ClientHeightSerializer(serializers.ModelSerializer):
    blood_test_uid = serializers.CharField(required=False, read_only=True)
    client_name = serializers.SerializerMethodField()
    created = serializers.SerializerMethodField()

    class Meta:
        model = ClientHeight
        fields = [
            "id",
            "height",
            "client",
            "client_name",
            "created_by",
            "created",
            "blood_test_uid",
            "has_report",
        ]

    validators = [HeightOrResidentValidator()]
    
    def get_client_name(self, obj):
        if obj.client:
            return (
                obj.client.name if obj.client.name else obj.client.name_en
            )  # Assuming 'name' is the field representing the client's name in your Client model
        return "N.A."

    def get_created(self, obj):
        return obj.created

    def validate(self, data):
        # 1. Get the client from incoming data OR existing instance
        client = data.get("client", getattr(self.instance, "client", None))

        if not client:
            return data

        # 2. Blocked Client Check (Status 0)
        if client.status == 0:
            error_msg = (
                _("لا يمكنك انشاء عينة لعميل محظور!")
                if not self.instance
                else _("لا يمكنك تعديل عينة لعميل محظور!")
            )
            raise serializers.ValidationError({"detail": error_msg})

        # 3. One Sample Per Day Check (Only for NEW creations)
        if not self.instance:
            today = date.today()
            exists = ClientHeight.objects.filter(
                client=client, created__date=today
            ).exists()

            if exists:
                raise serializers.ValidationError(
                    {"detail": _("تم اخذ عينة للعميل بالفعل!")}
                )

        return data


class TestsIssueReportSerializer(serializers.ModelSerializer):
    issue_uid = serializers.IntegerField(read_only=True)
    random_pin = serializers.IntegerField(read_only=True)

    # Static info derived from the instance
    qr_code = serializers.SerializerMethodField()
    doctor = serializers.SerializerMethodField()
    created = serializers.SerializerMethodField()

    report_data = serializers.SerializerMethodField()

    class Meta:
        model = TestsIssueReport
        fields = [
            "id",
            "issue_uid",
            "random_pin",
            "qr_code",
            "report",
            "doctor",
            "created",
            "status",
            "client_data",
            "report_data",
            "is_english",
        ]

    def get_report_data(self, obj):
        return ReportSerializer(obj.report).data

    def get_created(self, obj):
        return obj.created.date() if obj.created else None

    def get_qr_code(self, obj):
        return f"{settings.REPORT_URL}{obj.issue_uid}"

    def get_doctor(self, obj):
        doc = obj.report.report_doctor
        return {"first_name": doc.first_name, "last_name": doc.last_name}

    def validate(self, attrs):
        if not self.instance:
            self._run_business_rules(attrs)
        return attrs

    def _run_business_rules(self, attrs):
        report = attrs.get("report")
        if not report:
            return

        client = report.report_client
        is_english = attrs.get("is_english", False)

        # 1. Blocked Status
        if client.status == 0:
            raise serializers.ValidationError(
                {"detail": "لا يمكنك انشاء تقرير لعميل محظور!"}
            )

        # 2. Required Client Fields (Photo, Mobile, DOB)
        self._validate_core_profile(client)

        # 3. Office/Agent Details (Skip if English report)
        if report and not is_english:
            self._validate_office_details(report.report_client)

        # 5. Moderation Checks (Status 0 means pending/rejected)
        if client.moderation_status == 0:
            raise serializers.ValidationError(
                {"detail": "يجب مراجعة التعديلات على العميل اولا!"}
            )
        if report.moderation_status == 0:
            raise serializers.ValidationError(
                {"detail": "يجب مراجعة التعديلات على الفحص اولا!"}
            )

        # 6. Internal Notes (Status 1 means active note/warning)
        if InternalNote.objects.filter(client=client, status=1).exists():
            raise serializers.ValidationError(
                {"detail": "يجب انهاء جميع الملاحظات على العميل اولا!"}
            )

    def _validate_core_profile(self, client):
        """Ensures Photo, Mobile, and DOB are present."""
        core_fields = ["photo", "mobile", "dob"]
        missing_labels = [
            str(client._meta.get_field(f).verbose_name)
            for f in core_fields
            if not getattr(client, f)
        ]

        if missing_labels:
            missing_str = "، ".join(missing_labels)
            raise serializers.ValidationError(
                {"detail": f"بيانات العميل غير مكتملة. يرجى إضافة: ({missing_str})"}
            )

    def _validate_office_details(self, client):
        """
        Ensures that if one office/agent field is filled, all are filled.
        Uses model verbose names for dynamic error messaging.
        """
        check_fields = ["application_no", "letter_no", "letter_date", "office", "agent"]

        filled_values = [getattr(client, f) for f in check_fields]
        filled_count = len([v for v in filled_values if v])

        # Logic: If some are filled, but not all
        if 0 < filled_count < len(check_fields):
            missing_labels = [
                str(client._meta.get_field(f).verbose_name)
                for f in check_fields
                if not getattr(client, f)
            ]

            missing_str = "، ".join(missing_labels)
            raise serializers.ValidationError(
                {
                    "detail": f"لقد قمت بإدخال بعض بيانات المكتب/الوكيل. يرجى إكمال الحقول التالية: ({missing_str})"
                }
            )

    def to_representation(self, instance):
        ret = super().to_representation(instance)

        # 2. Process Client Data Snapshot
        client_data = ret.get("client_data", {})

        # only for english occupation
        is_eng = (
            self.context.get("request")
            and self.context["request"].GET.get("is_english") == "true"
        )

        # Define clean-up and mapping logic
        self._cleanup_client_data(client_data)
        self._map_choice_fields(client_data)

        if is_eng:
            self._resolve_occupation_en(client_data)

        # 3. Handle signed URL for the snapshot photo
        if client_data.get("photo"):
            client_data["photo"] = get_signed_url(client_data["photo"])

        ret["client_data"] = client_data
        return ret

    def _cleanup_client_data(self, data):
        exclude = [
            "reports",
            "created",
            "created_by",
            "heights",
            "id",
            "moderation_status",
        ]
        for key in exclude:
            data.pop(key, None)

    def _map_choice_fields(self, data):
        # Map nationality, marital status, etc using dict.get()
        data["nationality"] = dict(COUNTRIES).get(
            data.get("nationality"), data.get("nationality")
        )
        data["marital_status"] = dict(marital_status_CHOICES).get(
            data.get("marital_status")
        )
        
        # get place if issue if its among the choices
        place_of_issue = dict(place_of_issue_CHOICES).get(data.get("place_of_issue"))
        # if place_of_issue is "other"
        if not place_of_issue:
            place_of_issue = data.get("place_of_issue")  
        data["place_of_issue"] = place_of_issue

    def _resolve_occupation_en(self, data):
        occ_id = data.get("occupation_ref")
        if occ_id:
            occ = Occupation.objects.filter(pk=occ_id).first()
            if occ:
                data["occupation_name"] = occ.name_en or occ.name


# view the report result externally
class IssueOutSerializer(serializers.ModelSerializer):
    """
    Public-facing serializer.
    Only exposes non-sensitive snapshot data for external verification.
    """
    client_photo = serializers.ReadOnlyField(source="client_data.photo")
    client_name = serializers.ReadOnlyField(source="client_data.name")
    client_name_en = serializers.ReadOnlyField(source="client_data.name_en")
    client_mobile = serializers.ReadOnlyField(source="client_data.mobile")
    report_date = serializers.ReadOnlyField(source="report.report_date")
    office_name = serializers.ReadOnlyField(source="client_data.office_name")
    
    client_passport_no_out = serializers.SerializerMethodField()
    application_no_out = serializers.SerializerMethodField()
    occupation_name = serializers.SerializerMethodField()

    class Meta:
        model = TestsIssueReport
        fields = [
            "client_name",
            "client_name_en",
            "client_mobile",
            "report_date",
            "office_name",
            "application_no_out",
            "client_passport_no_out",
            "client_photo",
            "is_english",
            "occupation_name",
        ]

    def get_application_no_out(self, obj):
        # Pull from the JSONField snapshot
        cd = obj.client_data or {}
        num = cd.get("application_no", "")
        return self._mask_number(num)

    def get_client_passport_no_out(self, obj):
        # Pull from the JSONField snapshot
        cd = obj.client_data or {}
        num = cd.get("passport_no", "")
        return self._mask_middle(num)
               
    def get_occupation_name(self, obj):
        cd = obj.client_data or {}
        return cd.get("occupation_name") or cd.get("occupation", "")

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        client_data = ret.get("client_data", {})
        # Force photo to empty
        if ret["client_photo"]:
            ret["client_photo"] = get_signed_url(ret["client_photo"])
        # ret["client_photo"] = ""
        return ret

    def _mask_number(self, num):
        """Utility to hide all but the last 4 digits."""
        num_str = str(num)
        if len(num_str) <= 4:
            return num_str
        return "X" * (len(num_str) - 4) + num_str[-4:]

    def _mask_middle(self, num):
        """Utility to hide all but the first 2 and last 2 digits."""
        num_str = str(num)
        if len(num_str) <= 4:
            return num_str
        
        # Calculate how many X's we need for the middle
        mask_length = len(num_str) - 4
        return num_str[:2] + ("X" * mask_length) + num_str[-2:]
    
    
class IssueLookupSerializer(serializers.Serializer):
    pin = serializers.CharField(write_only=True)
    issue_uid = serializers.CharField(write_only=True)

    def validate(self, attrs):
        pin = attrs.get("pin")
        uid = attrs.get("issue_uid")

        # Centralized lookup logic
        try:
            # We look for the issue and ensure it's not status 0 (blocked)
            issue = TestsIssueReport.objects.exclude(status=0).get(
                issue_uid=uid, random_pin=pin
            )
            a = issue
        except TestsIssueReport.DoesNotExist:
            # This is the exact error message you wanted
            raise serializers.ValidationError({"detail": "الكود او رمز التحقق خاطئ!"})

        # Attach the found object to the serializer context
        # so the ViewSet can grab it easily
        self.context["issue_instance"] = issue
        return attrs


class IssueListSerializer(serializers.ModelSerializer):
    created = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TestsIssueReport
        fields = ["id", "issue_uid", "created", "random_pin", "status", "is_english"]

    def get_created(self, obj):
        return obj.created.date()


class ReportSerializer(TempFileMoverMixin,serializers.ModelSerializer):
    report_uid = serializers.CharField(required=False, read_only=True)
    reports_issues = IssueListSerializer(many=True, read_only=True)

    sample_data = serializers.SerializerMethodField(read_only=True)
    height_blood_sample_uid = serializers.CharField(read_only=True, required=False)

    attachment_key = serializers.CharField(write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = Report
        fields = [
            "id",
            "report_uid",
            "height_blood_client",
            "report_client",
            "report_date",
            "history_of_respiratory_diseases",
            "mental_illnesses",
            "right_eye",
            "left_eye",
            "other_eyes_illnesses",
            "hearing",
            "chest_xray",
            "ecg",
            "clinical_examination_of_lungs",
            "abdominal_clinical_examination",
            "clinical_examination_of_limbs",
            "clinical_examination_of_skin",
            "blood_pressure",
            "general_examination_notes",
            "general_urine_examination",
            "sugar",
            "albumin",
            "general_stool_examination",
            "worms",
            "bacteria",
            "v_cholera",
            "hiv",
            "hbsag",
            "hcv",
            "vdrl",
            "mps",
            "b_sugar",
            "b_urea",
            "tbs",
            "lab_tests_notes",
            "result",
            "created_by",
            "status",
            "reports_issues",
            "attachment",
            "sample_data",
            "moderation_status",
            "height_blood_sample_uid",
            "attachment_key",
        ]
        read_only_fields = ["moderation_status"]

    def get_sample_data(self, obj):
        return ClientHeightSerializer(obj.height_blood_client).data

    
       
    def validate(self, attrs):
        
        attachment_key = attrs.pop('attachment_key', None)
        
        if attachment_key:
            new_attachment_path = self._move_temp_file_by_class(attachment_key, 'attachment')
            if new_attachment_path:
                attrs['attachment'] = new_attachment_path
                
                
        # 1. Resolve objects and check existence (Creation only)
        if not self.instance:
            attrs = self._validate_new_report(attrs)

        # 2. Check Client Status (Creation & Update)
        self._check_client_status(attrs)

        # 3. Handle Permission-based field restrictions
        attrs = self._handle_date_permissions(attrs)

        return attrs

    def _validate_new_report(self, attrs):
        """Logic specific to creating a new report."""
        uid = attrs.get("height_blood_sample_uid") or self.initial_data.get(
            "height_blood_sample_uid"
        )
        if not uid:
            raise serializers.ValidationError(
                {"height_blood_sample_uid": _("هذا الحقل مطلوب")}
            )

        try:
            blood_sample = ClientHeight.objects.select_related("client").get(
                blood_test_uid=uid
            )
        except ClientHeight.DoesNotExist:
            raise serializers.ValidationError(
                {"height_blood_sample_uid": _("العينة غير موجودة")}
            )

        if Report.objects.filter(height_blood_client=blood_sample).exists():
            raise serializers.ValidationError(
                {"detail": _("يوجد بالفعل فحص لنفس هذه العينة!")}
            )

        # Set resolved relations
        attrs["height_blood_client"] = blood_sample
        attrs["report_client"] = blood_sample.client
        attrs["report_doctor"] = self.context["request"].user
        return attrs

    def _check_client_status(self, attrs):
        """Ensure the client isn't blocked."""
        client = attrs.get(
            "report_client", getattr(self.instance, "report_client", None)
        )
        if client and client.status == 0:
            raise serializers.ValidationError(
                {"detail": _("لا يمكنك التعامل مع عميل محظور!")}
            )

    def _handle_date_permissions(self, attrs):
        """Restrict report_date editing based on your User model roles."""
        user = self.context["request"].user

        # ADMINs and DOCTORs are "privileged"
        # check the .role attribute exactly like your permission classes do
        is_privileged = user.role in [User.ADMIN, User.DOCTOR]

        if not is_privileged:
            if not self.instance:
                # On Create: Regular users (LAB/RECEPTIONIST) get the sample's date
                if "height_blood_client" in attrs:
                    attrs["report_date"] = attrs["height_blood_client"].created.date()
            else:
                # On Update: Regular users cannot change the report_date
                attrs.pop("report_date", None)

        return attrs


class InternalNoteSerializer(serializers.ModelSerializer):
    created_by = serializers.CharField(read_only=True, source="created_by.username")

    class Meta:
        model = InternalNote
        fields = ("id", "created", "status", "note", "created_by", "client")


class OfficeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Office
        fields = ["id", "name", "status"]


class AgentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Agent
        fields = ["id", "name", "status"]


class OccupationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Occupation
        fields = ["id", "name", "name_en", "status"]
