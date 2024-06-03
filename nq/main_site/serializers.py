import json

from actstream import action
from actstream.models import Action
from django.contrib.auth.password_validation import validate_password
from django.core import serializers as djs
from django.core.exceptions import ObjectDoesNotExist, MultipleObjectsReturned
from django.db import transaction
from django.db.models import Q
from django.utils.translation import gettext_lazy as _
from django_countries.serializers import CountryFieldMixin
from moderation import moderation
from rest_framework import serializers

from .models import *
from .utilis import get_user_totp_device, get_changes_between_models, auto_approve_initial_office_details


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

    timesince = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Action
        fields = ('id', 'actor', 'verb', 'action_object', 'target', 'public', 'description',
                  'timesince', 'timestamp')

    def get_timesince(self, obj):
        return obj.timesince()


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

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        password2 = validated_data.pop('password2', None)

        if password != password2:
            raise serializers.ValidationError({
                "password": [
                    _("كلمة السر غير متطابقة")
                ]
            })

        with transaction.atomic():
            user = User.objects.create(**validated_data)
            user.set_password(password)
            user.save()
            action.send(self.context['request'].user, verb=_('created user'), target=user)

        return user

    def update(self, instance, validated_data):

        password = validated_data.pop('password', None)
        password2 = validated_data.pop('password2', None)

        if password != password2:
            raise serializers.ValidationError({
                "password": [
                    _("كلمة السر غير متطابقة")
                ]
            })

        for (key, value) in validated_data.items():
            setattr(instance, key, value)

        if password is not None:
            instance.set_password(password)

        with transaction.atomic():
            instance.save()
            action.send(self.context['request'].user, verb=_('updated user'), target=instance)

        return instance


class ClientSerializer(CountryFieldMixin, serializers.ModelSerializer):
    reports = serializers.StringRelatedField(many=True, read_only=True)
    heights = serializers.StringRelatedField(many=True, read_only=True)
    reports_count = serializers.SerializerMethodField(read_only=True)
    reports_issues_count = serializers.SerializerMethodField(read_only=True)
    last_report_date = serializers.SerializerMethodField(read_only=True)
    normalized_name = serializers.CharField(read_only=True)

    moderation_status = serializers.IntegerField(read_only=True, source="moderated_object.status")

    last_height = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Client
        fields = ['id', 'name', 'last_height', 'normalized_name', 'mobile', 'passport_no', 'dob', 'date_of_issue',
                  'place_of_issue',
                  'nationality', 'marital_status', 'occupation', 'reports', 'heights', 'created_by', 'status',
                  'reports_count', 'reports_issues_count', 'last_report_date', 'photo', 'moderation_status',
                  'application_no', 'letter_no', 'letter_date', 'office_name', 'created', 'notes']
        extra_kwargs = {
            'passport_no': {'validators': []},
        }

    def get_last_height(self, obj):
        last_height = obj.heights.first()
        if last_height:
            return last_height.height
        return None

    def get_last_report_date(self, obj):
        try:
            return obj.reports.all()[0].report_date.strftime('%Y-%m-%d')
        except:
            return "N.A."

    def get_reports_count(self, obj):
        return obj.reports.count()

    def get_reports_issues_count(self, obj):
        return TestsIssueReport.objects.filter(report__in=obj.reports.all()).count()

    def create(self, validated_data):
        try:
            Client.objects.get(passport_no=validated_data['passport_no'])
            raise serializers.ValidationError({
                "passport_no": [
                    _("already exists!")
                ]
            })

        except ObjectDoesNotExist:
            with transaction.atomic():
                client = Client.objects.create(**validated_data)
                action.send(self.context['request'].user, verb=_('created client'), target=client)
                client.moderated_object.approve(by=self.context['request'].user, reason='Created!')
            return client

    def update(self, instance, validated_data):
        try:
            Client.objects.get(~Q(id=instance.id) & Q(passport_no=validated_data['passport_no']))
            raise serializers.ValidationError({
                "passport_no": [
                    _("already exists!")
                ]
            })

        except ObjectDoesNotExist:

            with transaction.atomic():
                prev_status = instance.moderated_object.status
                instance = super().update(instance, validated_data)
                is_office_initial = auto_approve_initial_office_details(instance, self.context['request'].user,
                                                                        prev_status)
                if is_office_initial:
                    # reports = instance.reports.all()
                    # for report in reports:
                    #     report.client_data = ClientSerializer(instance).data
                    #     report_prev_status = report.moderated_object.status
                    #     report.save()
                    #     if report_prev_status != MODERATION_STATUS_PENDING:
                    #         report.moderated_object.approve(by=self.context['request'].user,
                    #                                         reason='Added initial office details!')

                    action.send(self.context['request'].user, verb=_('add initial office details to client'),
                                target=instance)

                else:
                    action.send(self.context['request'].user, verb=_('updated client'), target=instance)

                return instance

        except MultipleObjectsReturned:
            raise serializers.ValidationError({
                "passport_no": [
                    _("already exists with more than one clients!")
                ]
            })


class ClientHeightSerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField()
    created = serializers.SerializerMethodField()

    # moderation_status = serializers.IntegerField(read_only=True, source="moderated_object.status")

    class Meta:
        model = ClientHeight
        fields = ['id', 'height', 'client', 'client_name', 'created_by', 'created', 'qr_code', 'blood_test_uid',
                  'has_report', ]

    def get_client_name(self, obj):
        if obj.client:
            return obj.client.name  # Assuming 'name' is the field representing the client's name in your Client model
        return "N.A."

    def get_created(self, obj):
        return obj.created.date()

    def create(self, validated_data):
        with transaction.atomic():
            client = validated_data.get('client')

            # # Generate QR code
            # data_to_encode = client.client_uid
            # qr_code_file = utilis.generate_qr_code(data_to_encode)
            #
            # # Save the QR code file to the model instance
            # validated_data['qr_code'] = qr_code_file

            # Send the action signal

            # Call the super method to create the ClientHeight instance
            instance = super().create(validated_data)
            # action.send(self.context['request'].user, verb=_('took blood sample'), target=instance)

            action.send(self.context['request'].user, verb=_('took blood sample'), action_object=instance,
                        target=client)

        return instance

    def update(self, instance, validated_data):
        with transaction.atomic():
            action.send(self.context['request'].user, verb=_('updated height'), target=instance)
            return super().update(instance=instance, validated_data=validated_data)


# class DoctorSerializer(serializers.ModelSerializer):
#     moderation_status = serializers.IntegerField(read_only=True, source="moderated_object.status")
#
#     class Meta:
#         model = Doctor
#         fields = ['id', 'name', 'title', 'created_by', 'status', 'moderation_status']
#
#     def create(self, validated_data):
#         with transaction.atomic():
#             doctor = Doctor.objects.create(**validated_data)
#             action.send(self.context['request'].user, verb=_('created doctor'), target=doctor)
#             doctor.moderated_object.approve(by=self.context['request'].user, reason='Created!')
#         return doctor
#
#     def update(self, instance, validated_data):
#         with transaction.atomic():
#             action.send(self.context['request'].user, verb=_('updated doctor'), target=instance)
#             return super().update(instance=instance, validated_data=validated_data)


class TestsIssueReportSerializer(serializers.ModelSerializer):
    issue_uid = serializers.IntegerField(required=False, read_only=True)
    random_pin = serializers.IntegerField(required=False, read_only=True)

    report_data = serializers.SerializerMethodField(read_only=True)
    created = serializers.SerializerMethodField(read_only=True)
    doctor = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TestsIssueReport
        fields = ['id', 'issue_uid', 'random_pin', 'qr_code', 'report_data', 'report', 'doctor', 'created',
                  'status', 'client_data', ]

    def get_report_data(self, obj):
        data = djs.serialize('json', [obj.report], ensure_ascii=False)
        return json.loads(data)[0]['fields']

    def get_doctor(self, obj):
        # data = djs.serialize('json', [obj.report.report_doctor2], ensure_ascii=False)
        return {'first_name': obj.report.report_doctor2.first_name,
                'last_name': obj.report.report_doctor2.last_name}

    def get_created(self, obj):
        return obj.created.date()

    def create(self, validated_data):
        with transaction.atomic():
            report_client_dict = {}
            test = validated_data['report']
            report_client_dict['client_data'] = ClientSerializer(test.report_client).data

            report = TestsIssueReport.objects.create(**validated_data, **report_client_dict)
            action.send(self.context['request'].user, verb=_('created report'), action_object=report,
                        target=report.report.report_client)
        return report

    def update(self, instance, validated_data):
        with transaction.atomic():
            action.send(self.context['request'].user, verb=_('updated report'), action_object=instance,
                        target=instance.report.report_client)
            return super().update(instance=instance, validated_data=validated_data)

    def to_representation(self, instance):
        # First, get the default representation of the instance
        representation = super().to_representation(instance)

        client_data = representation.get('client_data', {})
        keys_to_exclude = ['reports', 'created', 'created_by', 'heights', 'id', 'moderation_status',
                           'normalized_name', 'reports_count', 'reports_issues_count', 'status']

        filtered_client_data = {key: value for key, value in client_data.items() if key not in keys_to_exclude}
        representation['client_data'] = filtered_client_data

        return representation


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

    # def get_height_blood_sample_uid(self, obj):
    #     try:
    #         return obj.height_blood_client.blood_test_uid
    #     except:
    #         return "N.A."

    def to_representation(self, instance):
        # Get the original representation
        representation = super().to_representation(instance)

        # Get the height_blood_sample_uid value

        # Append the height_blood_sample_uid to the root
        representation['height_blood_sample_uid'] = representation['sample_data']['blood_test_uid']

        return representation

    def create(self, validated_data):
        # report_client = validated_data.get('report_client')
        # client_uid = self.initial_data.get('client_uid', None)
        # client_uid = client_uid.replace("-","")
        height_blood_sample_uid = self.initial_data.get('height_blood_sample_uid')
        # report_client_dict = {}

        report_client = ClientHeight.objects.get(blood_test_uid=height_blood_sample_uid).client
        height_blood_client = ClientHeight.objects.get(blood_test_uid=height_blood_sample_uid)

        validated_data['report_client'] = report_client
        validated_data['height_blood_client'] = height_blood_client

        validated_data['report_date'] = height_blood_client.created.date()

        # report_client_dict['client_data'] = ClientSerializer(report_client).data

        # report_client_dict['client_data']['height'] = height_blood_client.height

        with transaction.atomic():
            test = Report.objects.create(**validated_data)

            action.send(self.context['request'].user, verb=_('created test'), action_object=test,
                        target=test.report_client)
            test.moderated_object.approve(by=self.context['request'].user, reason='Created!')

        return test

    def update(self, instance, validated_data):
        with transaction.atomic():
            action.send(self.context['request'].user, verb=_('updated test'), action_object=instance,
                        target=instance.report_client)
            return super().update(instance=instance, validated_data=validated_data)

    # def to_representation(self, instance):
    #     data = super().to_representation(instance)
    #     for field in instance._meta.get_fields():
    #         if hasattr(field, 'default') and isinstance(field.default, (int, str, float, bool, type(None))):
    #             data[f"{field.name}_default"] = field.default
    #     return data
