# src/utils/exceptions.py
from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError


def verbose_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if isinstance(exc, ValidationError) and response is not None:
        view = context.get("view")
        serializer = view.get_serializer() if hasattr(view, "get_serializer") else None

        original_errors = response.data
        formatted_messages = []

        for field_name, errors in original_errors.items():
            if isinstance(errors, str):
                errors = [errors]

            label = field_name  # Default fallback

            # 1. Try Model verbose_name FIRST
            model_found = False
            if serializer and hasattr(serializer, "Meta") and hasattr(serializer.Meta, "model"):
                model = serializer.Meta.model
                try:
                    # Attempt to get the model field's verbose_name
                    label = model._meta.get_field(field_name).verbose_name
                    model_found = True
                except Exception:
                    # Field doesn't exist on the model (like password2)
                    pass

            # 2. If not found on Model, look for Serializer Label
            if not model_found and serializer and field_name in serializer.fields:
                serializer_field = serializer.fields[field_name]
                # Get label, or fallback to field_name if label is None
                label = getattr(serializer_field, "label", None) or field_name

            # 3. Handle general keys
            if field_name in ["non_field_errors", "detail"]:
                label = ""

            # Build the message
            error_text = ", ".join([str(e) for e in errors])
            if label:
                formatted_messages.append(f"{label}: {error_text}")
            else:
                formatted_messages.append(error_text)

        response.data = {"fields": original_errors, "full_messages": formatted_messages}

    return response
