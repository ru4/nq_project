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
        model = (
            getattr(serializer.Meta, "model", None)
            if serializer and hasattr(serializer, "Meta")
            else None
        )

        for field_name, errors in original_errors.items():
            # 1. Ensure errors is a list (DRF usually sends a list of strings)
            if isinstance(errors, str):
                errors = [errors]

            # 2. Try to get the Arabic Label
            label = field_name
            if model:
                try:
                    label = model._meta.get_field(field_name).verbose_name
                except Exception:
                    # If it's not a model field (like 'non_field_errors' or 'detail')
                    if field_name == "non_field_errors" or field_name == "detail":
                        label = ""  # Don't show a label for general errors

            # 3. Build the message
            error_text = ", ".join(errors)
            if label:
                formatted_messages.append(f"{label}: {error_text}")
            else:
                formatted_messages.append(error_text)

        response.data = {"fields": original_errors, "full_messages": formatted_messages}

    return response
