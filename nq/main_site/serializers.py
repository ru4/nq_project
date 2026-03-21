import json

from actstream.models import Action
from django.contrib.auth.password_validation import validate_password
from django.core import serializers as djs
from rest_framework import serializers


from .models import *
from .models import Client
from .utilis import get_signed_url, get_user_totp_device
from django.db.models.fields.files import FileField, ImageField
from django.db.models.fields import DateField, DateTimeField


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
        write_only=True, required=True, validators=[validate_password]
    )
    password2 = serializers.CharField(write_only=True, required=True)
    two_step_ver = serializers.SerializerMethodField(read_only=True)
    role_display = serializers.SerializerMethodField(read_only=True)
    name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "mobile",
            "username",
            "role",
            "role_display",
            "is_active",
            "password",
            "password2",
            "email",
            "first_name",
            "last_name",
            "two_step_ver",
            "last_login",
            "date_joined",
            "name",
            "must_change_password",
        )
        extra_kwargs = {
            "first_name": {"required": True},
            "last_name": {"required": True},
        }

    def get_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"

    def get_role_display(self, obj):
        return obj.get_role_display()

    def get_two_step_ver(self, obj):
        device = get_user_totp_device(self, obj)
        return True if device else False


class ClientSerializer(serializers.ModelSerializer):
    reports = serializers.StringRelatedField(many=True, read_only=True)
    heights = serializers.StringRelatedField(many=True, read_only=True)
    reports_count = serializers.SerializerMethodField(read_only=True)
    reports_issues_count = serializers.SerializerMethodField(read_only=True)
    normalized_name = serializers.CharField(read_only=True)

    office_name = serializers.CharField(read_only=True, source="office.name")
    agent_name = serializers.CharField(read_only=True, source="agent.name")
    occupation_name = serializers.CharField(
        read_only=True, source="occupation_ref.name"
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
        ]
        read_only_fields = [
            "moderation_status",
            "last_report_date",
            "height",
            "has_active_internal_note",
        ]

        extra_kwargs = {
            "passport_no": {"validators": []},
        }

    def get_reports_count(self, obj):
        return obj.reports.count()

    def get_reports_issues_count(self, obj):
        return TestsIssueReport.objects.filter(report__in=obj.reports.all()).count()

    def validate(self, data):
        name = data.get("name") or getattr(self.instance, "name", None)
        name_en = data.get("name_en") or getattr(self.instance, "name_en", None)

        if not name and not name_en:
            raise serializers.ValidationError(
                {"name": ["يجب إدخال الاسم بالعربي أو الإنجليزي على الأقل"]},
            )
        return data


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

    def get_client_name(self, obj):
        if obj.client:
            return (
                obj.client.name if obj.client.name else obj.client.name_en
            )  # Assuming 'name' is the field representing the client's name in your Client model
        return "N.A."

    def get_created(self, obj):
        return obj.created.date()


class TestsIssueReportSerializer(serializers.ModelSerializer):
    issue_uid = serializers.IntegerField(required=False, read_only=True)
    random_pin = serializers.IntegerField(required=False, read_only=True)

    report_data = serializers.SerializerMethodField(read_only=True)
    created = serializers.SerializerMethodField(read_only=True)
    doctor = serializers.SerializerMethodField(read_only=True)
    qr_code = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TestsIssueReport
        fields = [
            "id",
            "issue_uid",
            "random_pin",
            "qr_code",
            "report_data",
            "report",
            "doctor",
            "created",
            "status",
            "client_data",
            "is_english",
        ]

    def get_report_data(self, obj):
        data = djs.serialize("json", [obj.report], ensure_ascii=False)
        return json.loads(data)[0]["fields"]

    def get_qr_code(self, obj):
        data = "%s%s" % (settings.REPORT_URL, str(obj.issue_uid))
        return data

    def get_doctor(self, obj):
        # data = djs.serialize('json', [obj.report.report_doctor2], ensure_ascii=False)
        return {
            "first_name": obj.report.report_doctor2.first_name,
            "last_name": obj.report.report_doctor2.last_name,
        }

    def get_created(self, obj):
        return obj.created.date()

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        client_data = representation.get("client_data", {})
        # check if english was requested
        request = self.context.get("request")
        is_english = request and request.GET.get("is_english") == "true"

        keys_to_exclude = [
            "reports",
            "created",
            "created_by",
            "heights",
            "id",
            "moderation_status",
            "normalized_name",
            "reports_count",
            "reports_issues_count",
            "status",
        ]

        filtered_client_data = {
            key: value
            for key, value in client_data.items()
            if key not in keys_to_exclude
        }

        # Map nationality code to country name
        country_dict = dict(COUNTRIES)
        nationality_code = filtered_client_data.get("nationality")
        if nationality_code in country_dict:
            filtered_client_data["nationality"] = country_dict[nationality_code]

        # Map marital status code to display name
        marital_status_dict = dict(marital_status_CHOICES)
        marital_status_code = filtered_client_data.get("marital_status")
        if (
            marital_status_code is not None
            and marital_status_code in marital_status_dict
        ):
            filtered_client_data["marital_status"] = marital_status_dict[
                marital_status_code
            ]

        # Map place of issue code to display name
        place_of_issue_dict = dict(place_of_issue_CHOICES)
        place_of_issue_code = filtered_client_data.get("place_of_issue")
        if place_of_issue_code in place_of_issue_dict:
            filtered_client_data["place_of_issue"] = place_of_issue_dict[
                place_of_issue_code
            ]

        # resolve english occupation name if requested
        if is_english:
            occupation_ref_id = filtered_client_data.get("occupation_ref")
            if occupation_ref_id:
                try:
                    occupation = Occupation.objects.get(pk=occupation_ref_id)
                    filtered_client_data["occupation_name"] = (
                        occupation.name_en or occupation.name
                    )
                except Occupation.DoesNotExist:
                    pass

        filtered_client_data["photo"] = get_signed_url(
            filtered_client_data.get("photo")
        )

        representation["client_data"] = filtered_client_data

        return representation


# view the report result externally
class IssueOutSerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField(read_only=True)
    client_name_en = serializers.SerializerMethodField(read_only=True)
    client_photo = serializers.SerializerMethodField(read_only=True)
    client_mobile = serializers.SerializerMethodField(read_only=True)
    report_date = serializers.SerializerMethodField(read_only=True)
    office_name = serializers.SerializerMethodField(read_only=True)
    occupation_name = serializers.SerializerMethodField(read_only=True)
    application_no_out = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TestsIssueReport
        fields = [
            "client_name",
            "client_name_en",
            "client_photo",
            "client_mobile",
            "report_date",
            "office_name",
            "occupation_name",
            "application_no_out",
            "is_english",
        ]

    def get_client_name(self, obj):
        return obj.client_data.get("name", "")

    def get_client_name_en(self, obj):
        return obj.client_data.get("name_en", "")

    def get_client_photo(self, obj):
        # return obj.client_data["photo"]
        return ""

    def get_client_mobile(self, obj):
        return obj.client_data["mobile"]

    def get_report_date(self, obj):
        return obj.report.report_date

    def get_office_name(self, obj):
        return obj.client_data.get("office_name", "")

    def get_occupation_name(self, obj):
        try:
            return obj.client_data.get("occupation_name", "")
        except KeyError:
            return obj.client_data.get("occupation", "")

    def get_application_no_out(self, obj):
        return self.mask_number(obj.client_data.get("application_no") or "")

    def mask_number(self, num):
        num_str = str(num)
        return "X" * (len(num_str) - 4) + num_str[-4:]


class IssueListSerializer(serializers.ModelSerializer):
    created = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TestsIssueReport
        fields = ["id", "issue_uid", "created", "random_pin", "status", "is_english"]

    def get_created(self, obj):
        return obj.created.date()


class ReportSerializer(serializers.ModelSerializer):
    report_uid = serializers.CharField(required=False, read_only=True)
    reports_issues = IssueListSerializer(many=True, read_only=True)
    # report_client = serializers.IntegerField(required=False)

    sample_data = serializers.SerializerMethodField(read_only=True)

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
        ]
        read_only_fields = ["moderation_status"]

    def get_sample_data(self, obj):
        return ClientHeightSerializer(obj.height_blood_client).data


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
