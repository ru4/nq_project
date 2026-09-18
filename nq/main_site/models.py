from random import randint

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.contrib.contenttypes.models import ContentType
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import IntegrityError, models, transaction
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _
from main_site import utilis, validators

# Create your models here.
from rest_framework.authtoken.models import Token

from django.contrib.contenttypes.fields import GenericForeignKey
from django.db.models import JSONField

import uuid

from django.db.models.signals import post_save
from django.dispatch import receiver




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
    ("عدن", _("Aden")),
    ("لحج", _("Lahij")),
    ("شبوة", _("Shabwah")),
    ("تعز", _("Taiz")),
    ("سقطري", _("Socotra")),
    ("حضرموت", _("Hadhramaut")),
    ("الحديدة", _("Hudaydah")),
    ("صنعاء", _("Sanaa")),
    ("إب", _("Ibb")),
    ("أبين", _("Abyan")),
    ("البيضاء", _("Al Bayda")),
    ("مأرب", _("Marib")),
    ("الجوف", _("Al Jawf")),
    ("المهرة", _("Al Mahrah")),
    ("المحويت", _("Al Mahwit")),
    ("صعدة", _("Saada")),
    ("حجة", _("Hajjah")),
    ("الضالع", _("Ad Dali")),
    ("عمران", _("Amran")),
    ("ذمار", _("Dhamar")),
    ("ريمة", _("Raymah")),
    ("الخوخة", _("Al Khawkhah")),
    ("سيئون", _("Seiyun")),
    ("المكلا", _("Mukalla")),
    ("الرياض", _("Riyadh")),
    ("جدة", _("Jeddah")),
    ("كوالالمبور", _("Kuala Lumpur")),
    ("جيبوتي", _("Djibouti")),
)


COUNTRIES = (
    ("AF", _("Afghanistan")),
    ("AL", _("Albania")),
    ("DZ", _("Algeria")),
    ("AS", _("American Samoa")),
    ("AD", _("Andorra")),
    ("AO", _("Angola")),
    ("AI", _("Anguilla")),
    ("AG", _("Antigua and Barbuda")),
    ("AR", _("Argentina")),
    ("AM", _("Armenia")),
    ("AW", _("Aruba")),
    ("AU", _("Australia")),
    ("AT", _("Austria")),
    ("AZ", _("Azerbaijan")),
    ("BS", _("Bahamas")),
    ("BH", _("Bahrain")),
    ("BD", _("Bangladesh")),
    ("BB", _("Barbados")),
    ("BY", _("Belarus")),
    ("BE", _("Belgium")),
    ("BZ", _("Belize")),
    ("BJ", _("Benin")),
    ("BM", _("Bermuda")),
    ("BT", _("Bhutan")),
    ("BO", _("Bolivia")),
    ("BA", _("Bosnia and Herzegovina")),
    ("BW", _("Botswana")),
    ("BR", _("Brazil")),
    ("IO", _("British Indian Ocean Territory")),
    ("BN", _("Brunei")),
    ("BG", _("Bulgaria")),
    ("BF", _("Burkina Faso")),
    ("BI", _("Burundi")),
    ("CV", _("Cape Verde")),
    ("KH", _("Cambodia")),
    ("CM", _("Cameroon")),
    ("CA", _("Canada")),
    ("KY", _("Cayman Islands")),
    ("CF", _("Central African Republic")),
    ("TD", _("Chad")),
    ("CL", _("Chile")),
    ("CN", _("China")),
    ("CX", _("Christmas Island")),
    ("CC", _("Cocos Islands")),
    ("CO", _("Colombia")),
    ("KM", _("Comoros")),
    ("CG", _("Congo")),
    ("CD", _("Democratic Republic of the Congo")),
    ("CK", _("Cook Islands")),
    ("CR", _("Costa Rica")),
    ("HR", _("Croatia")),
    ("CU", _("Cuba")),
    ("CW", _("Curaçao")),
    ("CY", _("Cyprus")),
    ("CZ", _("Czech Republic")),
    ("DK", _("Denmark")),
    ("DJ", _("Djibouti")),
    ("DM", _("Dominica")),
    ("DO", _("Dominican Republic")),
    ("EC", _("Ecuador")),
    ("EG", _("Egypt")),
    ("SV", _("El Salvador")),
    ("GQ", _("Equatorial Guinea")),
    ("ER", _("Eritrea")),
    ("EE", _("Estonia")),
    ("SZ", _("Eswatini")),
    ("ET", _("Ethiopia")),
    ("FK", _("Falkland Islands")),
    ("FO", _("Faroe Islands")),
    ("FJ", _("Fiji")),
    ("FI", _("Finland")),
    ("FR", _("France")),
    ("GF", _("French Guiana")),
    ("PF", _("French Polynesia")),
    ("TF", _("French Southern Territories")),
    ("GA", _("Gabon")),
    ("GM", _("Gambia")),
    ("GE", _("Georgia")),
    ("DE", _("Germany")),
    ("GH", _("Ghana")),
    ("GI", _("Gibraltar")),
    ("GR", _("Greece")),
    ("GL", _("Greenland")),
    ("GD", _("Grenada")),
    ("GP", _("Guadeloupe")),
    ("GU", _("Guam")),
    ("GT", _("Guatemala")),
    ("GG", _("Guernsey")),
    ("GN", _("Guinea")),
    ("GW", _("Guinea-Bissau")),
    ("GY", _("Guyana")),
    ("HT", _("Haiti")),
    ("HM", _("Heard Island and McDonald Islands")),
    ("HN", _("Honduras")),
    ("HK", _("Hong Kong")),
    ("HU", _("Hungary")),
    ("IS", _("Iceland")),
    ("IN", _("India")),
    ("ID", _("Indonesia")),
    ("IR", _("Iran")),
    ("IQ", _("Iraq")),
    ("IE", _("Ireland")),
    ("IL", _("Israel")),
    ("IT", _("Italy")),
    ("CI", _("Ivory Coast")),
    ("JM", _("Jamaica")),
    ("JP", _("Japan")),
    ("JE", _("Jersey")),
    ("JO", _("Jordan")),
    ("KZ", _("Kazakhstan")),
    ("KE", _("Kenya")),
    ("KI", _("Kiribati")),
    ("KP", _("North Korea")),
    ("KR", _("South Korea")),
    ("KW", _("Kuwait")),
    ("KG", _("Kyrgyzstan")),
    ("LA", _("Laos")),
    ("LV", _("Latvia")),
    ("LB", _("Lebanon")),
    ("LS", _("Lesotho")),
    ("LR", _("Liberia")),
    ("LY", _("Libya")),
    ("LI", _("Liechtenstein")),
    ("LT", _("Lithuania")),
    ("LU", _("Luxembourg")),
    ("MO", _("Macao")),
    ("MK", _("North Macedonia")),
    ("MG", _("Madagascar")),
    ("MW", _("Malawi")),
    ("MY", _("Malaysia")),
    ("MV", _("Maldives")),
    ("ML", _("Mali")),
    ("MT", _("Malta")),
    ("MH", _("Marshall Islands")),
    ("MQ", _("Martinique")),
    ("MR", _("Mauritania")),
    ("MU", _("Mauritius")),
    ("YT", _("Mayotte")),
    ("MX", _("Mexico")),
    ("FM", _("Micronesia")),
    ("MD", _("Moldova")),
    ("MC", _("Monaco")),
    ("MN", _("Mongolia")),
    ("ME", _("Montenegro")),
    ("MS", _("Montserrat")),
    ("MA", _("Morocco")),
    ("MZ", _("Mozambique")),
    ("MM", _("Myanmar")),
    ("NA", _("Namibia")),
    ("NR", _("Nauru")),
    ("NP", _("Nepal")),
    ("NL", _("Netherlands")),
    ("NC", _("New Caledonia")),
    ("NZ", _("New Zealand")),
    ("NI", _("Nicaragua")),
    ("NE", _("Niger")),
    ("NG", _("Nigeria")),
    ("NU", _("Niue")),
    ("NF", _("Norfolk Island")),
    ("MP", _("Northern Mariana Islands")),
    ("NO", _("Norway")),
    ("OM", _("Oman")),
    ("PK", _("Pakistan")),
    ("PW", _("Palau")),
    ("PS", _("Palestine")),
    ("PA", _("Panama")),
    ("PG", _("Papua New Guinea")),
    ("PY", _("Paraguay")),
    ("PE", _("Peru")),
    ("PH", _("Philippines")),
    ("PN", _("Pitcairn Islands")),
    ("PL", _("Poland")),
    ("PT", _("Portugal")),
    ("PR", _("Puerto Rico")),
    ("QA", _("Qatar")),
    ("RE", _("Réunion")),
    ("RO", _("Romania")),
    ("RU", _("Russia")),
    ("RW", _("Rwanda")),
    ("BL", _("Saint Barthélemy")),
    ("SH", _("Saint Helena")),
    ("KN", _("Saint Kitts and Nevis")),
    ("LC", _("Saint Lucia")),
    ("MF", _("Saint Martin")),
    ("PM", _("Saint Pierre and Miquelon")),
    ("VC", _("Saint Vincent and the Grenadines")),
    ("WS", _("Samoa")),
    ("SM", _("San Marino")),
    ("ST", _("São Tomé and Príncipe")),
    ("SA", _("Saudi Arabia")),
    ("SN", _("Senegal")),
    ("RS", _("Serbia")),
    ("SC", _("Seychelles")),
    ("SL", _("Sierra Leone")),
    ("SG", _("Singapore")),
    ("SX", _("Sint Maarten")),
    ("SK", _("Slovakia")),
    ("SI", _("Slovenia")),
    ("SB", _("Solomon Islands")),
    ("SO", _("Somalia")),
    ("ZA", _("South Africa")),
    ("GS", _("South Georgia and the South Sandwich Islands")),
    ("SS", _("South Sudan")),
    ("ES", _("Spain")),
    ("LK", _("Sri Lanka")),
    ("SD", _("Sudan")),
    ("SR", _("Suriname")),
    ("SJ", _("Svalbard and Jan Mayen")),
    ("SE", _("Sweden")),
    ("CH", _("Switzerland")),
    ("SY", _("Syria")),
    ("TW", _("Taiwan")),
    ("TJ", _("Tajikistan")),
    ("TZ", _("Tanzania")),
    ("TH", _("Thailand")),
    ("TL", _("Timor-Leste")),
    ("TG", _("Togo")),
    ("TK", _("Tokelau")),
    ("TO", _("Tonga")),
    ("TT", _("Trinidad and Tobago")),
    ("TN", _("Tunisia")),
    ("TR", _("Turkey")),
    ("TM", _("Turkmenistan")),
    ("TC", _("Turks and Caicos Islands")),
    ("TV", _("Tuvalu")),
    ("UG", _("Uganda")),
    ("UA", _("Ukraine")),
    ("AE", _("United Arab Emirates")),
    ("GB", _("United Kingdom")),
    ("US", _("United States")),
    ("UY", _("Uruguay")),
    ("UZ", _("Uzbekistan")),
    ("VU", _("Vanuatu")),
    ("VA", _("Vatican City")),
    ("VE", _("Venezuela")),
    ("VN", _("Vietnam")),
    ("WF", _("Wallis and Futuna")),
    ("EH", _("Western Sahara")),
    ("YE", _("Yemen")),
    ("ZM", _("Zambia")),
    ("ZW", _("Zimbabwe")),
)



   
class User(AbstractUser):
    ADMIN = 1
    STAFF = 2
    RECEPTIONIST = 3
    LAB = 4
    DOCTOR = 5

    ROLE_CHOICES = (
        (ADMIN, _("ADMIN")),
        (STAFF, _("STAFF")),
        (RECEPTIONIST, _("RECEPTIONIST")),
        (LAB, _("LAB")),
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


class TempFile(models.Model):
    key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    file = models.FileField(upload_to='temp/')
    field_name = models.CharField(max_length=50)  # 'photo' or 'passport'
    created = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        verbose_name = "ملف مؤقت"

    def __str__(self):
        return str(self.key)
 
 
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
        # Moderation.objects.filter(
        #     content_type=self.content_type,
        #     object_id=self.object_id,
        #     status="pending",  # Filter only pending moderation objects
        # ).exclude(id=self.id).update(status="rejected")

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
    name_en = models.CharField(
        max_length=100, null=True, blank=True, verbose_name="Occupation"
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
        max_length=100, blank=True, null=False, verbose_name="رقم الطلب"
    )
    letter_no = models.CharField(
        max_length=100, blank=True, null=False, verbose_name="رقم الخطاب"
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

    name = models.CharField(
        max_length=500, verbose_name="الاسم", null=False, blank=True
    )
    name_en = models.CharField(
        max_length=500, verbose_name="name in english", null=False, blank=True
    )

    normalized_name = models.CharField(max_length=500, null=False, blank=True)
    # dob = models.DateField()
    age = models.SmallIntegerField(null=True, blank=True, verbose_name="العمر")
    dob = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاريخ الميلاد",
    )

    passport_no = models.CharField(
        max_length=20, db_index=True, verbose_name="رقم الجواز"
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
        max_length=100, blank=True, null=False, verbose_name="المهنة"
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
        max_length=20, null=False, blank=True, verbose_name="رقم الهاتف"
    )

    photo = models.ImageField(
        upload_to="clients", null=True, blank=False, verbose_name="الصورة"
    )

    passport = models.ImageField(
        upload_to="passports", null=True, blank=False, verbose_name="صورة الجواز"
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

    notes = models.TextField(null=False, blank=True, default="", verbose_name="ملاحظات")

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
        return "%s" % self.name if self.name else self.name_en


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

    height = models.IntegerField(verbose_name="الطول")

    blood_test_uid = models.CharField(max_length=100, unique=True)

    # qr_code = models.FileField(upload_to='qr_codes/', blank=True, null=True)

    has_report = models.BooleanField(
        default=False,
    )

    class Meta:
        ordering = ["-id"]

    def save(self, *args, **kwargs):
        if not self.blood_test_uid:
            for _ in range(10):
                self.blood_test_uid = "B%s" % randint(100000000, 999999999)
                try:
                    with transaction.atomic():
                        return super().save(*args, **kwargs)
                except IntegrityError:
                    self.blood_test_uid = ""
                    continue
            raise RuntimeError("Could not generate unique blood_test_uid")

        super().save(*args, **kwargs)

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
        max_length=100, unique=True, verbose_name="رقم الفحص"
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

    report_doctor = models.ForeignKey(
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
        blank=False,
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
            for _ in range(10):
                self.report_uid = "R%s" % randint(100000000, 999999999)
                try:
                    with transaction.atomic():
                        return super().save(*args, **kwargs)
                except IntegrityError:
                    self.report_uid = ""
                    continue
            raise RuntimeError("Could not generate unique report_uid")

        super().save(*args, **kwargs)

##reports issue for a client test
class TestsIssueReport(models.Model):
    issue_uid = models.CharField(max_length=100, unique=True, verbose_name="رقم التقرير")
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

    is_english = models.BooleanField(default=False, verbose_name="تقرير انجليزي")

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return "%s" % self.issue_uid

    def save(self, *args, **kwargs):
        if not self.random_pin:
            self.random_pin = randint(10000, 99999)

        if not self.pk:
            TestsIssueReport.objects.filter(report=self.report).update(status=0)

        if not self.issue_uid:
            for _ in range(10):
                self.issue_uid = str(randint(100000000, 999999999))
                try:
                    with transaction.atomic():
                        return super().save(*args, **kwargs)  # single save on success
                except IntegrityError:
                    self.issue_uid = ""
                    continue
            raise RuntimeError("Could not generate unique issue_uid")

        super().save(*args, **kwargs)
    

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

    class Meta:
        ordering = ["-created"]


# signals to update client height when report created or updated
@receiver(post_save, sender=Report)
def save_report_blood_test(sender, instance, using, **kwargs):
    instance.height_blood_client.has_report = True
    instance.height_blood_client.save()


# to create auth token for user when created
@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_auth_token(sender, instance=None, created=False, **kwargs):
    if created:
        Token.objects.create(user=instance)


# to update client last report date when report created or updated
@receiver(post_save, sender=Report)
def update_last_report_date(sender, instance, created, **kwargs):
    if instance.report_client:
        latest_report_date = instance.report_date
        instance.report_client.last_report_date = latest_report_date
        instance.report_client.save()


# to update client height when client height object created or updated
@receiver(post_save, sender=ClientHeight)
def update_client_height(sender, instance, created, **kwargs):
    if instance.client:
        instance.client.height = instance.height
        instance.client.save()
