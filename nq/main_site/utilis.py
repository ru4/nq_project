import re

from django.db.models import fields, ImageField
from django.db.models.fields.related import ForeignObject
from django_otp import devices_for_user
from django_otp.plugins.otp_totp.models import TOTPDevice
from moderation import moderation
from moderation.constants import MODERATION_STATUS_PENDING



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
