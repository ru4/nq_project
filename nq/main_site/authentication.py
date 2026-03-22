from datetime import timedelta
from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.utils.translation import gettext_lazy as _

TOKEN_EXPIRY_HOURS = 8


def is_token_expired(token):
    expiry_time = token.created + timedelta(hours=TOKEN_EXPIRY_HOURS)
    return timezone.now() > expiry_time


class ExpiringTokenAuthentication(TokenAuthentication):
    def authenticate_credentials(self, key):
        user, token = super().authenticate_credentials(key)

        if not user.is_superuser:

            if is_token_expired(token):
                token.delete()
                raise AuthenticationFailed(
                    _("انتهت صلاحية الجلسة، يرجى تسجيل الدخول مجددًا")
                )

        return user, token
