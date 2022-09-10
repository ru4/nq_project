import json
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ObjectDoesNotExist, MultipleObjectsReturned
from django.db import transaction
from django_countries.serializers import CountryFieldMixin
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from .models import Client, Doctor, Report, User, TestsIssueReport, marital_status_CHOICES, place_of_issue_CHOICES
from django.db.models import Q

from django.core import serializers as djs


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ('id', 'mobile', 'username', 'password', 'password2', 'email', 'first_name', 'last_name')
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True}
        }

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})

        return attrs

    def create(self, validated_data):
        user = User.objects.create(
            username=validated_data['username'],
            email=validated_data['email'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name']
        )

        user.set_password(validated_data['password'])
        user.save()

        return user


class ClientSerializer(CountryFieldMixin, serializers.ModelSerializer):
    reports = serializers.StringRelatedField(many=True, read_only=True)
    reports_count = serializers.SerializerMethodField(read_only=True)
    reports_issues_count = serializers.SerializerMethodField(read_only=True)
    last_report_date = serializers.SerializerMethodField(read_only=True)
    normalized_name = serializers.CharField(read_only=True)

    class Meta:
        model = Client
        fields = ['id', 'name', 'normalized_name', 'mobile', 'passport_no', 'age', 'date_of_issue', 'place_of_issue',
                  'nationality', 'marital_status', 'occupation', 'reports', 'created_by', 'status',
                  'reports_count', 'reports_issues_count', 'last_report_date', 'photo']
        extra_kwargs = {
            'passport_no': {'validators': []},
        }

    def get_last_report_date(self, obj):
        try:
            return obj.reports.all()[0].report_date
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
            return Client.objects.create(**validated_data)

    def update(self, instance, validated_data):
        try:
            Client.objects.get(~Q(id=instance.id) & Q(passport_no=validated_data['passport_no']))
            raise serializers.ValidationError({
                "passport_no": [
                    _("already exists!")
                ]
            })

        except ObjectDoesNotExist:
            return super().update(instance=instance, validated_data=validated_data)

        except MultipleObjectsReturned:
            raise serializers.ValidationError({
                "passport_no": [
                    _("already exists with more than one clients!")
                ]
            })


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = ['id', 'name', 'title', 'created_by', 'status']


class TestsIssueReportSerializer(serializers.ModelSerializer):
    issue_uid = serializers.IntegerField(required=False, read_only=True)
    random_pin = serializers.IntegerField(required=False, read_only=True)

    report_data = serializers.SerializerMethodField(read_only=True)
    client = serializers.SerializerMethodField(read_only=True)
    created = serializers.SerializerMethodField(read_only=True)
    doctor = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = TestsIssueReport
        fields = ['id', 'issue_uid', 'random_pin', 'qr_code', 'report_data', 'report', 'client', 'doctor', 'created',
                  'status']

    def get_report_data(self, obj):
        data = djs.serialize('json', [obj.report], ensure_ascii=False)
        return json.loads(data)[0]['fields']

    def get_client(self, obj):
        data = djs.serialize('json', [obj.report.report_client], ensure_ascii=False)
        return json.loads(data)[0]['fields']

    def get_doctor(self, obj):
        data = djs.serialize('json', [obj.report.report_doctor], ensure_ascii=False)
        return json.loads(data)[0]['fields']

    def get_created(self, obj):
        return obj.created.date()


class ReportSerializer(serializers.ModelSerializer):
    report_uid = serializers.IntegerField(required=False, read_only=True)
    reports_issues = TestsIssueReportSerializer(many=True, read_only=True)
    # report_client = serializers.IntegerField(required=False)
    normalized_name = serializers.CharField(read_only=True)

    class Meta:
        model = Report
        fields = ['id', 'report_uid', 'report_doctor', 'report_client', 'report_date',
                  'history_of_respiratory_diseases',
                  'mental_illnesses',
                  'right_eye', 'left_eye', 'other_eyes_illnesses', 'hearing',
                  'chest_xray', 'ecg', 'clinical_examination_of_lungs', 'abdominal_clinical_examination',
                  'clinical_examination_of_limbs', 'clinical_examination_of_skin', 'height',
                  'blood_pressure', 'general_examination_notes', 'general_urine_examination',
                  'sugar', 'albumin', 'general_stool_examination', 'worms', 'bacteria', 'v_cholera',
                  'hiv', 'hbsag', 'hcv', 'vdrl', 'mps', 'b_sugar', 'b_urea', 'tbs', 'lab_tests_notes',
                  'result', 'created_by', 'status', 'reports_issues', 'attachment',

                  'name', 'normalized_name', 'age', 'passport_no', 'date_of_issue', 'place_of_issue',
                  'nationality', 'occupation', 'marital_status', 'mobile', 'photo'
                  ]


    def create(self, validated_data):
        report_client = validated_data.get('report_client')
        passport_no = validated_data.get('passport_no')
        name = validated_data.get('name')
        date_of_issue = validated_data.get('date_of_issue')
        place_of_issue = validated_data.get('place_of_issue')
        nationality = validated_data.get('nationality')
        occupation = validated_data.get('occupation')
        age = validated_data.get('age')
        marital_status = validated_data.get('marital_status')
        mobile = validated_data.get('mobile')

        try:
            if not report_client:
                Client.objects.get(passport_no=passport_no)
                raise serializers.ValidationError({
                    "passport_no": [
                        _("already exists!")
                    ]
                })
            return Report.objects.create(**validated_data)

        except ObjectDoesNotExist:
            with transaction.atomic():
                report_client = Client.objects.create(passport_no=passport_no, name=name,
                                                      date_of_issue=date_of_issue, place_of_issue=place_of_issue,
                                                      nationality=nationality, occupation=occupation, age=age,
                                                      marital_status=marital_status, mobile=mobile)
                report = Report.objects.create(report_client=report_client, **validated_data)
            return report
