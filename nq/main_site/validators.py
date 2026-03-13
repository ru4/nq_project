from django.core.exceptions import ValidationError
from django.utils import timezone


def validate_age_between_21_and_60(value):
    today = timezone.now().date()
    age = (
        today.year - value.year - ((today.month, today.day) < (value.month, value.day))
    )

    if age < 21:
        raise ValidationError("العمر يجب أن يكون 21 سنة على الأقل.")
    if age > 60:
        raise ValidationError("العمر يجب أن يكون 60 سنة كحد أقصى.")
