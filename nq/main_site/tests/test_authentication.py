from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from unittest.mock import patch, MagicMock, PropertyMock
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token
from main_site.authentication import is_token_expired, ExpiringTokenAuthentication
from rest_framework.exceptions import AuthenticationFailed

User = get_user_model()

# ─────────────────────────────────────────────
# ADJUST THESE TO MATCH YOUR ROOT urls.py
# e.g. if root urls.py has: path("api/", include("main_site.urls"))
# then PREFIX = "/api/"
PREFIX = "/api/"

LOGIN_URL = f"{PREFIX}login/"  # your ObtainAuthToken URL
TOTP_LOGIN_URL = f"{PREFIX}totp/login/"  # TOTPVerifyView  e.g. /api/totp/login/123456/
LOGOUT_URL = f"{PREFIX}logout/"  # Logout view
PROTECTED_URL = f"{PREFIX}client/"  # any endpoint that requires auth
# ─────────────────────────────────────────────


def create_user_with_token(username="testuser", password="testpass123"):
    """Helper: create a user and guarantee exactly one fresh token."""
    user = User.objects.create_user(username=username, password=password)
    Token.objects.filter(user=user).delete()
    token, _ = Token.objects.get_or_create(user=user)
    return user, token


# ══════════════════════════════════════════════════════════════
# 1. Unit tests — is_token_expired()
# ══════════════════════════════════════════════════════════════
class TokenExpiryUnitTest(TestCase):

    def setUp(self):
        self.user, self.token = create_user_with_token()

    def test_fresh_token_is_not_expired(self):
        self.assertFalse(is_token_expired(self.token))

    def test_token_expired_after_8_hours(self):
        with patch("main_site.authentication.timezone") as mock_tz:
            mock_tz.now.return_value = timezone.now() + timedelta(hours=8, minutes=1)
            self.assertTrue(is_token_expired(self.token))

    def test_token_not_expired_at_7_hours_59_minutes(self):
        with patch("main_site.authentication.timezone") as mock_tz:
            mock_tz.now.return_value = timezone.now() + timedelta(hours=7, minutes=59)
            self.assertFalse(is_token_expired(self.token))

    def test_token_expired_exactly_at_8_hours(self):
        with patch("main_site.authentication.timezone") as mock_tz:
            mock_tz.now.return_value = timezone.now() + timedelta(hours=8)
            self.assertTrue(is_token_expired(self.token))

    def test_very_old_token_is_expired(self):
        with patch("main_site.authentication.timezone") as mock_tz:
            mock_tz.now.return_value = timezone.now() + timedelta(days=7)
            self.assertTrue(is_token_expired(self.token))


# ══════════════════════════════════════════════════════════════
# 2. Unit tests — ExpiringTokenAuthentication
# ══════════════════════════════════════════════════════════════
class ExpiringTokenAuthenticationTest(TestCase):

    def setUp(self):
        self.user, self.token = create_user_with_token()
        self.auth = ExpiringTokenAuthentication()

    def test_valid_token_authenticates_successfully(self):
        user, token = self.auth.authenticate_credentials(self.token.key)
        self.assertEqual(user, self.user)
        self.assertEqual(token, self.token)

    def test_expired_token_raises_authentication_failed(self):
        with patch("main_site.authentication.timezone") as mock_tz:
            mock_tz.now.return_value = timezone.now() + timedelta(hours=9)
            with self.assertRaises(AuthenticationFailed):
                self.auth.authenticate_credentials(self.token.key)

    def test_expired_token_is_deleted_from_db(self):
        with patch("main_site.authentication.timezone") as mock_tz:
            mock_tz.now.return_value = timezone.now() + timedelta(hours=9)
            try:
                self.auth.authenticate_credentials(self.token.key)
            except AuthenticationFailed:
                pass
            self.assertFalse(Token.objects.filter(user=self.user).exists())

    def test_invalid_token_key_raises_authentication_failed(self):
        with self.assertRaises(AuthenticationFailed):
            self.auth.authenticate_credentials("invalidtokenkey")

    def test_token_just_before_expiry_still_valid(self):
        with patch("main_site.authentication.timezone") as mock_tz:
            mock_tz.now.return_value = timezone.now() + timedelta(hours=7, minutes=59)
            user, token = self.auth.authenticate_credentials(self.token.key)
            self.assertEqual(user, self.user)


# ══════════════════════════════════════════════════════════════
# 3. TOTPVerifyView — step 2 of login
# ══════════════════════════════════════════════════════════════
class TOTPVerifyViewTest(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user, self.token = create_user_with_token()
        self.client.force_authenticate(user=self.user)

    def test_valid_otp_returns_token_and_user(self):
        mock_device = MagicMock()
        mock_device.verify_token.return_value = True
        mock_device.confirmed = False

        with patch(
            "main_site.serializers_views.get_user_totp_device", return_value=mock_device
        ):
            response = self.client.post(f"{TOTP_LOGIN_URL}123456/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.data)
        self.assertIn("user", response.data)

    def test_valid_otp_marks_device_confirmed(self):
        mock_device = MagicMock()
        mock_device.verify_token.return_value = True
        mock_device.confirmed = False

        with patch(
            "main_site.serializers_views.get_user_totp_device", return_value=mock_device
        ):
            self.client.post(f"{TOTP_LOGIN_URL}123456/")

        # confirmed was set to True and save() was called
        self.assertTrue(mock_device.confirmed)
        mock_device.save.assert_called()

    def test_invalid_otp_returns_400(self):
        mock_device = MagicMock()
        mock_device.verify_token.return_value = False

        with patch(
            "main_site.serializers_views.get_user_totp_device", return_value=mock_device
        ):
            response = self.client.post(f"{TOTP_LOGIN_URL}000000/")

        self.assertEqual(response.status_code, 400)

    def test_no_device_returns_400(self):
        with patch(
            "main_site.serializers_views.get_user_totp_device", return_value=None
        ):
            response = self.client.post(f"{TOTP_LOGIN_URL}123456/")

        self.assertEqual(response.status_code, 400)


# ══════════════════════════════════════════════════════════════
# 4. Logout view
# ══════════════════════════════════════════════════════════════
class LogoutViewTest(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user, self.token = create_user_with_token()

    def test_logout_marks_device_unconfirmed(self):
        # Use a real object instead of MagicMock so attribute assignment is tracked correctly
        class FakeDevice:
            confirmed = True
            save_called = False

            def save(self):
                self.save_called = True

        device = FakeDevice()
        self.client.force_authenticate(user=self.user)

        with patch(
            "main_site.serializers_views.get_user_totp_device", return_value=device
        ):
            with patch("main_site.serializers_views.action.send"):
                self.client.post(LOGOUT_URL)

        # confirmed must have been set to False and save() called
        self.assertFalse(device.confirmed)
        self.assertTrue(device.save_called)

    def test_logout_returns_200(self):
        mock_device = MagicMock()
        self.client.force_authenticate(user=self.user)

        with patch(
            "main_site.serializers_views.get_user_totp_device", return_value=mock_device
        ):
            with patch("main_site.serializers_views.action.send"):
                response = self.client.post(LOGOUT_URL)

        self.assertEqual(response.status_code, 200)

    def test_logout_requires_authentication(self):
        # Fresh client with no credentials
        unauthenticated = APIClient()
        response = unauthenticated.post(LOGOUT_URL)
        self.assertEqual(response.status_code, 401)


# ══════════════════════════════════════════════════════════════
# 5. Integration tests — token expiry on protected endpoints
# ══════════════════════════════════════════════════════════════
class TokenExpiryIntegrationTest(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user, self.token = create_user_with_token()

    def test_fresh_token_passes_authentication(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.get(PROTECTED_URL)
        self.assertNotEqual(response.status_code, 401)

    def test_expired_token_returns_401(self):
        Token.objects.filter(user=self.user).update(
            created=timezone.now() - timedelta(hours=9)
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.get(PROTECTED_URL)
        self.assertEqual(response.status_code, 401)

    def test_expired_token_is_deleted_after_rejected_request(self):
        Token.objects.filter(user=self.user).update(
            created=timezone.now() - timedelta(hours=9)
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        self.client.get(PROTECTED_URL)
        self.assertFalse(Token.objects.filter(user=self.user).exists())

    def test_no_token_returns_401(self):
        response = self.client.get(PROTECTED_URL)
        self.assertEqual(response.status_code, 401)

    def test_token_renewed_on_login_resets_expiry_clock(self):
        """After re-login with expired token, a new token is issued."""
        Token.objects.filter(user=self.user).update(
            created=timezone.now() - timedelta(hours=9)
        )
        old_key = self.token.key

        mock_device = MagicMock()
        mock_device.confirmed = True

        # Patch is_token_expired WHERE IT IS USED (serializers_views), not where defined
        with patch("main_site.serializers_views.is_token_expired", return_value=True):
            with patch(
                "main_site.serializers_views.get_user_totp_device",
                return_value=mock_device,
            ):
                with patch("main_site.serializers_views.action.send"):
                    with patch("main_site.serializers_views.update_last_login"):
                        self.client.post(
                            LOGIN_URL,
                            {"username": "testuser", "password": "testpass123"},
                        )

        new_token = Token.objects.filter(user=self.user).first()
        self.assertIsNotNone(new_token)
        self.assertNotEqual(new_token.key, old_key)
