import re

from django_otp import devices_for_user
from django_otp.plugins.otp_totp.models import TOTPDevice

from django.db.models import fields
from django.db.models.fields.related import ForeignObject
from django.utils.html import escape


import qrcode
from PIL import Image
from django.core.files import File
from io import BytesIO

def generate_qr_code(data):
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

    # Save image to BytesIO
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    file = File(buffer)

    return file

def get_change(model1, model2, field, resolve_foreignkeys=False):
    try:
        value1 = getattr(model1, "get_%s_display" % field.name)()
        value2 = getattr(model2, "get_%s_display" % field.name)()
    except AttributeError:
        if isinstance(field, ForeignObject) and resolve_foreignkeys:
            value1 = str(getattr(model1, field.name))
            value2 = str(getattr(model2, field.name))
        else:
            value1 = field.value_from_object(model1)
            value2 = field.value_from_object(model2)
    if value1 != value2:
        try:
            change = str(value1), str(value2)
        except:
            pass

        return change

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

            name = field.name
            if get_change(model1, model2, field, resolve_foreignkeys):
                changes[name] = get_change(model1, model2, field, resolve_foreignkeys)

    return changes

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
