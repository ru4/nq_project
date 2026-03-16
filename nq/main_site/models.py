from random import randint

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.contrib.contenttypes.models import ContentType
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _
from main_site import utilis, validators

# Create your models here.
from rest_framework.authtoken.models import Token

from django.contrib.contenttypes.fields import GenericForeignKey
from django.db.models import JSONField


from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.models import Max

moderation_status_CHOICES = (
    (0, _("pending")),
    (1, _("approved")),
)
marital_status_CHOICES = (
    (0, _("single")),
    (1, _("married")),
    (2, _("divorced")),
    (3, _("widowed")),
)

status_CHOICES = (
    (0, _("inactive")),
    (1, _("active")),
)

normality_CHOICES = (
    (0, _("normal")),
    (1, _("abnormal")),
)

positivity_CHOICES = (
    (0, _("negative")),
    (1, _("positive")),
)
fittness_CHOICES = (
    (0, _("fit")),
    (1, _("unfit")),
)
place_of_issue_CHOICES = (
    ("عدن", _("عدن")),
    ("لحج", _("لحج")),
    ("شبوة", _("شبوة")),
    ("تعز", _("تعز")),
    ("سقطري", _("سقطري")),
    ("حضرموت", _("حضرموت")),
    ("الحديدة", _("الحديدة")),
    ("صنعاء", _("صنعاء")),
    ("إب", _("إب")),
    ("أبين", _("أبين")),
    ("البيضاء", _("البيضاء")),
    ("مأرب", _("مأرب")),
    ("الجوف", _("الجوف")),
    ("المهرة", _("المهرة")),
    ("المحويت", _("المحويت")),
    ("صعدة", _("صعدة")),
    ("حجة", _("حجة")),
    ("الضالع", _("الضالع")),
    ("عمران", _("عمران")),
    ("ذمار", _("ذمار")),
    ("ريمة", _("ريمة")),
    ("الخوخة", _("الخوخة")),
    ("سيئون", _("سيئون")),
    ("المكلا", _("المكلا")),
    ("الرياض", _("الرياض")),
    ("جدة", _("جدة")),
    ("كوالالمبور", _("كوالالمبور")),
    ("جيبوتي", _("جيبوتي")),
)


COUNTRIES = (
    ("AF", _("أفغانستان")),
    ("AL", _("ألبانيا")),
    ("DZ", _("الجزائر")),
    ("AS", _("ساموا الأمريكية")),
    ("AD", _("أندورا")),
    ("AO", _("أنغولا")),
    ("AI", _("أنغيلا")),
    ("AG", _("أنتيغوا وبربودا")),
    ("AR", _("الأرجنتين")),
    ("AM", _("أرمينيا")),
    ("AW", _("أروبا")),
    ("AU", _("أستراليا")),
    ("AT", _("النمسا")),
    ("AZ", _("أذربيجان")),
    ("BS", _("جزر البهاما")),
    ("BH", _("البحرين")),
    ("BD", _("بنغلاديش")),
    ("BB", _("بربادوس")),
    ("BY", _("بيلاروسيا")),
    ("BE", _("بلجيكا")),
    ("BZ", _("بليز")),
    ("BJ", _("بنين")),
    ("BM", _("برمودا")),
    ("BT", _("بوتان")),
    ("BO", _("بوليفيا")),
    ("BA", _("البوسنة والهرسك")),
    ("BW", _("بوتسوانا")),
    ("BR", _("البرازيل")),
    ("IO", _("إقليم المحيط البريطاني الهندي")),
    ("BN", _("بروناي")),
    ("BG", _("بلغاريا")),
    ("BF", _("بوركينا فاسو")),
    ("BI", _("بوروندي")),
    ("CV", _("الرأس الأخضر")),
    ("KH", _("كمبوديا")),
    ("CM", _("الكاميرون")),
    ("CA", _("كندا")),
    ("KY", _("جزر كايمان")),
    ("CF", _("جمهورية أفريقيا الوسطى")),
    ("TD", _("تشاد")),
    ("CL", _("تشيلي")),
    ("CN", _("الصين")),
    ("CX", _("جزيرة كريسماس")),
    ("CC", _("جزر كوكوس")),
    ("CO", _("كولومبيا")),
    ("KM", _("جزر القمر")),
    ("CG", _("الكونغو")),
    ("CD", _("جمهورية الكونغو الديمقراطية")),
    ("CK", _("جزر كوك")),
    ("CR", _("كوستاريكا")),
    ("HR", _("كرواتيا")),
    ("CU", _("كوبا")),
    ("CW", _("كوراساو")),
    ("CY", _("قبرص")),
    ("CZ", _("التشيك")),
    ("DK", _("الدنمارك")),
    ("DJ", _("جيبوتي")),
    ("DM", _("دومينيكا")),
    ("DO", _("جمهورية الدومينيكان")),
    ("EC", _("الإكوادور")),
    ("EG", _("مصر")),
    ("SV", _("السلفادور")),
    ("GQ", _("غينيا الاستوائية")),
    ("ER", _("إريتريا")),
    ("EE", _("إستونيا")),
    ("SZ", _("إسواتيني")),
    ("ET", _("إثيوبيا")),
    ("FK", _("جزر فوكلاند")),
    ("FO", _("جزر فارو")),
    ("FJ", _("فيجي")),
    ("FI", _("فنلندا")),
    ("FR", _("فرنسا")),
    ("GF", _("غويانا الفرنسية")),
    ("PF", _("بولينيزيا الفرنسية")),
    ("TF", _("الأقاليم الجنوبية الفرنسية")),
    ("GA", _("الغابون")),
    ("GM", _("غامبيا")),
    ("GE", _("جورجيا")),
    ("DE", _("ألمانيا")),
    ("GH", _("غانا")),
    ("GI", _("جبل طارق")),
    ("GR", _("اليونان")),
    ("GL", _("غرينلاند")),
    ("GD", _("غرينادا")),
    ("GP", _("غوادلوب")),
    ("GU", _("غوام")),
    ("GT", _("غواتيمالا")),
    ("GG", _("غيرنزي")),
    ("GN", _("غينيا")),
    ("GW", _("غينيا بيساو")),
    ("GY", _("غيانا")),
    ("HT", _("هايتي")),
    ("HM", _("جزيرة هيرد وجزر ماكدونالد")),
    ("HN", _("هندوراس")),
    ("HK", _("هونغ كونغ")),
    ("HU", _("المجر")),
    ("IS", _("آيسلندا")),
    ("IN", _("الهند")),
    ("ID", _("إندونيسيا")),
    ("IR", _("إيران")),
    ("IQ", _("العراق")),
    ("IE", _("أيرلندا")),
    ("IL", _("إسرائيل")),
    ("IT", _("إيطاليا")),
    ("CI", _("ساحل العاج")),
    ("JM", _("جامايكا")),
    ("JP", _("اليابان")),
    ("JE", _("جيرسي")),
    ("JO", _("الأردن")),
    ("KZ", _("كازاخستان")),
    ("KE", _("كينيا")),
    ("KI", _("كيريباتي")),
    ("KP", _("كوريا الشمالية")),
    ("KR", _("كوريا الجنوبية")),
    ("KW", _("الكويت")),
    ("KG", _("قيرغيزستان")),
    ("LA", _("لاوس")),
    ("LV", _("لاتفيا")),
    ("LB", _("لبنان")),
    ("LS", _("ليسوتو")),
    ("LR", _("ليبيريا")),
    ("LY", _("ليبيا")),
    ("LI", _("ليختنشتاين")),
    ("LT", _("ليتوانيا")),
    ("LU", _("لوكسمبورغ")),
    ("MO", _("ماكاو")),
    ("MK", _("مقدونيا الشمالية")),
    ("MG", _("مدغشقر")),
    ("MW", _("ملاوي")),
    ("MY", _("ماليزيا")),
    ("MV", _("جزر المالديف")),
    ("ML", _("مالي")),
    ("MT", _("مالطا")),
    ("MH", _("جزر مارشال")),
    ("MQ", _("مارتينيك")),
    ("MR", _("موريتانيا")),
    ("MU", _("موريشيوس")),
    ("YT", _("مايوت")),
    ("MX", _("المكسيك")),
    ("FM", _("ميكرونيزيا")),
    ("MD", _("مولدوفا")),
    ("MC", _("موناكو")),
    ("MN", _("منغوليا")),
    ("ME", _("الجبل الأسود")),
    ("MS", _("مونتسرات")),
    ("MA", _("المغرب")),
    ("MZ", _("موزمبيق")),
    ("MM", _("ميانمار")),
    ("NA", _("ناميبيا")),
    ("NR", _("ناورو")),
    ("NP", _("نيبال")),
    ("NL", _("هولندا")),
    ("NC", _("كاليدونيا الجديدة")),
    ("NZ", _("نيوزيلندا")),
    ("NI", _("نيكاراغوا")),
    ("NE", _("النيجر")),
    ("NG", _("نيجيريا")),
    ("NU", _("نيوي")),
    ("NF", _("جزيرة نورفولك")),
    ("MP", _("جزر ماريانا الشمالية")),
    ("NO", _("النرويج")),
    ("OM", _("عُمان")),
    ("PK", _("باكستان")),
    ("PW", _("بالاو")),
    ("PS", _("فلسطين")),
    ("PA", _("بنما")),
    ("PG", _("بابوا غينيا الجديدة")),
    ("PY", _("باراغواي")),
    ("PE", _("بيرو")),
    ("PH", _("الفلبين")),
    ("PN", _("جزر بيتكيرن")),
    ("PL", _("بولندا")),
    ("PT", _("البرتغال")),
    ("PR", _("بورتوريكو")),
    ("QA", _("قطر")),
    ("RE", _("ريونيون")),
    ("RO", _("رومانيا")),
    ("RU", _("روسيا")),
    ("RW", _("رواندا")),
    ("BL", _("سان بارتيليمي")),
    ("SH", _("سانت هيلينا")),
    ("KN", _("سانت كيتس ونيفيس")),
    ("LC", _("سانت لوسيا")),
    ("MF", _("سان مارتن")),
    ("PM", _("سان بيير وميكلون")),
    ("VC", _("سانت فنسنت وجزر غرينادين")),
    ("WS", _("ساموا")),
    ("SM", _("سان مارينو")),
    ("ST", _("ساو تومي وبرينسيبي")),
    ("SA", _("المملكة العربية السعودية")),
    ("SN", _("السنغال")),
    ("RS", _("صربيا")),
    ("SC", _("سيشيل")),
    ("SL", _("سيراليون")),
    ("SG", _("سنغافورة")),
    ("SX", _("سينت مارتن")),
    ("SK", _("سلوفاكيا")),
    ("SI", _("سلوفينيا")),
    ("SB", _("جزر سليمان")),
    ("SO", _("الصومال")),
    ("ZA", _("جنوب أفريقيا")),
    ("GS", _("جورجيا الجنوبية وجزر ساندويتش الجنوبية")),
    ("SS", _("جنوب السودان")),
    ("ES", _("إسبانيا")),
    ("LK", _("سريلانكا")),
    ("SD", _("السودان")),
    ("SR", _("سورينام")),
    ("SJ", _("سفالبارد وجان ماين")),
    ("SE", _("السويد")),
    ("CH", _("سويسرا")),
    ("SY", _("سوريا")),
    ("TW", _("تايوان")),
    ("TJ", _("طاجيكستان")),
    ("TZ", _("تنزانيا")),
    ("TH", _("تايلاند")),
    ("TL", _("تيمور الشرقية")),
    ("TG", _("توغو")),
    ("TK", _("توكيلاو")),
    ("TO", _("تونغا")),
    ("TT", _("ترينيداد وتوباغو")),
    ("TN", _("تونس")),
    ("TR", _("تركيا")),
    ("TM", _("تركمانستان")),
    ("TC", _("جزر تركس وكايكوس")),
    ("TV", _("توفالو")),
    ("UG", _("أوغندا")),
    ("UA", _("أوكرانيا")),
    ("AE", _("الإمارات العربية المتحدة")),
    ("GB", _("المملكة المتحدة")),
    ("US", _("الولايات المتحدة الأمريكية")),
    ("UY", _("أوروغواي")),
    ("UZ", _("أوزبكستان")),
    ("VU", _("فانواتو")),
    ("VA", _("الفاتيكان")),
    ("VE", _("فنزويلا")),
    ("VN", _("فيتنام")),
    ("WF", _("واليس وفوتونا")),
    ("EH", _("الصحراء الغربية")),
    ("YE", _("اليمن")),
    ("ZM", _("زامبيا")),
    ("ZW", _("زيمبابوي")),
)


class User(AbstractUser):
    ADMIN = 1
    STAFF = 2
    RECEPTIONIST = 3
    LAP = 4
    DOCTOR = 5

    ROLE_CHOICES = (
        (ADMIN, _("ADMIN")),
        (STAFF, _("STAFF")),
        (RECEPTIONIST, _("RECEPTIONIST")),
        (LAP, _("LAB")),
        (DOCTOR, _("DOCTOR")),
    )
    role = models.PositiveSmallIntegerField(
        choices=ROLE_CHOICES, default=STAFF, blank=True, null=True
    )
    # You can create Role model separately and add ManyToMany if user has more than one role

    # mobile = fields.PhoneNumberField(null=True, blank=True)
    mobile = models.CharField(max_length=20, null=True, blank=True)

    username = models.CharField(max_length=50, blank=True, null=True, unique=True)
    email = models.EmailField(_("email address"))
    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    must_change_password = models.BooleanField(default=False)

    def __str__(self):
        return "{}".format(self.username)


class Moderation(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")
    proposed_data = JSONField()

    created_by = models.ForeignKey(
        User,
        related_name="%(class)s_created_by_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="أنشأه",
    )

    reviewed_by = models.ForeignKey(
        User,
        related_name="%(class)s_reviewed_by_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="راجعه",
    )

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @classmethod
    def for_content_object(cls, obj):
        content_type = ContentType.objects.get_for_model(obj)
        return cls.objects.filter(content_type=content_type, object_id=obj.id)

    def approve(self, user):
        """Apply proposed changes and reset Client status."""

        # to remove the original data from the proposed data
        proposed_data = {
            key: values[0] if isinstance(values, (list, tuple)) else values
            for key, values in self.proposed_data.items()
        }

        for field, value in proposed_data.items():
            # Check if the field is a ForeignKey and value is an ID (integer)
            field_obj = self.content_type.model_class()._meta.get_field(field)
            if isinstance(field_obj, models.ForeignKey) and isinstance(value, int):
                # Get the related model and assign the related instance
                related_model = field_obj.related_model
                try:
                    related_instance = related_model.objects.get(id=value)
                    value = related_instance  # Assign the related model instance instead of the ID
                except related_model.DoesNotExist:
                    value = (
                        None  # Handle the case where the related instance doesn't exist
                    )

            setattr(self.content_object, field, value)

        self.reviewed_by = user
        self.content_object.modified_by = self.created_by
        self.content_object.moderation_status = 1  # Reset status after approval
        self.content_object.save()

        # Reject all other pending moderation objects for the same content object
        Moderation.objects.filter(
            content_type=self.content_type,
            object_id=self.object_id,
            status="pending",  # Filter only pending moderation objects
        ).exclude(id=self.id).update(status="rejected")

        self.status = "approved"
        self.save()

    def reject(self, user):
        self.reviewed_by = user
        self.content_object = self.content_object  # Retrieve the related object
        """Reject changes and reset Client status."""
        self.content_object.moderation_status = 1  # Reset status if rejected
        self.content_object.save()
        self.status = "rejected"
        self.save()

        # Reject all other pending moderation objects for the same content object
        Moderation.objects.filter(
            content_type=self.content_type,
            object_id=self.object_id,
            status="pending",  # Filter only pending moderation objects
        ).exclude(id=self.id).update(status="rejected")

    def __str__(self):
        return f"{self.content_object} - {self.content_object._meta.model_name}"

    class Meta:
        ordering = ["-id"]
        verbose_name = " تعديل"
        verbose_name_plural = "التعديلات"


class Agent(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name="اسم المندوب")

    created = models.DateTimeField(
        auto_now_add=True, db_index=True, verbose_name="تاريخ الانشاء"
    )
    modified = models.DateTimeField(auto_now=True, verbose_name="تاريخ التعديل")

    created_by = models.ForeignKey(
        User,
        related_name="%(class)s_reviewed_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="أنشأه",
    )

    modified_by = models.ForeignKey(
        User,
        related_name="%(class)s_edited_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="عدله",
    )

    status = models.SmallIntegerField(
        choices=status_CHOICES,
        default=1,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="الحالة",
    )

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["-id"]
        verbose_name = "مندوب"
        verbose_name_plural = "مندوبون"


class Office(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name="اسم المكتب")

    created = models.DateTimeField(
        auto_now_add=True, db_index=True, verbose_name="تاريخ الانشاء"
    )
    modified = models.DateTimeField(auto_now=True, verbose_name="تاريخ التعديل")

    created_by = models.ForeignKey(
        User,
        related_name="%(class)s_reviewed_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="أنشأه",
    )

    modified_by = models.ForeignKey(
        User,
        related_name="%(class)s_edited_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="عدله",
    )

    status = models.SmallIntegerField(
        choices=status_CHOICES,
        default=1,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="الحالة",
    )

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["-id"]
        verbose_name = "مكتب"
        verbose_name_plural = "مكاتب"


class Occupation(models.Model):
    name = models.CharField(max_length=100, verbose_name="المهنة")

    created = models.DateTimeField(
        auto_now_add=True, db_index=True, verbose_name="تاريخ الانشاء"
    )
    modified = models.DateTimeField(auto_now=True, verbose_name="تاريخ التعديل")

    created_by = models.ForeignKey(
        User,
        related_name="%(class)s_reviewed_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="أنشأه",
    )

    modified_by = models.ForeignKey(
        User,
        related_name="%(class)s_edited_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="عدله",
    )

    status = models.SmallIntegerField(
        choices=status_CHOICES,
        default=1,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="الحالة",
    )

    class Meta:
        verbose_name = "مهنة"
        verbose_name_plural = "المهن"

    def __str__(self):
        return self.name


class Client(models.Model):
    office = models.ForeignKey(
        Office, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="المكتب"
    )

    agent = models.ForeignKey(
        Agent, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="المندوب"
    )

    # office_name = models.CharField(max_length=200, blank=True, null=True, verbose_name="اسم المكتب")

    application_no = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="رقم الطلب"
    )
    letter_no = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="رقم الخطاب"
    )
    letter_date = models.DateField(
        blank=True,
        null=True,
        verbose_name="تاريخ الخطاب",
        validators=[validators.validate_date_not_in_future],
    )

    created = models.DateTimeField(
        auto_now_add=True, db_index=True, verbose_name="تاريخ الانشاء"
    )
    modified = models.DateTimeField(auto_now=True, verbose_name="تاريخ التعديل")

    created_by = models.ForeignKey(
        User,
        related_name="%(class)s_reviewed_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="أنشأه",
    )

    modified_by = models.ForeignKey(
        User,
        related_name="%(class)s_edited_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="عدله",
    )

    name = models.CharField(max_length=500, verbose_name="الاسم")
    normalized_name = models.CharField(max_length=500, null=True, blank=True)
    # dob = models.DateField()
    age = models.SmallIntegerField(null=True, blank=True, verbose_name="العمر")
    dob = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاريخ الميلاد",
        validators=[validators.validate_age_between_21_and_60],
    )

    passport_no = models.CharField(
        max_length=20, unique=True, db_index=True, verbose_name="رقم الجواز"
    )
    date_of_issue = models.DateField(
        verbose_name="تاريخ الاصدار",
        validators=[validators.validate_date_not_in_future],
    )
    place_of_issue = models.CharField(max_length=100, verbose_name="محل الاصدار")
    nationality = models.CharField(
        max_length=2, choices=COUNTRIES, blank=True, null=True, default="YE"
    )
    marital_status = models.SmallIntegerField(
        choices=marital_status_CHOICES,
        default=0,
        null=True,
        blank=True,
        verbose_name="الحالة الاجتماعية",
    )
    occupation = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="المهنة"
    )

    occupation_ref = models.ForeignKey(
        Occupation,
        on_delete=models.SET_NULL,
        null=True,
        blank=False,
        related_name="clients",
        verbose_name="المهنة",
    )

    # mobile = fields.PhoneNumberField(null=True, blank=True)
    mobile = models.CharField(
        max_length=20, null=True, blank=True, verbose_name="رقم الهاتف"
    )

    photo = models.ImageField(
        upload_to="clients", null=True, blank=True, verbose_name="الصورة"
    )

    passport = models.ImageField(
        upload_to="passports", null=True, blank=True, verbose_name="صورة الجواز"
    )
    # height = models.IntegerField(null=True, blank=True)

    status = models.SmallIntegerField(
        choices=status_CHOICES,
        default=1,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="الحالة",
    )

    notes = models.TextField(null=True, blank=True, default="", verbose_name="ملاحظات")

    moderation_status = models.SmallIntegerField(
        choices=moderation_status_CHOICES,
        default=1,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="حالة التعديل",
    )

    last_report_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاريخ اخر فحص",
        validators=[validators.validate_date_not_in_future],
    )
    height = models.IntegerField(null=True, blank=True, verbose_name="الطول")
    has_active_internal_note = models.BooleanField(
        default=False, verbose_name="هل يوجد ملاحظة داخلية"
    )

    class Meta:
        ordering = ["-id"]
        verbose_name = "عميل"
        verbose_name_plural = "عملاء"

    def save(self, *args, **kwargs):
        self.name = utilis.de_noise(self.name)
        self.normalized_name = utilis.normalize_arabic(self.name)

        super().save()

    def __str__(self):
        return "%s" % self.name


# height and blood taking
class ClientHeight(models.Model):  # blood sample
    created = models.DateTimeField(auto_now_add=True, db_index=True)
    modified = models.DateTimeField(auto_now=True)

    created_by = models.ForeignKey(
        User,
        related_name="%(class)s_created_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
    )

    modified_by = models.ForeignKey(
        User,
        related_name="%(class)s_edited_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="عدله",
    )

    client = models.ForeignKey(
        Client,
        related_name="heights",
        on_delete=models.CASCADE,
        db_index=True,
    )

    height = models.IntegerField(validators=[MinValueValidator(150)])

    blood_test_uid = models.CharField(max_length=500, blank=True, null=True)

    # qr_code = models.FileField(upload_to='qr_codes/', blank=True, null=True)

    has_report = models.BooleanField(
        default=False,
    )

    class Meta:
        ordering = ["-id"]

    def save(self, *args, **kwargs):
        if not self.blood_test_uid:
            self.blood_test_uid = "B%s" % randint(100000000, 999999999)
            # to insure no dublicate report id
            if ClientHeight.objects.filter(blood_test_uid=self.blood_test_uid).exists():
                return self.save()
        super().save()

    def __str__(self):
        return "%s" % (self.blood_test_uid)


# class Doctor(models.Model):
#     created = models.DateTimeField(auto_now_add=True, db_index=True)
#     modified = models.DateTimeField(auto_now=True)
#
#     created_by = models.ForeignKey(User, related_name="%(class)s_created_objs",
#                                    on_delete=models.CASCADE, null=True, blank=True, db_index=True)
#
#     name = models.CharField(max_length=500)
#     title = models.CharField(max_length=100)
#
#     status = models.SmallIntegerField(choices=status_CHOICES,
#                                       default=1, null=True, blank=True, db_index=True)
#
#     class Meta:
#         ordering = ['-id']
#
#     def __str__(self):
#         return "%s" % self.name


##the test perform on client
class Report(models.Model):

    report_uid = models.CharField(
        max_length=500, blank=True, null=True, verbose_name="رقم الفحص"
    )

    created = models.DateTimeField(
        auto_now_add=True, db_index=True, verbose_name="تاريخ الانشاء"
    )
    modified = models.DateTimeField(auto_now=True, verbose_name="تاريخ التعديل")

    created_by = models.ForeignKey(
        User,
        related_name="%(class)s_created_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="أنشأه",
    )

    modified_by = models.ForeignKey(
        User,
        related_name="%(class)s_edited_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="عدله",
    )

    report_doctor2 = models.ForeignKey(
        User,
        related_name="doctors",
        on_delete=models.CASCADE,
        db_index=True,
        verbose_name="الطبيب",
    )
    report_client = models.ForeignKey(
        Client,
        related_name="reports",
        on_delete=models.CASCADE,
        db_index=True,
        null=True,
        blank=True,
        verbose_name="العميل",
    )

    height_blood_client = models.ForeignKey(
        ClientHeight,
        related_name="heights",
        on_delete=models.CASCADE,
        db_index=True,
        null=True,
        blank=True,
        verbose_name="العينة",
    )

    report_date = models.DateField(
        verbose_name="تاريخ الفحص",
        validators=[validators.validate_date_not_in_future],
    )

    status = models.SmallIntegerField(
        choices=status_CHOICES,
        default=1,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="الحالة",
    )

    # QUESTINAIRES
    # التاريخ المرضي لأي أمراض سابقة مثل : 1.الحساسية والربو
    history_of_respiratory_diseases = models.BooleanField(default=False)
    # 2 الامراض النفسية والعصبية
    mental_illnesses = models.BooleanField(
        default=False,
    )

    # GENERAL EXAMINATION:
    ##eyes:
    right_eye = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )
    left_eye = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )

    other_eyes_illnesses = models.TextField(
        null=True, blank=True, default="", verbose_name="امراض العيون الاخرى"
    )

    # hearing
    hearing = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )

    ####أشعة الصدر C.X.R.
    chest_xray = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )
    # تخطيط القلب E C G
    ecg = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )

    # الفحص السريري للرئتين
    clinical_examination_of_lungs = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )

    # الفحص السريري للبطن
    abdominal_clinical_examination = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )

    # الفحص السريري للأطراف
    clinical_examination_of_limbs = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )

    # الفحص السريري للجلد
    clinical_examination_of_skin = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )

    blood_pressure = models.CharField(max_length=10, default="120/80")

    general_examination_notes = models.TextField(
        null=True, blank=True, default="", verbose_name="ملاحظات الفحص العام"
    )

    # LAB TESTS
    ##urine
    general_urine_examination = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )

    sugar = models.CharField(max_length=10, null=True, blank=True, default="Nil")
    albumin = models.CharField(max_length=10, null=True, blank=True, default="Nil")

    ##stool
    general_stool_examination = models.SmallIntegerField(
        choices=normality_CHOICES, default=0, null=True, blank=True
    )

    worms = models.CharField(max_length=10, default="Nil")
    bacteria = models.CharField(max_length=10, default="Nil")
    v_cholera = models.CharField(max_length=10, default="Nil")

    ##blood
    # aids
    hiv = models.SmallIntegerField(
        choices=positivity_CHOICES, default=0, null=True, blank=True
    )

    # التهاب الكبد الفيروسي    ب
    hbsag = models.SmallIntegerField(
        choices=positivity_CHOICES, default=0, null=True, blank=True
    )

    # التهاب الكبد الفيروسي    ج
    hcv = models.SmallIntegerField(
        choices=positivity_CHOICES, default=0, null=True, blank=True
    )
    # الالتهابات التناسلية/ السفلس
    vdrl = models.SmallIntegerField(
        choices=positivity_CHOICES, default=0, null=True, blank=True
    )

    # فحص الملا ريا
    mps = models.SmallIntegerField(
        choices=positivity_CHOICES, default=0, null=True, blank=True
    )

    # نسبة السكر في الدم
    b_sugar = models.FloatField(default="97")
    # نسبة اليوريا في الدم:
    b_urea = models.FloatField(default="34")
    # نسبة الصفراء في الدم
    tbs = models.FloatField(default="0.3")

    lab_tests_notes = models.TextField(
        null=True, blank=True, default="", verbose_name="ملاحظات فحص المختبر"
    )

    result = models.SmallIntegerField(
        choices=fittness_CHOICES,
        default=0,
        null=True,
        blank=True,
        verbose_name="النتيحة",
    )

    attachment = models.FileField(
        upload_to="attachment",
        null=True,
        blank=True,
        validators=[
            FileExtensionValidator(["pdf", "doc", "docx", "jpeg", "jpg", "png"])
        ],
        verbose_name="المرفقات",
    )

    moderation_status = models.SmallIntegerField(
        choices=moderation_status_CHOICES,
        default=1,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="حالة التعديل",
    )

    class Meta:
        ordering = ["-id"]
        verbose_name = "فحص"
        verbose_name_plural = "فحوصات"

    def __str__(self):
        return "%s" % self.report_client

    def save(self, *args, **kwargs):

        if not self.report_uid:
            self.report_uid = "R%s" % randint(100000000, 999999999)
            # to insure no dublicate report id
            if Report.objects.filter(report_uid=self.report_uid).exists():
                return self.save()

        super().save(*args, **kwargs)  # <-- pass through args and kwargs


##reports issue for a client test
class TestsIssueReport(models.Model):
    issue_uid = models.CharField(max_length=500, blank=True, null=True)
    random_pin = models.IntegerField(blank=True, null=True, db_index=True)

    # qr_code = models.CharField(max_length=200, blank=True, null=True)

    created = models.DateTimeField(auto_now_add=True, db_index=True)
    modified = models.DateTimeField(auto_now=True)

    created_by = models.ForeignKey(
        User,
        related_name="%(class)s_created_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
    )

    modified_by = models.ForeignKey(
        User,
        related_name="%(class)s_edited_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="عدله",
    )

    report = models.ForeignKey(
        Report, related_name="reports_issues", on_delete=models.CASCADE, db_index=True
    )

    status = models.SmallIntegerField(
        choices=status_CHOICES, default=1, null=True, blank=True, db_index=True
    )

    client_data = models.JSONField(blank=True, null=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return "%s" % self.issue_uid

    def save(self, *args, **kwargs):
        if not self.issue_uid:
            self.issue_uid = randint(100000000, 999999999)
            # to insure no dublicate report id
            if TestsIssueReport.objects.filter(issue_uid=self.issue_uid).exists():
                return self.save()
        if not self.random_pin:
            self.random_pin = randint(10000, 99999)
        if not self.pk:
            TestsIssueReport.objects.filter(report=self.report).update(status=0)
        super().save()


class InternalNote(models.Model):
    created = models.DateTimeField(auto_now_add=True, db_index=True)
    modified = models.DateTimeField(auto_now=True)

    created_by = models.ForeignKey(
        User,
        related_name="%(class)s_created_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
    )

    modified_by = models.ForeignKey(
        User,
        related_name="%(class)s_edited_objs",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="عدله",
    )

    status = models.SmallIntegerField(
        choices=status_CHOICES, default=1, null=True, blank=True, db_index=True
    )

    note = models.TextField(verbose_name="الملاحظة", default="")

    client = models.ForeignKey(
        Client,
        related_name="internal_notes",
        on_delete=models.CASCADE,
        db_index=True,
    )


@receiver(post_save, sender=Report)
def save_report_blood_test(sender, instance, using, **kwargs):
    instance.height_blood_client.has_report = True
    instance.height_blood_client.save()


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_auth_token(sender, instance=None, created=False, **kwargs):
    if created:
        Token.objects.create(user=instance)


@receiver(post_save, sender=Report)
def update_last_report_date(sender, instance, created, **kwargs):
    if instance.report_client:
        latest_report_date = instance.report_date
        instance.report_client.last_report_date = latest_report_date
        instance.report_client.save()


@receiver(post_save, sender=ClientHeight)
def update_client_height(sender, instance, created, **kwargs):
    if instance.client:
        instance.client.height = instance.height
        instance.client.save()


from django.db import transaction


@receiver(post_save, sender=Moderation)
def auto_approve_client_moderation(sender, instance, created, **kwargs):
    if not created:
        return
    if instance.status != "pending":
        return

    user = instance.created_by
    if user and user.role == User.DOCTOR:

        def do_approve():
            moderation = Moderation.objects.get(pk=instance.pk)
            with transaction.atomic():
                moderation.approve(user)

        transaction.on_commit(do_approve)
