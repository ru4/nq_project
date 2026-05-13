import re

from django.db.models import fields, ImageField
from django.db.models.fields.related import ForeignObject
from django_otp import devices_for_user
from django_otp.plugins.otp_totp.models import TOTPDevice
from django.utils import timezone
from .authentication import TOKEN_EXPIRY_HOURS
from datetime import datetime, timedelta
from main_site.storage import CachedS3Storage


def get_signed_url(file_name):
    """Generate a pre-signed URL for a given file name."""
    if not file_name:
        return None

    # remove leading /media/ if present
    if file_name.startswith("/media/"):
        file_name = file_name[len("/media/") :]
    elif file_name.startswith("media/"):
        file_name = file_name[len("media/") :]
    elif file_name.startswith("https://api.sabertests.com/media/"):
        file_name = file_name[len("https://api.sabertests.com/media/") :]
    # if it's already a full URL, return as is
    if file_name.startswith("http"):
        return file_name

    try:
        storage = CachedS3Storage()
        return storage.url(file_name)

    except Exception:
        return file_name


def get_token_status(token, token_status_label):

    iat_timestamp = token.get('iat') 
    
    if iat_timestamp:
        # Convert unix timestamp to a datetime object
        created_at = datetime.fromtimestamp(iat_timestamp, tz=timezone.utc)
        elapsed = timezone.now() - created_at
    else:
        # Fallback if iat is missing for some reason
        elapsed = None
        
    remaining = timedelta(hours=TOKEN_EXPIRY_HOURS) - elapsed
    remaining_hours = max(0, int(remaining.total_seconds() // 3600))
    remaining_minutes = max(0, int((remaining.total_seconds() % 3600) // 60))
    return f"{token_status_label} — متبقي {remaining_hours} ساعة و {remaining_minutes} دقيقة"


def get_client_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    return (
        x_forwarded_for.split(",")[0].strip()
        if x_forwarded_for
        else request.META.get("REMOTE_ADDR", "Unknown")
    )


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
    alifs = "[إأٱآا]"
    alifReg = "[إأٱآا]"
    # -------------------------------------
    alifMaqsura = "[يى]"
    alifMaqsuraReg = "[يى]"
    # -------------------------------------
    taMarbutas = "ة"
    taMarbutasReg = "[هة]"
    # -------------------------------------
    hamzas = "[ؤئء]"
    hamzasReg = "[ؤئءوي]"
    # Applying deNormalization
    text = re.sub(alifs, alifReg, text)
    text = re.sub(alifMaqsura, alifMaqsuraReg, text)
    text = re.sub(taMarbutas, taMarbutasReg, text)
    text = re.sub(hamzas, hamzasReg, text)
    return text


def de_noise(text):
    noise = re.compile(
        """ ّ    | # Tashdid
                             َ    | # Fatha
                             ً    | # Tanwin Fath
                             ُ    | # Damma
                             ٌ    | # Tanwin Damm
                             ِ    | # Kasra
                             ٍ    | # Tanwin Kasr
                             ْ    | # Sukun
                             ـ     # Tatwil/Kashida
                         """,
        re.VERBOSE,
    )
    text = re.sub(noise, "", text)
    return text
