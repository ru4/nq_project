# from django.contrib.auth.models import AbstractUser, UserManager
# from django.db import models
# from django_countries.fields import CountryField
# from django.utils.translation import gettext_lazy as _
# from django.conf import settings
# from django.dispatch import receiver
# import random
# import qrcode
# import time
# from random import randint, randrange
# from main_site import fields
# # Create your models here.
# from rest_framework.authtoken.models import Token
# from django.core.validators import FileExtensionValidator
#
# from main_site import utilis
#
# marital_status_CHOICES = (
#     (0, _('single')),
#     (1, _('married')),
#     (2, _('divorced')),
#     (3, _('widowed')),
#
# )
#
# status_CHOICES = (
#     (0, _('inactive')),
#     (1, _('active')),
#
# )
#
# normality_CHOICES = (
#     (0, _('normal')),
#     (1, _('abnormal')),
#
# )
#
# positivity_CHOICES = (
#     (0, _('negative')),
#     (1, _('positive')),
#
# )
# fittness_CHOICES = (
#     (0, _('fit')),
#     (1, _('unfit')),
#
# )
#
# place_of_issue_CHOICES = (
#     ('aden', _('عدن')),
#     ('lahj', _('لحج')),
#     ('shabowa', _('شبوة')),
#     ('taiz', _('تعز')),
#     ('suqatra', _('سقطري')),
#     ('hadramout', _('حضرموت')),
#     ('hodaida', _('الحديدة')),
#     ('sanna', _('صنعاء')),
#     ('ib', _('إب')),
#     ('abyn', _('أبين')),
#     ('albaidha', _('البيضاء')),
#     ('marib', _('مأرب')),
#     ('hoef', _('الجوف')),
#     ('almahra', _('المهرة')),
#     ('almahweet', _('المحويت')),
#     ('sadah', _('صعدة')),
#     ('hajah', _('حجة')),
#     ('dhalee', _('الضالع')),
#     ('amran', _('عمران')),
#     ('dhamar', _('ذمار')),
#     ('raimah', _('ريمة')),
# )
#
#
# class User(AbstractUser):
#     ADMIN = 1
#     STAFF = 2
#     RECEPTIONIST = 3
#     LAP = 4
#     DOCTOR = 5
#
#     ROLE_CHOICES = (
#         (ADMIN, _('Admin')),
#         (STAFF, _('Staff')),
#         (RECEPTIONIST, _('RECEPTIONIST')),
#         (LAP, _('LAP')),
#         (DOCTOR, _('DOCTOR')),
#     )
#     role = models.PositiveSmallIntegerField(choices=ROLE_CHOICES, default=STAFF, blank=True, null=True)
#     # You can create Role model separately and add ManyToMany if user has more than one role
#
#     mobile = fields.PhoneNumberField(unique=True, null=False, blank=False)
#     username = models.CharField(max_length=50, blank=True, null=True, unique=True)
#     email = models.EmailField(_('email address'))
#     USERNAME_FIELD = 'username'
#     REQUIRED_FIELDS = ['first_name', 'last_name']
#
#     def __str__(self):
#         return "{}".format(self.username)
#
#
# class Client(models.Model):
#
#     application_no = models.CharField(max_length=100, blank=True, null=True)
#     letter_no = models.CharField(max_length=100, blank=True, null=True)
#     letter_date = models.DateField(blank=True, null=True)
#     office_name = models.CharField(max_length=200, blank=True, null=True)
#
#
#     created = models.DateTimeField(auto_now_add=True, db_index=True)
#     modified = models.DateTimeField(auto_now=True)
#
#     created_by = models.ForeignKey(User, related_name="%(class)s_reviewed_objs",
#                                    on_delete=models.CASCADE, null=True, blank=True, db_index=True)
#
#     name = models.CharField(max_length=500)
#     normalized_name = models.CharField(max_length=500, null=True, blank=True, )
#     # dob = models.DateField()
#     age = models.SmallIntegerField(null=True, blank=True)
#     dob = models.DateField(null=True, blank=True)
#
#
#     passport_no = models.CharField(max_length=20, unique=True, db_index=True)
#     date_of_issue = models.DateField()
#     place_of_issue = models.CharField(max_length=100, choices=place_of_issue_CHOICES, )
#     nationality = CountryField(blank_label=_('select a country..'))
#     marital_status = models.SmallIntegerField(choices=marital_status_CHOICES,
#                                               default=0, null=True, blank=True)
#     occupation = models.CharField(max_length=100)
#
#     mobile = fields.PhoneNumberField(null=False, blank=False)
#
#     photo = models.ImageField(upload_to='clients', null=True, blank=True)
#
#     # height = models.IntegerField(null=True, blank=True)
#
#     status = models.SmallIntegerField(choices=status_CHOICES,
#                                       default=1, null=True, blank=True, db_index=True)
#
#     class Meta:
#         ordering = ['-id']
#
#     def save(self, *args, **kwargs):
#         self.name = utilis.de_noise(self.name)
#         self.normalized_name = utilis.normalize_arabic(self.name)
#
#
#
#         super().save()
#
#
#     def __str__(self):
#         return "%s" % self.name
#
# #height and blood taking
# class ClientHeight(models.Model):
#     created = models.DateTimeField(auto_now_add=True, db_index=True)
#     modified = models.DateTimeField(auto_now=True)
#
#     created_by = models.ForeignKey(User, related_name="%(class)s_created_objs",
#                                    on_delete=models.CASCADE, null=True, blank=True, db_index=True)
#
#     client = models.ForeignKey(Client, related_name='heights', on_delete=models.CASCADE, db_index=True,
#                                       null=True, blank=True)
#
#     height = models.IntegerField(null=True, blank=True)
#
#     blood_test_uid = models.CharField(max_length=500, blank=True, null=True)
#
#     qr_code = models.FileField(upload_to='qr_codes/', blank=True, null=True)
#
#     has_report = models.BooleanField(default=False, )
#
#     class Meta:
#         ordering = ['-id']
#
#     def save(self, *args, **kwargs):
#         if not self.blood_test_uid:
#             self.blood_test_uid = "B%s" % randint(100000000, 999999999)
#             # to insure no dublicate report id
#             if ClientHeight.objects.filter(blood_test_uid=self.blood_test_uid).exists():
#                 return self.save()
#
#         if not self.qr_code:
#             data = self.blood_test_uid
#             img = qrcode.make(data)
#             img_name = 'qr' + str(self.blood_test_uid) + '-' + str(time.time()) + '.png'
#             img_relative_path = 'qr_codes/' + img_name
#             img.save(settings.MEDIA_ROOT + img_relative_path)
#             self.qr_code = img_relative_path
#             return self.save()
#         super().save()
#
#     def __str__(self):
#         return "%s" % self.height
#
# # class Doctor(models.Model):
# #     created = models.DateTimeField(auto_now_add=True, db_index=True)
# #     modified = models.DateTimeField(auto_now=True)
# #
# #     created_by = models.ForeignKey(User, related_name="%(class)s_created_objs",
# #                                    on_delete=models.CASCADE, null=True, blank=True, db_index=True)
# #
# #     name = models.CharField(max_length=500)
# #     title = models.CharField(max_length=100)
# #
# #     status = models.SmallIntegerField(choices=status_CHOICES,
# #                                       default=1, null=True, blank=True, db_index=True)
# #
# #     class Meta:
# #         ordering = ['-id']
# #
# #     def __str__(self):
# #         return "%s" % self.name
#
#
# ##the test perform on client
# class Report(models.Model):
#     ##client details
#     name = models.CharField(max_length=500)
#     normalized_name = models.CharField(max_length=500, null=True, blank=True, )
#     dob = models.DateField(null=True, blank=True)
#     passport_no = models.CharField(max_length=20, db_index=True)
#     date_of_issue = models.DateField()
#     place_of_issue = models.CharField(max_length=100, choices=place_of_issue_CHOICES, )
#     nationality = CountryField(blank_label=_('select a country..'))
#     marital_status = models.SmallIntegerField(choices=marital_status_CHOICES,
#                                               default=0, )
#     occupation = models.CharField(max_length=100)
#
#     mobile = fields.PhoneNumberField()
#     photo = models.ImageField(upload_to='clients', null=True, blank=True)
#
#     ##test details
#
#     report_uid = models.CharField(max_length=500, blank=True, null=True)
#
#     created = models.DateTimeField(auto_now_add=True, db_index=True)
#     modified = models.DateTimeField(auto_now=True)
#
#     created_by = models.ForeignKey(User, related_name="%(class)s_created_objs",
#                                    on_delete=models.CASCADE, null=True, blank=True, db_index=True)
#
#     report_doctor = models.ForeignKey(User,related_name="doctors", on_delete=models.CASCADE, db_index=True)
#     report_client = models.ForeignKey(Client, related_name='reports', on_delete=models.CASCADE, db_index=True,
#                                       null=True, blank=True)
#
#     height_blood_client = models.ForeignKey(ClientHeight, related_name='heights', on_delete=models.CASCADE,
#                                             db_index=True, null=True, blank=True)
#
#
#     report_date = models.DateField()
#
#     status = models.SmallIntegerField(choices=status_CHOICES,
#                                       default=1, null=True, blank=True, db_index=True)
#
#     # QUESTINAIRES
#     # التاريخ المرضي لأي أمراض سابقة مثل : 1.الحساسية والربو
#     history_of_respiratory_diseases = models.BooleanField(default=False, )
#     # 2 الامراض النفسية والعصبية
#     mental_illnesses = models.BooleanField(default=False, )
#
#     # GENERAL EXAMINATION:
#     ##eyes:
#     right_eye = models.SmallIntegerField(choices=normality_CHOICES,
#                                          default=0, null=True, blank=True)
#     left_eye = models.SmallIntegerField(choices=normality_CHOICES,
#                                         default=0, null=True, blank=True)
#
#     other_eyes_illnesses = models.TextField(null=True, blank=True)
#
#     # hearing
#     hearing = models.SmallIntegerField(choices=normality_CHOICES,
#                                        default=0, null=True, blank=True)
#
#     ####أشعة الصدر C.X.R.
#     chest_xray = models.SmallIntegerField(choices=normality_CHOICES,
#                                           default=0, null=True, blank=True)
#     # تخطيط القلب E C G
#     ecg = models.SmallIntegerField(choices=normality_CHOICES,
#                                    default=0, null=True, blank=True)
#
#     # الفحص السريري للرئتين
#     clinical_examination_of_lungs = models.SmallIntegerField(choices=normality_CHOICES,
#                                                              default=0, null=True, blank=True)
#
#     # الفحص السريري للبطن
#     abdominal_clinical_examination = models.SmallIntegerField(choices=normality_CHOICES,
#                                                               default=0, null=True, blank=True)
#
#     # الفحص السريري للأطراف
#     clinical_examination_of_limbs = models.SmallIntegerField(choices=normality_CHOICES,
#                                                              default=0, null=True, blank=True)
#
#     # الفحص السريري للجلد
#     clinical_examination_of_skin = models.SmallIntegerField(choices=normality_CHOICES,
#                                                             default=0, null=True, blank=True)
#
#     height = models.IntegerField(null=True, blank=True)
#
#     blood_pressure = models.CharField(max_length=10, null=True, blank=True)
#
#     general_examination_notes = models.TextField(null=True, blank=True)
#
#     # LAB TESTS
#     ##urine
#     general_urine_examination = models.SmallIntegerField(choices=normality_CHOICES,
#                                                          default=0, null=True, blank=True)
#
#     sugar = models.CharField(max_length=10, null=True, blank=True, default="Nil")
#     albumin = models.CharField(max_length=10, null=True, blank=True, default="Nil")
#
#     ##stool
#     general_stool_examination = models.SmallIntegerField(choices=normality_CHOICES,
#                                                          default=0, null=True, blank=True)
#
#     worms = models.CharField(max_length=10, null=True, blank=True, default="Nil")
#     bacteria = models.CharField(max_length=10, null=True, blank=True, default="Nil")
#     v_cholera = models.CharField(max_length=10, null=True, blank=True, default="Nil")
#
#     ##blood
#     # aids
#     hiv = models.SmallIntegerField(choices=positivity_CHOICES,
#                                    default=0, null=True, blank=True)
#
#     # التهاب الكبد الفيروسي    ب
#     hbsag = models.SmallIntegerField(choices=positivity_CHOICES,
#                                      default=0, null=True, blank=True)
#
#     # التهاب الكبد الفيروسي    ج
#     hcv = models.SmallIntegerField(choices=positivity_CHOICES,
#                                    default=0, null=True, blank=True)
#     # الالتهابات التناسلية/ السفلس
#     vdrl = models.SmallIntegerField(choices=positivity_CHOICES,
#                                     default=0, null=True, blank=True)
#
#     # فحص الملا ريا
#     mps = models.SmallIntegerField(choices=positivity_CHOICES,
#                                    default=0, null=True, blank=True)
#
#     # نسبة السكر في الدم
#     b_sugar = models.FloatField(null=True, blank=True)
#     # نسبة اليوريا في الدم:
#     b_urea = models.FloatField(null=True, blank=True)
#     # نسبة الصفراء في الدم
#     tbs = models.FloatField(null=True, blank=True)
#
#     lab_tests_notes = models.TextField(null=True, blank=True)
#
#     result = models.SmallIntegerField(choices=fittness_CHOICES,
#                                       default=0, null=True, blank=True)
#
#     attachment = models.FileField(
#         upload_to='attachment',
#         null=True,
#         blank=True,
#         validators=[
#             FileExtensionValidator(['pdf', 'doc', 'docx', 'jpeg', 'jpg', 'png'])
#         ]
#     )
#     class Meta:
#         ordering = ['-id']
#
#     def __str__(self):
#         return "%s" % self.report_uid
#
#     def save(self, *args, **kwargs):
#         self.name = utilis.de_noise(self.name)
#         self.normalized_name = utilis.normalize_arabic(self.name)
#
#         if not self.report_uid:
#             self.report_uid = "R%s" % randint(100000000, 999999999)
#             # to insure no dublicate report id
#             if Report.objects.filter(report_uid=self.report_uid).exists():
#                 return self.save()
#
#         super().save()
#
#
# ##reports issue for a client test
# class TestsIssueReport(models.Model):
#     issue_uid = models.CharField(max_length=500, blank=True, null=True)
#     random_pin = models.IntegerField(blank=True, null=True, db_index=True)
#
#     qr_code = models.ImageField(upload_to='reports_qr/', blank=True, null=True)
#
#     created = models.DateTimeField(auto_now_add=True, db_index=True)
#     modified = models.DateTimeField(auto_now=True)
#
#     created_by = models.ForeignKey(User, related_name="%(class)s_created_objs",
#                                    on_delete=models.CASCADE, null=True, blank=True, db_index=True)
#
#     report = models.ForeignKey(Report, related_name='reports_issues', on_delete=models.CASCADE, db_index=True)
#
#     status = models.SmallIntegerField(choices=status_CHOICES,
#                                       default=1, null=True, blank=True, db_index=True)
#
#     class Meta:
#         ordering = ['-created']
#
#     def __str__(self):
#         return "%s" % self.issue_uid
#
#     def save(self, *args, **kwargs):
#         if not self.issue_uid:
#             self.issue_uid =randint(100000000, 999999999)
#             # to insure no dublicate report id
#             if TestsIssueReport.objects.filter(issue_uid=self.issue_uid).exists():
#                 return self.save()
#         if not self.random_pin:
#             self.random_pin = randint(10000, 99999)
#
#         TestsIssueReport.objects.filter(report=self.report).update(status=0)
#         super().save()
#
#
# class ClientTestCode(models.Model):
#     client_uid = models.CharField(max_length=500, blank=True, null=True)
#     client = models.ForeignKey(Client, on_delete=models.CASCADE, db_index=True)
#     report = models.ForeignKey(Report, on_delete=models.CASCADE, db_index=True, blank=True, null=True,) #to delete
#     is_pending = models.BooleanField(default=True, ) #to delete
#     qr_code = models.FileField(upload_to='qr_codes/', blank=True, null=True)
#
#     class Meta:
#         ordering = ['-id']
#
#     def save(self, *args, **kwargs):
#         if not self.client_uid:
#             self.client_uid = "C%s" % randint(100000000, 999999999)
#             # to insure no dublicate report id
#             if ClientTestCode.objects.filter(client_uid=self.client_uid).exists():
#                 return self.save()
#
#         if not self.qr_code:
#             data = self.client_uid
#             img = qrcode.make(data)
#             img_name = 'qr' + str(self.client_uid) + '-' + str(time.time()) + '.png'
#             img_relative_path = 'qr_codes/' + img_name
#             img.save(settings.MEDIA_ROOT + img_relative_path)
#             self.qr_code = img_relative_path
#             return self.save()
#         super().save()
#
# ##signals
# @receiver(models.signals.post_save, sender=TestsIssueReport)
# def save_report(sender, instance, using, **kwargs):
#     if not instance.qr_code:
#         data = "%s%s" % (settings.SITR_URL, str(instance.issue_uid))
#         img = qrcode.make(data)
#         img_name = 'qr' + str(instance.issue_uid) + '-' + str(time.time()) + '.png'
#         img_relative_path = 'reports_qr/' + img_name
#         img.save(settings.MEDIA_ROOT + img_relative_path)
#         instance.qr_code = img_relative_path
#         instance.save()
#     pass
#
#
#
# @receiver(models.signals.post_save, sender=Report)
# def save_report_blood_test(sender, instance, using, **kwargs):
#     instance.height_blood_client.has_report = True
#     instance.height_blood_client.save()
#
#
#
#
#
#
# @receiver(models.signals.post_save, sender=Client)
# def save_client(sender, instance, using, **kwargs):
#
#     ClientTestCode.objects.create(client=instance)
#
#
# @receiver(models.signals.post_save, sender=settings.AUTH_USER_MODEL)
# def create_auth_token(sender, instance=None, created=False, **kwargs):
#     if created:
#         Token.objects.create(user=instance)
