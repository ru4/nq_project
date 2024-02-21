from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models

class PhoneNumberField(models.CharField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('max_length', 20)
        kwargs.setdefault('validators', [])
        kwargs['validators'].append(RegexValidator(
            regex=r'^(\+\d{1,3})?\d{9,15}$',
            message='Enter a valid phone number.'
        ))
        super().__init__(*args, **kwargs)

    def clean(self, value, model_instance):
        value = super().clean(value, model_instance)
        # Strip leading zeros if any
        value = value.lstrip('0')
        return value