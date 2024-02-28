from django.forms import ModelForm
from .models import Client, Doctor, Report


class ClientForm(ModelForm):
    class Meta:
        model = Client
        fields = ['name', 'dob', 'passport_no', 'date_of_issue', 'place_of_issue',
                  'nationality', 'marital_status', 'occupation',
                  'application_no', 'letter_no', 'letter_date', 'office_name']


class DoctorForm(ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'title']


class ReportForm(ModelForm):
    class Meta:
        model = Report
        fields = ['report_doctor2', 'report_date', 'history_of_respiratory_diseases', 'mental_illnesses',
                  'right_eye', 'left_eye', 'other_eyes_illnesses', 'hearing',
                  'chest_xray', 'ecg', 'clinical_examination_of_lungs', 'abdominal_clinical_examination',
                  'clinical_examination_of_limbs', 'clinical_examination_of_skin', 'height',
                  'blood_pressure', 'general_examination_notes', 'general_urine_examination',
                  'sugar', 'albumin', 'general_stool_examination', 'worms', 'bacteria', 'v_cholera',
                  'hiv', 'hbsag', 'hcv', 'vdrl', 'mps', 'b_sugar', 'b_urea', 'tbs', 'lab_tests_notes',
                  'result'
                  ]
