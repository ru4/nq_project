import json

from actstream.models import Action
from django.contrib.auth.password_validation import validate_password
from django.core import serializers as djs
from django_countries.serializers import CountryFieldMixin
from moderation import moderation
from rest_framework import serializers

from .models import *
from .models import Client
from .utilis import get_user_totp_device, get_changes_between_models


class ModeratedObjectSerializer(serializers.ModelSerializer):
    content_type = serializers.SerializerMethodField(read_only=True)
    status = serializers.SerializerMethodField(read_only=True)
    change_list = serializers.SerializerMethodField(read_only=True)
    modified_by = serializers.CharField(read_only=True, source="changed_object.modified_by")
    by = serializers.CharField(read_only=True, source="by.username")

    class Meta:
        model = ModeratedObject
        fields = ('id', 'changed_object', 'content_type', 'status', 'modified_by', 'by', 'updated', 'change_list')

    def get_change_list(self, obj):
        moderated_object = ModeratedObject.objects.get(pk=obj.id)
        changed_obj = moderated_object.changed_object

        moderator = moderation.get_moderator(changed_obj.__class__)

        old_object = moderated_object.get_object_for_this_type()
        new_object = changed_obj

        changes = get_changes_between_models(
            old_object,
            new_object,
            moderator.fields_exclude + ['normalized_name'],
            resolve_foreignkeys=moderator.resolve_foreignkeys,
        )

        return changes

    def get_content_type(self, obj):
        return str(ContentType.objects.get_for_model(obj.changed_object)).split("|")[-1].strip()

    def get_status(self, obj):
        return obj.get_status_display()


class ActionSerializer(serializers.ModelSerializer):
    actor = serializers.CharField(read_only=True, )
    target = serializers.CharField(read_only=True, )
    action_object = serializers.CharField(read_only=True, )
    target_url = serializers.SerializerMethodField()
    timesince = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Action
        fields = ('id', 'actor', 'verb', 'action_object', 'target', 'public', 'description',
                  'timesince', 'timestamp', 'target_url')

    def get_timesince(self, obj):
        return obj.timesince()

    def get_target_url(self, obj):
        if isinstance(obj.target, Client):  # Replace 'Client' with your actual client model
            return "/client/detail/%s/" % obj.target.pk  # Replace with your actual URL name
        return ''


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    two_step_ver = serializers.SerializerMethodField(read_only=True)
    role_display = serializers.SerializerMethodField(read_only=True)
    name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'mobile', 'username', 'role', 'role_display', 'is_active', 'password', 'password2',
                  'email', 'first_name', 'last_name',
                  'two_step_ver', 'last_login', 'date_joined', 'name')
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True}
        }

    def get_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"

    def get_role_display(self, obj):
        return obj.get_role_display()

    def get_two_step_ver(self, obj):
        device = get_user_totp_device(self, obj)
        return True if device else False


class ClientSerializer(CountryFieldMixin, serializers.ModelSerializer):
    reports = serializers.StringRelatedField(many=True, read_only=True)
    heights = serializers.StringRelatedField(many=True, read_only=True)
    reports_count = serializers.SerializerMethodField(read_only=True)
    reports_issues_count = serializers.SerializerMethodField(read_only=True)
    last_report_date = serializers.SerializerMethodField(read_only=True)
    normalized_name = serializers.CharField(read_only=True)

    moderation_status = serializers.IntegerField(read_only=True, source="moderated_object.status")

    last_height = serializers.SerializerMethodField(read_only=True)
    
    office_name = serializers.CharField(read_only=True, source="office.name")
    agent_name = serializers.CharField(read_only=True, source="agent.name")


    class Meta:
        model = Client
        fields = ['id', 'name', 'last_height', 'normalized_name', 'mobile', 'passport_no', 'dob', 'date_of_issue',
                  'place_of_issue',
                  'nationality', 'marital_status', 'occupation', 'reports', 'heights', 'created_by', 'status',
                  'reports_count', 'reports_issues_count', 'last_report_date', 'photo', 'moderation_status',
                  'application_no', 'letter_no', 'letter_date', 'created', 'notes',
                   'office', 'agent' ,'office_name', 'agent_name']
        
        extra_kwargs = {
            'passport_no': {'validators': []},
        }

    def get_last_height(self, obj):
        last_height = obj.heights.first()
        if last_height:
            return last_height.height
        return None

    def get_last_report_date(self, obj):
        last_report = obj.reports.order_by('-report_date').first()
        if last_report:
            return last_report.report_date.strftime('%d/%m/%Y')
        return "N.A."

    def get_reports_count(self, obj):
        return obj.reports.count()

    def get_reports_issues_count(self, obj):
        return TestsIssueReport.objects.filter(report__in=obj.reports.all()).count()

    @classmethod
    def setup_eager_loading(cls, queryset):
        # Optimize the queryset to reduce the number of queries
        # queryset = queryset.select_related('moderated_object')
        queryset = queryset.prefetch_related('reports', 'internal_notes')
        return queryset


class ClientListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['id']

    def to_representation(self, instance):
        # Fetch the last report date for each client
        last_report = instance.reports.order_by('-report_date').first()
        last_report_date = last_report.report_date.strftime('%d/%m/%Y') if last_report else "N.A."

        # Fetch the existence of active internal notes for each client
        active_notes = instance.internal_notes.filter(status=1)
        has_active_internal_note = True if active_notes else False

        # Create a custom representation
        if instance.name:
            moderation_status = instance.moderated_object.status
        else:
            moderation_status = None  # Or whatever default value you want

        representation = {
            'id': instance.id,
            'name': instance.name,
            'occupation': instance.occupation,
            'office_name': instance.office.name if instance.office else "",
            'agent_name': instance.agent.name  if instance.agent else "",
            'passport_no': instance.passport_no,
            'last_report_date': last_report_date,
            'created': instance.created,
            'photo': instance.photo.url if instance.photo else None,
            'moderation_status': moderation_status,
            'modified': instance.modified,
            'notes': instance.notes,
            'status': instance.status,
            'has_active_internal_note': has_active_internal_note
        }

        return representation

    @classmethod
    def setup_eager_loading(cls, queryset):
        # Optimize the queryset to reduce the number of queries
        # queryset = queryset.select_related('moderated_object')
        queryset = queryset.prefetch_related('reports', 'internal_notes')
        return queryset


class ClientHeightSerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField()
    created = serializers.SerializerMethodField()

    # moderation_status = serializers.IntegerField(read_only=True, source="moderated_object.status")

    class Meta:
        model = ClientHeight
        fields = ['id', 'height', 'client', 'client_name', 'created_by', 'created', 'blood_test_uid',
                  'has_report', ]

    def get_client_name(self, obj):
        if obj.client:
            return obj.client.name  # Assuming 'name' is the field representing the client's name in your Client model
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
        fields = ['id', 'issue_uid', 'random_pin', 'qr_code', 'report_data', 'report', 'doctor', 'created',
                  'status', 'client_data', ]

    def get_report_data(self, obj):
        data = djs.serialize('json', [obj.report], ensure_ascii=False)
        return json.loads(data)[0]['fields']

    def get_qr_code(self, obj):
        data = "%s%s" % (settings.SITR_URL, str(obj.issue_uid))
        return data

    def get_doctor(self, obj):
        # data = djs.serialize('json', [obj.report.report_doctor2], ensure_ascii=False)
        return {'first_name': obj.report.report_doctor2.first_name,
                'last_name': obj.report.report_doctor2.last_name}

    def get_created(self, obj):
        return obj.created.date()

    def to_representation(self, instance):
        # First, get the default representation of the instance
        representation = super().to_representation(instance)

        client_data = representation.get('client_data', {})
        keys_to_exclude = ['reports', 'created', 'created_by', 'heights', 'id', 'moderation_status',
                           'normalized_name', 'reports_count', 'reports_issues_count', 'status']

        filtered_client_data = {key: value for key, value in client_data.items() if key not in keys_to_exclude}
        representation['client_data'] = filtered_client_data

        return representation


class IssueOutSerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField(read_only=True)
    client_photo = serializers.SerializerMethodField(read_only=True)
    client_mobile = serializers.SerializerMethodField(read_only=True)
    report_date = serializers.SerializerMethodField(read_only=True)
    office_name = serializers.SerializerMethodField(read_only=True)
    application_no_out = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TestsIssueReport
        fields = ['client_name', 'client_photo', 'client_mobile', 'report_date', 'office_name', 'application_no_out']

    def get_client_name(self, obj):
        # data = djs.serialize('json', [obj.report.report_doctor2], ensure_ascii=False)
        return obj.client_data['name']

    def get_client_photo(self, obj):
        # data = djs.serialize('json', [obj.report.report_doctor2], ensure_ascii=False)
        return obj.client_data['photo']

    def get_client_mobile(self, obj):
        # data = djs.serialize('json', [obj.report.report_doctor2], ensure_ascii=False)
        return obj.client_data['mobile']

    def get_report_date(self, obj):
        # data = djs.serialize('json', [obj.report.report_doctor2], ensure_ascii=False)
        return obj.report.report_date

    def get_office_name(self, obj):
        # data = djs.serialize('json', [obj.report.report_doctor2], ensure_ascii=False)
        return obj.client_data['office_name']

    def get_application_no_out(self, obj):
        # data = djs.serialize('json', [obj.report.report_doctor2], ensure_ascii=False)
        return self.mask_number(obj.client_data['application_no'])

    def mask_number(self, num):
        num_str = str(num)
        return "X" * (len(num_str) - 4) + num_str[-4:]


class IssueListSerializer(serializers.ModelSerializer):
    created = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TestsIssueReport
        fields = ['id', 'issue_uid', 'created', 'random_pin', 'status']

    def get_created(self, obj):
        return obj.created.date()


class ReportSerializer(serializers.ModelSerializer):
    report_uid = serializers.CharField(required=False, read_only=True)
    reports_issues = IssueListSerializer(many=True, read_only=True)
    # report_client = serializers.IntegerField(required=False)

    moderation_status = serializers.IntegerField(read_only=True, source="moderated_object.status")
    sample_data = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Report
        fields = ['id', 'report_uid', 'height_blood_client',
                  'report_client', 'report_date',
                  'history_of_respiratory_diseases',
                  'mental_illnesses',
                  'right_eye', 'left_eye', 'other_eyes_illnesses', 'hearing',
                  'chest_xray', 'ecg', 'clinical_examination_of_lungs', 'abdominal_clinical_examination',
                  'clinical_examination_of_limbs', 'clinical_examination_of_skin',
                  'blood_pressure', 'general_examination_notes', 'general_urine_examination',
                  'sugar', 'albumin', 'general_stool_examination', 'worms', 'bacteria', 'v_cholera',
                  'hiv', 'hbsag', 'hcv', 'vdrl', 'mps', 'b_sugar', 'b_urea', 'tbs', 'lab_tests_notes',
                  'result', 'created_by', 'status', 'reports_issues', 'attachment', 'moderation_status',
                  'sample_data'
                  # 'client_data',
                  ]

    def get_sample_data(self, obj):
        return ClientHeightSerializer(obj.height_blood_client).data

    def to_representation(self, instance):
        # Get the original representation
        representation = super().to_representation(instance)

        # Get the height_blood_sample_uid value

        # Append the height_blood_sample_uid to the root
        representation['height_blood_sample_uid'] = representation['sample_data']['blood_test_uid']

        return representation


class InternalNoteSerializer(serializers.ModelSerializer):
    created_by = serializers.CharField(read_only=True, source="by.username")

    class Meta:
        model = InternalNote
        fields = ('id', 'created', 'status', 'note', 'created_by', 'client')


class OfficeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Office
        fields = ['id', 'name', 'status'] 


class AgentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Agent
        fields = ['id', 'name', 'status'] 


