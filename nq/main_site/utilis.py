import re

import qrcode
from django.conf import settings
from django.db.models import fields, ImageField
from django.db.models.fields.related import ForeignObject
from django_otp import devices_for_user
from django_otp.plugins.otp_totp.models import TOTPDevice
from moderation import moderation
from moderation.constants import MODERATION_STATUS_PENDING


def generate_qr_code(data, img_relative_path):
    # Create QR code instance
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )

    # Add data to QR code
    qr.add_data(data)
    qr.make(fit=True)

    # Create an image from the QR code
    img = qr.make_image(fill_color="black", back_color="white")

    img.save(settings.MEDIA_ROOT + img_relative_path)

    # Save image to BytesIO

    return img_relative_path


def get_change(model1, model2, field, resolve_foreignkeys=False):
    try:
        value1 = getattr(model1, "get_%s_display" % field.name)()
        value2 = getattr(model2, "get_%s_display" % field.name)()
    except AttributeError:
        if isinstance(field, ForeignObject) and resolve_foreignkeys:
            value1 = str(getattr(model1, field.name))
            value2 = str(getattr(model2, field.name))

        elif isinstance(field, ImageField):
            value1 = getattr(model1, field.name)
            value2 = getattr(model2, field.name)
            value1 = value1.url if value1 else ''
            value2 = value2.url if value2 else ''
        else:
            value1 = field.value_from_object(model1)
            value2 = field.value_from_object(model2)
    if value1 != value2:
        try:
            change = str(value1), str(value2)
        except:
            pass

        return change


# to only allow autoapprove for initial office details for clients
def contains_only_specified_keys(changes):
    # Define the set of required keys
    required_keys = {'application_no', 'letter_date', 'office_name',
                     'letter_no', }

    # Get the set of keys from the changes dictionary
    changes_keys = set(changes.keys())
    changes_keys.discard("modified_by")
    changes_keys.discard("modified")

    # Check if the keys in changes match exactly the required keys
    return changes_keys == required_keys


# to check if the initials office data is empty
def first_items_empty(changes):
    # Iterate through the dictionary items
    for key, value in changes.items():
        if key == 'modified' or key == 'modified_by':
            continue

        # Check if the first item in the tuple is not empty
        if value[1][0] != '' and value[1][0] != 'None':
            return False
    # If all first items are empty, return True
    return True


def get_changes_between_models(
        model1, model2, excludes=None, includes=None, resolve_foreignkeys=False
):
    changes = {}

    if excludes is None:
        excludes = []

    if includes is None:
        includes = []

    for field in model1._meta.fields:
        if includes and field.name not in includes:
            continue

        if not (isinstance(field, (fields.AutoField,))):
            if field.name in excludes:
                continue

            name = field.verbose_name
            change = get_change(model1, model2, field, resolve_foreignkeys)
            if change:
                changes[field.name] = [name, change]

    return changes


def auto_approve_initial_office_details(instance, user, prev_status):
    if prev_status == MODERATION_STATUS_PENDING:
        return False
    moderated_object = instance.moderated_object

    # moderated_object = ModeratedObject.objects.get(content_object=instance)
    changed_obj = moderated_object.changed_object

    moderator = moderation.get_moderator(changed_obj.__class__)

    old_object = moderated_object.get_object_for_this_type()
    new_object = changed_obj

    changes = get_changes_between_models(
        old_object,
        new_object,
        moderator.fields_exclude,
        resolve_foreignkeys=moderator.resolve_foreignkeys,
    )
    is_only_office_details = contains_only_specified_keys(changes)

    if is_only_office_details:
        is_office_initial = first_items_empty(changes)
        if is_office_initial:
            instance.moderated_object.approve(by=user, reason='Added initial office details!')
            return True
    return False


def get_user_totp_device(self, user, confirmed=None):
    devices = devices_for_user(user, confirmed=confirmed)
    for device in devices:
        if isinstance(device, TOTPDevice):
            return device


def normalize_arabic(text):
    text = re.sub("[إأٱآا]", "ا", text)
    text = re.sub("ى", "ي", text)
    text = re.sub("ؤ", "ء", text)
    text = re.sub("ئ", "ء", text)
    return text


def de_normalize(text):
    alifs = '[إأٱآا]'
    alifReg = '[إأٱآا]'
    # -------------------------------------
    alifMaqsura = '[يى]'
    alifMaqsuraReg = '[يى]'
    # -------------------------------------
    taMarbutas = 'ة'
    taMarbutasReg = '[هة]'
    # -------------------------------------
    hamzas = '[ؤئء]'
    hamzasReg = '[ؤئءوي]'
    # Applying deNormalization
    text = re.sub(alifs, alifReg, text)
    text = re.sub(alifMaqsura, alifMaqsuraReg, text)
    text = re.sub(taMarbutas, taMarbutasReg, text)
    text = re.sub(hamzas, hamzasReg, text)
    return text


def de_noise(text):
    noise = re.compile(""" ّ    | # Tashdid
                             َ    | # Fatha
                             ً    | # Tanwin Fath
                             ُ    | # Damma
                             ٌ    | # Tanwin Damm
                             ِ    | # Kasra
                             ٍ    | # Tanwin Kasr
                             ْ    | # Sukun
                             ـ     # Tatwil/Kashida
                         """, re.VERBOSE)
    text = re.sub(noise, '', text)
    return text
