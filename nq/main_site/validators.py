from django.core.exceptions import ValidationError
from rest_framework import serializers
from django.utils import timezone


# model validators
def validate_date_not_in_future(value):
    today = timezone.localtime(timezone.now()).date()
    if value > today:
        raise ValidationError("التاريخ لا يمكن أن يكون في المستقبل.")


# serializer validators


class AgeRangeOrResidentValidator:
    """
    Validates age is between 21-60 UNLESS occupation is 'resident'.
    """

    def __call__(self, attrs):
        dob = attrs.get("dob")
        occupation = attrs.get("occupation_ref")

        # If DOB isn't provided, we can't check age
        if not dob:
            return

        # The "Bypass" logic
        if occupation and occupation.name in [
            "اقامة",
            "اقامة عائلية",
            "إقامة",
            "اقامه",
            "طفل اقامه",
        ]:
            return

        # Age Calculation
        today = timezone.now().date()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

        if age < 21:
            raise serializers.ValidationError(
                {"dob": "العمر يجب أن يكون 21 سنة على الأقل."}
            )
        if age > 60:
            raise serializers.ValidationError(
                {"dob": "العمر يجب أن يكون 60 سنة كحد أقصى."}
            )


class HeightOrResidentValidator:
    """
    Validates age is between 21-60 UNLESS occupation is 'resident'.
    """

    def __call__(self, attrs):
        height = attrs.get("height")
        client = attrs.get("client")
        
        if height is None or not client:
            return
        
        
        occupation_name = getattr(client.occupation_ref, 'name', None)

      # The "Bypass" logic
        resident_aliases = [
            "اقامة",
            "اقامة عائلية",
            "إقامة",
            "اقامه",
            "طفل اقامه",
        ]

        if occupation_name in resident_aliases:
            return
        
        if height < 150:
            raise serializers.ValidationError(
                {"height": "الطول لا يمكن ان يكون اقل من 150 سنتيميتر"}
            )
       
