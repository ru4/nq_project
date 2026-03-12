import os
from django.test import TestCase
from django.urls import reverse
from django_otp.oath import totp
from django_otp.util import random_hex
from rest_framework import status
from rest_framework.test import APIClient

from main_site.models import Agent, Moderation, Office, User, Client
from django.contrib.contenttypes.models import ContentType

from django.core.files.uploadedfile import SimpleUploadedFile
from io import BytesIO
from PIL import Image

from django.core.files.storage import default_storage
from django.conf import settings
from datetime import timedelta
from django.utils import timezone
from rest_framework.authtoken.models import Token
from unittest.mock import patch
from main_site.authentication import is_token_expired, TOKEN_EXPIRY_HOURS


def create_fake_image():
    # Create an in-memory image
    image = Image.new("RGB", (100, 100), color=(255, 255, 255))
    img_io = BytesIO()
    image.save(img_io, format="JPEG")
    img_io.seek(0)
    return SimpleUploadedFile(
        "fake_image.jpg", img_io.read(), content_type="image/jpeg"
    )


class TestTOTPCreateView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        self.client.force_authenticate(user=self.user)

    def test_get_totp_create_view(self):
        url = reverse("totp-create")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIsNotNone(response.data)


from django_otp.plugins.otp_totp.models import TOTPDevice


class TestTOTPVerifyView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        self.device = self.user.totpdevice_set.create(confirmed=False)
        self.client.force_authenticate(user=self.user)

    def test_verify_totp_device(self):
        otp = totp(self.device.bin_key)

        # Zero-pad to 6 digits to match (?P<token>[0-9]{6}) pattern
        url = reverse("totp-login", kwargs={"token": str(otp).zfill(6)})

        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data.get("token"))
        self.assertTrue(response.data.get("user"))
        self.assertTrue(self.device.verify_token(otp))


class TestLogoutView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        self.device = TOTPDevice.objects.create(
            user=self.user, confirmed=True, key=random_hex()
        )
        self.client.force_authenticate(user=self.user)

    def test_logout_view(self):
        url = reverse("log_out")
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.device.refresh_from_db()
        self.assertFalse(self.device.confirmed)


class TestClientViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="testuser", password="testpassword", role=User.RECEPTIONIST
        )
        self.device = TOTPDevice.objects.create(
            user=self.user, confirmed=True, key=random_hex()
        )
        self.client.force_authenticate(user=self.user)

        self.fake_image = create_fake_image()  # Create a fake image to upload
        # Create an initial client to update later
        self.client_instance = Client.objects.create(
            name="Test Client",
            passport_no="123456789",
            date_of_issue="2022-01-01",
            place_of_issue="Sanna",
            nationality="YE",
            occupation="Engineer",
            moderation_status=1,  # Assuming 1 means "approved"
        )

        # Create an office
        self.office_instance = Office.objects.create(
            name="Test Office",
        )
        # Create an agent
        self.agent_instance = Agent.objects.create(
            name="Test Agent",
        )

    def test_update_client_with_moderation(self):
        # Prepare updated data for the client
        updated_data = {
            "name": "Updated Client",
            "passport_no": "987654321",
            "date_of_issue": "2023-01-01",
            "place_of_issue": "New York",
            "nationality": "US",
            "occupation": "Manager",
            "photo": self.fake_image,  # Adding the fake image here
        }

        url = reverse("client-detail", kwargs={"pk": self.client_instance.pk})

        # Perform the update request
        response = self.client.put(url, data=updated_data)

        # Ensure the status code is correct (200 OK after moderation logic)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check if the moderation model has the new data
        moderation_instance = Moderation.objects.filter(
            content_type=ContentType.objects.get_for_model(Client),
            object_id=self.client_instance.pk,
        ).first()

        # Ensure that a moderation entry has been created
        self.assertIsNotNone(moderation_instance)

        # Check that the proposed data matches the updated client data
        # self.assertEqual(moderation_instance.proposed_data, updated_data)

        # Ensure that the status is 'pending' (data awaiting approval)
        self.assertEqual(moderation_instance.status, "pending")

        # Check that the proposed data includes the updated photo (as an image file path or base64-encoded data)
        self.assertTrue(
            moderation_instance.proposed_data["photo"][0].startswith(
                "clients/fake_image"
            )
        )
        # Expected photo path

        # Optionally check if the client instance is not updated directly yet
        self.client_instance.refresh_from_db()
        self.assertNotEqual(self.client_instance.name, "Updated Client")
        self.assertNotEqual(self.client_instance.passport_no, "987654321")
        # Ensure that the status for the client instance is 'pending' (data awaiting approval)
        self.assertEqual(self.client_instance.moderation_status, 0)
        # Since it's in moderation, it shouldn't be updated yet
        self.assertEqual(self.client_instance.photo.name, "")

        # Now check if the photo file exists in the storage
        photo_path = os.path.join(settings.MEDIA_ROOT, self.client_instance.photo.name)

        # Ensure the file exists in the storage (shouldn't be updated directly yet)
        self.assertTrue(
            default_storage.exists(photo_path)
        )  # Check if the photo exists in the storage

    def test_update_client_bypass_moderation(self):
        # Prepare updated data for fields that can bypass moderation
        updated_data = {
            "application_no": "APP123456",  # This field is in direct_update_fields
            "letter_no": "LET78910",  # This field is also in direct_update_fields
            "letter_date": "2024-12-05",
            "office": self.office_instance.pk,
            "agent": self.agent_instance.pk,
        }

        url = reverse("client-detail", kwargs={"pk": self.client_instance.pk})

        # Perform the update request
        response = self.client.patch(url, data=updated_data)

        # Ensure the status code is correct (200 OK if bypassed)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check if the client instance has been updated directly without moderation
        self.client_instance.refresh_from_db()
        self.assertEqual(self.client_instance.application_no, "APP123456")
        self.assertEqual(self.client_instance.letter_no, "LET78910")
        self.assertEqual(
            str(self.client_instance.letter_date), "2024-12-05"
        )  # Compare as string
        self.assertEqual(self.client_instance.office, self.office_instance)
        self.assertEqual(self.client_instance.agent, self.agent_instance)

        # Ensure no moderation entry was created, as the update bypassed moderation
        self.assertEqual(
            Moderation.objects.filter(
                content_type=ContentType.objects.get_for_model(Client),
                object_id=self.client_instance.pk,
            ).count(),
            0,
        )


class TestObtainAuthToken(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="tokenuser", password="testpassword"
        )
        self.device, _ = TOTPDevice.objects.get_or_create(
            user=self.user, confirmed=True, key=random_hex()
        )
        self.url = reverse("api_token_auth")  # adjust to your actual URL name

    def test_login_creates_token(self):
        response = self.client.post(
            self.url, {"username": "tokenuser", "password": "testpassword"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)

    def test_login_without_device_returns_is_add_device(self):
        user_no_device = User.objects.create_user(
            username="nodeviceuser", password="testpassword"
        )
        response = self.client.post(
            self.url, {"username": "nodeviceuser", "password": "testpassword"}
        )
        self.assertEqual(response.data.get("is_add_device"), 1)
        self.assertIn("token", response.data)

    def test_login_refreshes_expired_token(self):
        # Create an old token (9 hours ago)
        old_token, _ = Token.objects.get_or_create(user=self.user)
        Token.objects.filter(pk=old_token.pk).update(
            created=timezone.now() - timedelta(hours=9)
        )
        old_key = old_token.key

        response = self.client.post(
            self.url, {"username": "tokenuser", "password": "testpassword"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Token key should be different since old one was expired and replaced
        self.assertNotEqual(response.data["token"], old_key)

    def test_login_reuses_valid_token(self):
        # Create a fresh token (1 hour ago)
        existing_token, _ = Token.objects.get_or_create(user=self.user)
        Token.objects.filter(pk=existing_token.pk).update(
            created=timezone.now() - timedelta(hours=1)
        )

        response = self.client.post(
            self.url, {"username": "tokenuser", "password": "testpassword"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["token"], existing_token.key)

    def test_expired_token_rejected_on_authenticated_request(self):
        token, _ = Token.objects.get_or_create(user=self.user)
        Token.objects.filter(pk=token.pk).update(
            created=timezone.now() - timedelta(hours=9)
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

        # Hit any authenticated endpoint
        url = reverse("totp-create")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_valid_token_accepted_on_authenticated_request(self):
        token, _ = Token.objects.get_or_create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

        url = reverse("totp-create")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_is_token_expired_helper_true(self):
        token, _ = Token.objects.get_or_create(user=self.user)
        Token.objects.filter(pk=token.pk).update(
            created=timezone.now() - timedelta(hours=TOKEN_EXPIRY_HOURS + 1)
        )
        token.refresh_from_db()
        self.assertTrue(is_token_expired(token))

    def test_is_token_expired_helper_false(self):
        token, _ = Token.objects.get_or_create(user=self.user)
        self.assertFalse(is_token_expired(token))


class TestReportViewSet(TestCase):
    # def setUp(self):
    #     self.api_client = APIClient()  # Create an instance of APIClient
    #     self.user = User.objects.create_user(username='testuser', password='testpassword', role=User.DOCTOR)
    #     self.device = TOTPDevice.objects.create(user=self.user, confirmed=True, key=random_hex())
    #     self.api_client.force_authenticate(user=self.user)  # Authenticate the API client with the user
    #     self.client = Client.objects.create(name='Test Client', passport_no='123456789', date_of_issue='2022-01-01',
    #                                         place_of_issue='sanna', nationality='YE', occupation='Engineer')
    #     self.client_height = ClientHeight.objects.create(client=self.client, height=180, blood_test_uid='B123456789')

    def test_create_report(self):
        1 == 1
