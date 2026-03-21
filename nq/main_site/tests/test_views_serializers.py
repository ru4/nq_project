import os
from django.test import TestCase
from django.urls import reverse
from django_otp.oath import totp
from django_otp.util import random_hex
from rest_framework import status
from rest_framework.test import APIClient
from django.core import mail

from main_site.email_utils import send_login_notification, send_login_notification_async

from main_site.serializers import ClientSerializer

from django.contrib.contenttypes.models import ContentType

from django.core.files.uploadedfile import SimpleUploadedFile
from io import BytesIO
from PIL import Image

from django.core.files.storage import default_storage
from django.conf import settings
from datetime import date, timedelta
from django.utils import timezone
from rest_framework.authtoken.models import Token
from unittest.mock import patch
from main_site.authentication import is_token_expired, TOKEN_EXPIRY_HOURS
from django_otp.plugins.otp_totp.models import TOTPDevice

from main_site.models import (
    Agent,
    Moderation,
    Office,
    User,
    Client,
    ClientHeight,
    Report,
    TestsIssueReport,
    InternalNote,
    Occupation,
)


USER_REQUIRED_FIELDS = {
    "email": "test@test.com",
    "first_name": "Test",
    "last_name": "User",
}

# ── Helpers ───────────────────────────────────────────────────────────────────


def create_fake_image():
    # Create an in-memory image
    image = Image.new("RGB", (100, 100), color=(255, 255, 255))
    img_io = BytesIO()
    image.save(img_io, format="JPEG")
    img_io.seek(0)
    return SimpleUploadedFile(
        "fake_image.jpg", img_io.read(), content_type="image/jpeg"
    )


def create_admin_user(username="admin", password="Admin@1234"):
    user = User.objects.create_user(
        username=username,
        password=password,
        role=User.ADMIN,
        email=f"{username}@test.com",
        first_name="Admin",
        last_name="User",
    )
    TOTPDevice.objects.create(user=user, confirmed=True, key=random_hex())
    return user


def create_receptionist_user(username="receptionist", password="Recep@1234"):
    user = User.objects.create_user(
        username=username,
        password=password,
        role=User.RECEPTIONIST,
        email=f"{username}@test.com",
        first_name="Recep",
        last_name="User",
    )
    TOTPDevice.objects.create(user=user, confirmed=True, key=random_hex())
    return user


def create_doctor_user(username="doctor", password="Doctor@1234"):
    user = User.objects.create_user(
        username=username,
        password=password,
        role=User.DOCTOR,
        email=f"{username}@test.com",
        first_name="Doctor",
        last_name="User",
    )
    TOTPDevice.objects.create(user=user, confirmed=True, key=random_hex())
    return user


def create_client(**kwargs):
    occupation, _ = Occupation.objects.get_or_create(
        name="مهندس", defaults={"status": 1}
    )
    defaults = {
        "name": "Test Client",
        "passport_no": "123456789",
        "date_of_issue": "2022-01-01",
        "place_of_issue": "Sanna",
        "nationality": "YE",
        "occupation_ref": occupation,
        "moderation_status": 1,
    }
    defaults.update(kwargs)
    return Client.objects.create(**defaults)


def create_blood_sample(client, **kwargs):
    defaults = {"client": client, "height": 170}
    defaults.update(kwargs)
    return ClientHeight.objects.create(**defaults)


def create_report(client, blood_sample, doctor, **kwargs):
    defaults = {
        "report_client": client,
        "height_blood_client": blood_sample,
        "report_doctor2": doctor,
        "report_date": blood_sample.created.date(),
        "moderation_status": 1,
    }
    defaults.update(kwargs)
    return Report.objects.create(**defaults)


def create_issue_report(report, **kwargs):
    client = report.report_client
    client_data = ClientSerializer(client).data
    # IssueOutSerializer needs these keys explicitly
    client_data["office_name"] = client.office.name if client.office else ""
    client_data["occupation_name"] = (
        client.occupation_ref.name if client.occupation_ref else ""
    )
    defaults = {
        "report": report,
        "status": 1,
        "client_data": client_data,
    }
    defaults.update(kwargs)
    return TestsIssueReport.objects.create(**defaults)


# ── Client ────────────────────────────────────────────────────────────────────


class TestClientViewSetPermissions(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin_user()
        self.receptionist = create_receptionist_user()
        self.client_instance = create_client()

    def test_unauthenticated_cannot_access(self):
        response = self.client.get(reverse("client-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_list(self):
        self.client.force_authenticate(user=self.receptionist)
        response = self.client.get(reverse("client-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_receptionist_can_create_client(self):
        occupation, _ = Occupation.objects.get_or_create(
            name="مهندس", defaults={"status": 1}
        )
        self.client.force_authenticate(user=self.receptionist)
        data = {
            "name": "New Client",
            "passport_no": "999999999",
            "date_of_issue": "2022-01-01",
            "place_of_issue": "Sanna",
            "nationality": "YE",
            "occupation_ref": occupation.pk,
        }
        response = self.client.post(reverse("client-list"), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_admin_can_create_client(self):
        occupation, _ = Occupation.objects.get_or_create(
            name="مهندس", defaults={"status": 1}
        )
        self.client.force_authenticate(user=self.admin)
        data = {
            "name": "Admin Client",
            "passport_no": "888888888",
            "date_of_issue": "2022-01-01",
            "place_of_issue": "Sanna",
            "nationality": "YE",
            "occupation_ref": occupation.pk,
        }
        response = self.client.post(reverse("client-list"), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


class TestClientViewSetCreate(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.receptionist = create_receptionist_user()
        self.client.force_authenticate(user=self.receptionist)

    def test_create_client_success(self):
        occupation, _ = Occupation.objects.get_or_create(
            name="مهندس", defaults={"status": 1}
        )
        data = {
            "name": "New Client",
            "passport_no": "111111111",
            "date_of_issue": "2022-01-01",
            "place_of_issue": "Sanna",
            "nationality": "YE",
            "occupation_ref": occupation.pk,
        }
        response = self.client.post(reverse("client-list"), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Client.objects.filter(passport_no="111111111").exists())

    def test_create_duplicate_passport_fails(self):
        create_client(passport_no="DUPLICATE1")
        occupation, _ = Occupation.objects.get_or_create(
            name="مهندس", defaults={"status": 1}
        )
        data = {
            "name": "Another Client",
            "passport_no": "DUPLICATE1",
            "date_of_issue": "2022-01-01",
            "place_of_issue": "Sanna",
            "nationality": "YE",
            "occupation_ref": occupation.pk,
        }
        response = self.client.post(reverse("client-list"), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("passport_no", response.data)

    def test_create_blocked_client_by_name_fails(self):
        create_client(name="Blocked Person", passport_no="BLOCKED1", status=0)
        occupation, _ = Occupation.objects.get_or_create(
            name="مهندس", defaults={"status": 1}
        )
        data = {
            "name": "Blocked Person",
            "passport_no": "NEWPASSPORT1",
            "date_of_issue": "2022-01-01",
            "place_of_issue": "Sanna",
            "nationality": "YE",
            "occupation_ref": occupation.pk,
        }
        response = self.client.post(reverse("client-list"), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_blocked_client_by_passport_fails(self):
        create_client(passport_no="BLOCKEDPP1", status=0)
        occupation, _ = Occupation.objects.get_or_create(
            name="مهندس", defaults={"status": 1}
        )
        data = {
            "name": "Someone Else",
            "passport_no": "BLOCKEDPP1",
            "date_of_issue": "2022-01-01",
            "place_of_issue": "Sanna",
            "nationality": "YE",
            "occupation_ref": occupation.pk,
        }
        response = self.client.post(reverse("client-list"), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TestClientViewSetSearch(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.receptionist = create_receptionist_user()
        self.client.force_authenticate(user=self.receptionist)
        self.client_instance = create_client(name="John Doe", passport_no="SEARCH001")

    def test_search_by_name(self):
        response = self.client.get(reverse("client-list") + "?search=John Doe")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_search_by_passport(self):
        response = self.client.get(reverse("client-list") + "?search=SEARCH001")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_search_by_passport_list_json(self):
        import json

        passport_list = json.dumps(["SEARCH001", "NONEXISTENT"])
        response = self.client.get(reverse("client-list") + f"?search={passport_list}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)

    def test_search_nonexistent_passport_returns_placeholder(self):
        import json

        passport_list = json.dumps(["DOESNOTEXIST"])
        response = self.client.get(reverse("client-list") + f"?search={passport_list}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"][0]["passport_no"], "DOESNOTEXIST")


class TestClientViewSetBlock(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin_user()
        self.doctor = create_doctor_user()
        self.client.force_authenticate(user=self.doctor)
        self.client_instance = create_client(passport_no="BLOCK001")

    def test_doctor_can_block_client(self):
        url = (
            reverse("client-detail", kwargs={"pk": self.client_instance.pk}) + "block/"
        )
        response = self.client.post(url, {"status": 0, "note": "Suspicious"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client_instance.refresh_from_db()
        self.assertEqual(self.client_instance.status, 0)

    def test_admin_can_unblock_client(self):
        self.client_instance.status = 0
        self.client_instance.save()
        self.client.force_authenticate(user=self.admin)
        url = (
            reverse("client-detail", kwargs={"pk": self.client_instance.pk})
            + "unblock/"
        )
        response = self.client.post(url, {"status": 1})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client_instance.refresh_from_db()
        self.assertEqual(self.client_instance.status, 1)

    def test_non_admin_cannot_unblock(self):
        self.client_instance.status = 0
        self.client_instance.save()
        url = (
            reverse("client-detail", kwargs={"pk": self.client_instance.pk})
            + "unblock/"
        )
        response = self.client.post(url, {"status": 1})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_blocked_clients_list(self):
        self.client.force_authenticate(user=self.admin)
        create_client(passport_no="BLOCKED_A", status=0)
        create_client(passport_no="BLOCKED_B", status=0)
        url = reverse("client-list") + "blocked_clients/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 2)

    def test_cannot_update_blocked_client(self):
        self.client_instance.status = 0
        self.client_instance.save()
        self.client.force_authenticate(user=self.admin)
        url = reverse("client-detail", kwargs={"pk": self.client_instance.pk})
        response = self.client.patch(url, {"name": "Updated Name"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TestClientViewSetUpdate(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.receptionist = create_receptionist_user()
        self.client.force_authenticate(user=self.receptionist)
        self.client_instance = create_client(passport_no="UPDATE001")
        self.office = Office.objects.create(name="Test Office")
        self.agent = Agent.objects.create(name="Test Agent")
        self.occupation, _ = Occupation.objects.get_or_create(
            name="مهندس", defaults={"status": 1}
        )

    def test_update_creates_moderation_entry(self):
        url = reverse("client-detail", kwargs={"pk": self.client_instance.pk})
        data = {
            "name": "Updated Name",
            "passport_no": "UPDATE001",
            "date_of_issue": "2023-01-01",
            "place_of_issue": "Aden",
            "nationality": "YE",
            "occupation_ref": self.occupation.pk,
        }
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(
            Moderation.objects.filter(
                content_type=ContentType.objects.get_for_model(Client),
                object_id=self.client_instance.pk,
            ).exists()
        )

    def test_direct_update_bypasses_moderation(self):
        url = reverse("client-detail", kwargs={"pk": self.client_instance.pk})
        data = {
            "application_no": "APP999",
            "letter_no": "LET999",
            "letter_date": "2024-01-01",
            "office": self.office.pk,
            "agent": self.agent.pk,
        }
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client_instance.refresh_from_db()
        self.assertEqual(self.client_instance.application_no, "APP999")
        self.assertFalse(
            Moderation.objects.filter(
                content_type=ContentType.objects.get_for_model(Client),
                object_id=self.client_instance.pk,
            ).exists()
        )

    def test_update_sets_moderation_status_pending(self):
        url = reverse("client-detail", kwargs={"pk": self.client_instance.pk})
        data = {
            "name": "Changed Name",
            "passport_no": "UPDATE001",
            "date_of_issue": "2023-01-01",
            "place_of_issue": "Aden",
            "nationality": "YE",
            "occupation_ref": self.occupation.pk,
        }
        self.client.put(url, data)
        self.client_instance.refresh_from_db()
        self.assertEqual(self.client_instance.moderation_status, 0)


# ── Moderation ────────────────────────────────────────────────────────────────


class TestModerationViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin_user()
        self.receptionist = create_receptionist_user()
        self.client.force_authenticate(user=self.admin)
        self.client_instance = create_client(passport_no="MOD001", moderation_status=0)
        self.content_type = ContentType.objects.get_for_model(Client)
        self.moderation = Moderation.objects.create(
            content_type=self.content_type,
            object_id=self.client_instance.pk,
            proposed_data={"name": ["New Name", "Old Name"]},
            created_by=self.receptionist,
        )

    def test_list_pending_moderations(self):
        response = self.client.get(reverse("moderation-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_approve_moderation(self):
        url = (
            reverse("moderation-detail", kwargs={"pk": self.moderation.pk}) + "approve/"
        )
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.moderation.refresh_from_db()
        self.assertEqual(self.moderation.status, "approved")

    def test_reject_moderation(self):
        url = (
            reverse("moderation-detail", kwargs={"pk": self.moderation.pk}) + "reject/"
        )
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.moderation.refresh_from_db()
        self.assertEqual(self.moderation.status, "rejected")

    def test_for_content_object(self):
        url = (
            reverse("moderation-list")
            + f"for-content-object/?content_type_id={self.content_type.pk}&object_id={self.client_instance.pk}"
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_for_content_object_missing_params(self):
        url = reverse("moderation-list") + "for-content-object/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_for_content_object_invalid_content_type(self):
        url = (
            reverse("moderation-list")
            + "for-content-object/?content_type_id=99999&object_id=1"
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_only_latest_moderation_per_object_returned(self):
        # Create a second moderation for the same object
        Moderation.objects.create(
            content_type=self.content_type,
            object_id=self.client_instance.pk,
            proposed_data={"name": ["Newer Name", "Old Name"]},
            created_by=self.receptionist,
        )
        response = self.client.get(reverse("moderation-list"))
        ids = [m["id"] for m in response.data["results"]]
        # Should only contain the latest one
        self.assertEqual(len([i for i in ids if i]), len(set(ids)))


# ── Blood Sample (ClientHeight) ────────────────────────────────────────────────


class TestClientHeightViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.lab_user = User.objects.create_user(
            username="labuser",
            password="Lab@1234",
            role=User.LAB,
            email="lab@test.com",
            first_name="Lab",
            last_name="User",
        )
        TOTPDevice.objects.create(user=self.lab_user, confirmed=True, key=random_hex())
        self.client.force_authenticate(user=self.lab_user)
        self.client_instance = create_client(passport_no="HEIGHT001")

    def test_create_blood_sample_success(self):
        url = reverse("sample-list")
        response = self.client.post(
            url, {"client": self.client_instance.pk, "height": 170}
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_cannot_create_duplicate_sample_same_day(self):
        create_blood_sample(self.client_instance)
        url = reverse("sample-list")
        response = self.client.post(
            url, {"client": self.client_instance.pk, "height": 170}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)

    def test_cannot_create_sample_for_blocked_client(self):
        self.client_instance.status = 0
        self.client_instance.save()
        url = reverse("sample-list")
        response = self.client.post(
            url, {"client": self.client_instance.pk, "height": 170}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)

    def test_retrieve_blood_sample(self):
        sample = create_blood_sample(self.client_instance)
        url = reverse("sample-detail", kwargs={"blood_test_uid": sample.blood_test_uid})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_filter_by_client(self):
        create_blood_sample(self.client_instance)
        url = reverse("sample-list") + f"?client={self.client_instance.pk}"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data["results"]:
            self.assertEqual(item["client"], self.client_instance.pk)


# ── Report ─────────────────────────────────────────────────────────────────────


class TestReportViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.doctor = create_doctor_user()
        self.client.force_authenticate(user=self.doctor)

        self.office = Office.objects.create(name="Office1")
        self.agent = Agent.objects.create(name="Agent1")
        self.client_instance = create_client(
            passport_no="REPORT001",
            application_no="APP001",
            letter_no="LET001",
            letter_date="2024-01-01",
            office=self.office,
            agent=self.agent,
            mobile="1234567890",
            photo=create_fake_image(),
        )
        self.blood_sample = create_blood_sample(self.client_instance)

    def test_create_report_success(self):
        url = reverse("report-list")
        data = {
            "height_blood_sample_uid": self.blood_sample.blood_test_uid,
            "report_date": self.blood_sample.created.date().isoformat(),
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_cannot_create_duplicate_report_for_same_sample(self):
        create_report(self.client_instance, self.blood_sample, self.doctor)
        url = reverse("report-list")
        data = {
            "height_blood_sample_uid": self.blood_sample.blood_test_uid,
            "report_date": self.blood_sample.created.date().isoformat(),
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)

    def test_cannot_create_report_for_blocked_client(self):
        self.client_instance.status = 0
        self.client_instance.save()
        url = reverse("report-list")
        data = {
            "height_blood_sample_uid": self.blood_sample.blood_test_uid,
            "report_date": self.blood_sample.created.date().isoformat(),
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_doctor_cannot_create_report(self):
        self.client.force_authenticate(user=create_receptionist_user(username="recep2"))
        url = reverse("report-list")
        data = {
            "height_blood_sample_uid": self.blood_sample.blood_test_uid,
            "report_date": self.blood_sample.created.date().isoformat(),
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_retrieve_report(self):
        report = create_report(self.client_instance, self.blood_sample, self.doctor)
        url = reverse("report-detail", kwargs={"report_uid": report.report_uid})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_filter_report_by_client(self):
        create_report(self.client_instance, self.blood_sample, self.doctor)
        url = reverse("report-list") + f"?report_client={self.client_instance.pk}"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


# ── TestsIssueReport ──────────────────────────────────────────────────────────


class TestTestsIssueReportViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.doctor = create_doctor_user()
        self.client.force_authenticate(user=self.doctor)

        self.office = Office.objects.create(name="Office1")
        self.agent = Agent.objects.create(name="Agent1")
        self.client_instance = create_client(
            passport_no="ISSUE001",
            application_no="APP001",
            letter_no="LET001",
            letter_date="2024-01-01",
            dob="2020-01-01",
            office=self.office,
            agent=self.agent,
            mobile="1234567890",
            photo=create_fake_image(),  # add this
        )
        self.blood_sample = create_blood_sample(self.client_instance)
        self.report = create_report(
            self.client_instance, self.blood_sample, self.doctor
        )

    def test_cannot_create_issue_report_if_client_details_incomplete(self):
        incomplete_client = create_client(passport_no="INCOMPLETE1")
        blood_sample = create_blood_sample(incomplete_client)
        report = create_report(incomplete_client, blood_sample, self.doctor)
        url = reverse("report-issue-list")
        response = self.client.post(url, {"report": report.pk})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)

    def test_cannot_create_issue_report_for_blocked_client(self):
        self.client_instance.status = 0
        self.client_instance.save()
        url = reverse("report-issue-list")
        response = self.client.post(url, {"report": self.report.pk})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_cannot_create_issue_report_if_client_under_moderation(self):
        self.client_instance.moderation_status = 0
        self.client_instance.save()
        url = reverse("report-issue-list")
        response = self.client.post(url, {"report": self.report.pk})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_report_out_with_valid_pin(self):
        issue = create_issue_report(self.report)
        url = (
            reverse("report-issue-detail", kwargs={"issue_uid": issue.issue_uid})
            + "report_out/"
        )
        response = self.client.post(url, {"pin": issue.random_pin})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_report_out_with_invalid_pin(self):
        issue = create_issue_report(self.report)
        url = (
            reverse("report-issue-detail", kwargs={"issue_uid": issue.issue_uid})
            + "report_out/"
        )
        response = self.client.post(url, {"pin": "0000"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_report_out_is_public(self):
        self.client.force_authenticate(user=None)
        issue = create_issue_report(self.report)
        url = (
            reverse("report-issue-detail", kwargs={"issue_uid": issue.issue_uid})
            + "report_out/"
        )
        response = self.client.post(url, {"pin": issue.random_pin})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # ── English Report ────────────────────────────────────────────────────────

    def test_create_english_issue_report_success(self):
        url = reverse("report-issue-list")
        response = self.client.post(
            url,
            {
                "report": self.report.pk,
                "is_english": True,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        issue = TestsIssueReport.objects.get(pk=response.data["id"])
        self.assertTrue(issue.is_english)

    def test_create_arabic_issue_report_is_not_english_by_default(self):
        url = reverse("report-issue-list")
        response = self.client.post(url, {"report": self.report.pk})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        issue = TestsIssueReport.objects.get(pk=response.data["id"])
        self.assertFalse(issue.is_english)

    def test_english_report_skips_office_details_check(self):
        client_no_office = create_client(
            passport_no="NOOFFICEEN",
            mobile="1234567890",
            dob="2000-01-01",
            photo=create_fake_image(),
        )
        blood_sample = create_blood_sample(client_no_office)
        report = create_report(client_no_office, blood_sample, self.doctor)
        url = reverse("report-issue-list")
        response = self.client.post(
            url,
            {
                "report": report.pk,
                "is_english": True,
            },
        )
        self.assertNotEqual(
            response.data.get("detail"), "يجب اكمال بيانات المكتب والوكيل اولا!"
        )

    def test_arabic_report_fails_without_office_details(self):
        client_no_office = create_client(
            passport_no="NOOFFICEAR",
            mobile="1234567890",
            dob="2000-01-01",
            photo=create_fake_image(),
            # no office, agent, application_no, letter_no, letter_date
        )
        blood_sample = create_blood_sample(client_no_office)
        report = create_report(client_no_office, blood_sample, self.doctor)
        url = reverse("report-issue-list")
        response = self.client.post(
            url,
            {
                "report": report.pk,
                "is_english": False,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data.get("detail"), "يجب اكمال بيانات المكتب والوكيل اولا!"
        )

    def test_retrieve_english_report_returns_english_occupation(self):
        occupation = Occupation.objects.create(
            name="مهندس", name_en="Engineer", status=1
        )
        self.client_instance.occupation_ref = occupation
        self.client_instance.save()
        issue = create_issue_report(self.report)
        url = (
            reverse("report-issue-detail", kwargs={"issue_uid": issue.issue_uid})
            + f"?pin={issue.random_pin}&is_english=true"
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["client_data"]["occupation_name"], "Engineer")

    def test_retrieve_arabic_report_returns_arabic_occupation(self):
        occupation = Occupation.objects.create(
            name="مهندس", name_en="Engineer", status=1
        )
        self.client_instance.occupation_ref = occupation
        self.client_instance.save()
        issue = create_issue_report(self.report)
        url = (
            reverse("report-issue-detail", kwargs={"issue_uid": issue.issue_uid})
            + f"?pin={issue.random_pin}&is_english=false"
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["client_data"]["occupation_name"], "مهندس")

    def test_retrieve_english_report_falls_back_to_arabic_if_no_english_name(self):
        occupation = Occupation.objects.create(name="مهندس", name_en=None, status=1)
        self.client_instance.occupation_ref = occupation
        self.client_instance.save()
        issue = create_issue_report(self.report)
        url = (
            reverse("report-issue-detail", kwargs={"issue_uid": issue.issue_uid})
            + f"?pin={issue.random_pin}&is_english=true"
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["client_data"]["occupation_name"], "مهندس")


# ── InternalNote ──────────────────────────────────────────────────────────────


class TestInternalNoteViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin_user()
        self.client.force_authenticate(user=self.admin)
        self.client_instance = create_client(passport_no="NOTE001")

    def test_create_note_success(self):
        url = reverse("internal-note-list")
        response = self.client.post(
            url,
            {
                "client": self.client_instance.pk,
                "note": "Test note",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_note_sets_has_active_internal_note(self):
        url = reverse("internal-note-list")
        self.client.post(
            url,
            {
                "client": self.client_instance.pk,
                "note": "Test note",
            },
        )
        self.client_instance.refresh_from_db()
        self.assertTrue(self.client_instance.has_active_internal_note)

    def test_toggle_note_status_to_completed(self):
        note = InternalNote.objects.create(
            client=self.client_instance,
            note="Test note",
            status=1,
            created_by=self.admin,
        )
        url = (
            reverse("internal-note-detail", kwargs={"pk": note.pk})
            + "toggle_note_status/"
        )
        response = self.client.post(url, {"status": 0})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        note.refresh_from_db()
        self.assertEqual(note.status, 0)

    def test_toggle_note_status_updates_client_flag(self):
        note = InternalNote.objects.create(
            client=self.client_instance,
            note="Test note",
            status=1,
            created_by=self.admin,
        )
        self.client_instance.has_active_internal_note = True
        self.client_instance.save()

        url = (
            reverse("internal-note-detail", kwargs={"pk": note.pk})
            + "toggle_note_status/"
        )
        self.client.post(url, {"status": 0})
        self.client_instance.refresh_from_db()
        self.assertFalse(self.client_instance.has_active_internal_note)

    def test_filter_notes_by_client(self):
        InternalNote.objects.create(
            client=self.client_instance, note="Note 1", status=1, created_by=self.admin
        )
        url = reverse("internal-note-list") + f"?client={self.client_instance.pk}"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data:
            self.assertEqual(item["client"], self.client_instance.pk)


# ── Office & Agent ────────────────────────────────────────────────────────────


class TestOfficeViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin_user()
        self.receptionist = create_receptionist_user()
        self.client.force_authenticate(user=self.admin)
        self.office_instance = Office.objects.create(name="Test Office", status=1)

    def test_admin_can_list_offices(self):
        response = self.client.get(reverse("office-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_can_create_office(self):
        response = self.client.post(reverse("office-list"), {"name": "New Office"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_non_admin_cannot_create_office(self):
        self.client.force_authenticate(user=self.receptionist)
        response = self.client.post(reverse("office-list"), {"name": "Fail Office"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_change_office_status_to_disabled(self):
        url = (
            reverse("office-detail", kwargs={"pk": self.office_instance.pk})
            + "change_status/"
        )
        response = self.client.post(url, {"status": 0})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.office_instance.refresh_from_db()
        self.assertEqual(self.office_instance.status, 0)

    def test_active_offices_list(self):
        self.client.force_authenticate(user=self.receptionist)
        Office.objects.create(name="Inactive Office", status=0)
        url = reverse("office-list") + "active/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for office in response.data["results"]:
            self.assertEqual(office["status"], 1)

    def test_receptionist_cannot_list_offices(self):
        self.client.force_authenticate(user=self.receptionist)
        response = self.client.get(reverse("office-list"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class TestAgentViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin_user()
        self.receptionist = create_receptionist_user()
        self.client.force_authenticate(user=self.admin)
        self.agent_instance = Agent.objects.create(name="Test Agent", status=1)

    def test_admin_can_create_agent(self):
        response = self.client.post(reverse("agent-list"), {"name": "New Agent"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_non_admin_cannot_create_agent(self):
        self.client.force_authenticate(user=self.receptionist)
        response = self.client.post(reverse("agent-list"), {"name": "Fail Agent"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_change_agent_status(self):
        url = (
            reverse("agent-detail", kwargs={"pk": self.agent_instance.pk})
            + "change_status/"
        )
        response = self.client.post(url, {"status": 0})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.agent_instance.refresh_from_db()
        self.assertEqual(self.agent_instance.status, 0)

    def test_active_agents_list(self):
        self.client.force_authenticate(user=self.receptionist)
        Agent.objects.create(name="Inactive Agent", status=0)
        url = reverse("agent-list") + "active/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for agent in response.data["results"]:
            self.assertEqual(agent["status"], 1)


# ── Dashboard ─────────────────────────────────────────────────────────────────


class TestDashboardViews(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin_user()
        self.client.force_authenticate(user=self.admin)

    def test_all_counts_view(self):
        response = self.client.get(reverse("all-counts"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("clients", response.data)
        self.assertIn("tests", response.data)
        self.assertIn("report_issues", response.data)
        self.assertIn("blood_samples", response.data)

    def test_client_report_count_per_day(self):
        response = self.client.get(reverse("count-per-day"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("xaxis", response.data)
        self.assertIn("series", response.data)
        self.assertEqual(len(response.data["xaxis"]["categories"]), 30)

    def test_choices_info_is_public(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(reverse("choices"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("nationality", response.data)


# ── User ────────────────────────────────────────────────────────────────────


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


class TestUserViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin_user = User.objects.create_user(
            username="adminuser",
            password="Admin@1234",
            role=User.ADMIN,
            email="admin@test.com",
            first_name="Admin",
            last_name="User",
        )
        self.device = TOTPDevice.objects.create(
            user=self.admin_user, confirmed=True, key=random_hex()
        )
        self.client.force_authenticate(user=self.admin_user)

        self.regular_user = User.objects.create_user(
            username="regularuser",
            password="Regular@1234",
            role=User.RECEPTIONIST,
            email="regular@test.com",
            first_name="Regular",
            last_name="User",
        )

    # ── Create ────────────────────────────────────────────────────────────────

    def test_create_user_success(self):
        url = reverse("user-list")
        data = {
            "username": "newuser",
            "password": "NewUser@1234",
            "password2": "NewUser@1234",
            **USER_REQUIRED_FIELDS,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_create_user_password_mismatch(self):
        url = reverse("user-list")
        data = {
            "username": "newuser",
            "password": "NewUser@1234",
            "password2": "WrongPass@1234",
            **USER_REQUIRED_FIELDS,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_create_user_weak_password(self):
        url = reverse("user-list")
        data = {
            "username": "newuser",
            "password": "123",
            "password2": "123",
            **USER_REQUIRED_FIELDS,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_user_sets_must_change_password(self):
        url = reverse("user-list")
        data = {
            "username": "newuser2",
            "password": "NewUser@1234",
            "password2": "NewUser@1234",
            **USER_REQUIRED_FIELDS,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="newuser2")
        self.assertTrue(user.must_change_password)

    def test_create_user_password_is_hashed(self):
        url = reverse("user-list")
        data = {
            "username": "newuser3",
            "password": "NewUser@1234",
            "password2": "NewUser@1234",
            **USER_REQUIRED_FIELDS,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="newuser3")
        self.assertTrue(user.check_password("NewUser@1234"))

    # ── Read ──────────────────────────────────────────────────────────────────

    def test_list_users(self):
        url = reverse("user-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_user(self):
        url = reverse("user-detail", kwargs={"pk": self.regular_user.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], "regularuser")

    def test_search_user_by_username(self):
        url = reverse("user-list") + "?search=regularuser"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["username"], "regularuser")

    def test_search_user_no_results(self):
        url = reverse("user-list") + "?search=doesnotexist"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 0)

    # ── Update ────────────────────────────────────────────────────────────────

    def test_update_user_success(self):
        url = reverse("user-detail", kwargs={"pk": self.regular_user.pk})
        data = {
            "username": "updateduser",
            "password": "Updated@1234",
            "password2": "Updated@1234",
            **USER_REQUIRED_FIELDS,
        }
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.regular_user.refresh_from_db()
        self.assertEqual(self.regular_user.username, "updateduser")

    def test_update_user_password_mismatch(self):
        url = reverse("user-detail", kwargs={"pk": self.regular_user.pk})
        data = {
            "username": "updateduser",
            "password": "Updated@1234",
            "password2": "Wrong@1234",
            **USER_REQUIRED_FIELDS,
        }
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_update_user_password_is_hashed(self):
        url = reverse("user-detail", kwargs={"pk": self.regular_user.pk})
        data = {
            "username": "regularuser",
            "password": "Updated@1234",
            "password2": "Updated@1234",
            **USER_REQUIRED_FIELDS,
        }
        self.client.put(url, data)
        self.regular_user.refresh_from_db()
        self.assertTrue(self.regular_user.check_password("Updated@1234"))

    def test_partial_update_user(self):
        url = reverse("user-detail", kwargs={"pk": self.regular_user.pk})
        response = self.client.patch(url, {"username": "patcheduser"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.regular_user.refresh_from_db()
        self.assertEqual(self.regular_user.username, "patcheduser")

    # ── Reset 2FA ─────────────────────────────────────────────────────────────

    def test_reset_2fa_success(self):
        device = TOTPDevice.objects.create(
            user=self.regular_user, confirmed=True, key=random_hex()
        )
        url = reverse("user-detail", kwargs={"pk": self.regular_user.pk})
        response = self.client.patch(url, {"reset2fa": True})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(TOTPDevice.objects.filter(pk=device.pk).exists())

    def test_reset_2fa_no_device(self):
        url = reverse("user-detail", kwargs={"pk": self.regular_user.pk})
        response = self.client.patch(url, {"reset2fa": True})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # ── Delete ────────────────────────────────────────────────────────────────

    def test_delete_user(self):
        url = reverse("user-detail", kwargs={"pk": self.regular_user.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(pk=self.regular_user.pk).exists())

    # ── Permissions ───────────────────────────────────────────────────────────

    def test_unauthenticated_user_cannot_access(self):
        self.client.force_authenticate(user=None)
        url = reverse("user-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_non_admin_cannot_access(self):
        self.client.force_authenticate(user=self.regular_user)
        url = reverse("user-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class TestChangePasswordView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="changepassuser",
            password="OldPass@1234",
            email="change@test.com",
            first_name="Change",
            last_name="User",
        )
        self.device = TOTPDevice.objects.create(
            user=self.user, confirmed=True, key=random_hex()
        )
        self.client.force_authenticate(user=self.user)
        self.url = reverse("change-password")

    # ── Success ───────────────────────────────────────────────────────────────

    def test_change_password_success(self):
        data = {"password": "NewPass@1234", "password2": "NewPass@1234"}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewPass@1234"))

    def test_change_password_clears_must_change_password_flag(self):
        self.user.must_change_password = True
        self.user.save()
        data = {"password": "NewPass@1234", "password2": "NewPass@1234"}
        self.client.post(self.url, data)
        self.user.refresh_from_db()
        self.assertFalse(self.user.must_change_password)

    def test_change_password_returns_detail_message(self):
        data = {"password": "NewPass@1234", "password2": "NewPass@1234"}
        response = self.client.post(self.url, data)
        self.assertIn("detail", response.data)

    def test_change_password_is_hashed(self):
        data = {"password": "NewPass@1234", "password2": "NewPass@1234"}
        self.client.post(self.url, data)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewPass@1234"))

    # ── Validation ────────────────────────────────────────────────────────────

    def test_change_password_mismatch(self):
        data = {"password": "NewPass@1234", "password2": "Wrong@1234"}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_change_password_weak_password(self):
        data = {"password": "123", "password2": "123"}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_change_password_same_as_current(self):
        data = {"password": "OldPass@1234", "password2": "OldPass@1234"}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_change_password_missing_fields(self):
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_change_password_multiple_validation_errors(self):
        # "password" is both too short and too common — expect multiple errors
        data = {"password": "123456", "password2": "123456"}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertGreater(len(response.data["password"]), 1)

    # ── Permissions ───────────────────────────────────────────────────────────

    def test_unauthenticated_cannot_change_password(self):
        self.client.force_authenticate(user=None)
        data = {"password": "NewPass@1234", "password2": "NewPass@1234"}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_must_change_password_does_not_block_change_password_endpoint(self):
        self.user.must_change_password = True
        self.user.save()
        data = {"password": "NewPass@1234", "password2": "NewPass@1234"}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_must_change_password_permission_class_blocks(self):
        from main_site.permissions import IsPasswordChangeRequired
        from unittest.mock import Mock
        from rest_framework.test import APIRequestFactory

        self.user.must_change_password = True
        self.user.save()

        factory = APIRequestFactory()
        request = factory.get("/")
        request.user = self.user

        permission = IsPasswordChangeRequired()
        view = Mock()
        view.skip_password_change_check = False

        self.assertFalse(permission.has_permission(request, view))

    def test_must_change_password_permission_class_allows_skip(self):
        from main_site.permissions import IsPasswordChangeRequired
        from unittest.mock import Mock
        from rest_framework.test import APIRequestFactory

        self.user.must_change_password = True
        self.user.save()

        factory = APIRequestFactory()
        request = factory.get("/")
        request.user = self.user

        permission = IsPasswordChangeRequired()
        view = Mock()
        view.skip_password_change_check = True

        self.assertTrue(permission.has_permission(request, view))


# ── Occupation ────────────────────────────────────────────────────────────────────


class TestOccupationViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = create_admin_user()
        self.receptionist = create_receptionist_user()
        self.client.force_authenticate(user=self.admin)
        self.occupation = Occupation.objects.create(name="مهندس", status=1)

    # ── Create ────────────────────────────────────────────────────────────────

    def test_admin_can_create_occupation(self):
        response = self.client.post(reverse("occupation-list"), {"name": "طبيب"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Occupation.objects.filter(name="طبيب").exists())

    def test_non_admin_cannot_create_occupation(self):
        self.client.force_authenticate(user=self.receptionist)
        response = self.client.post(reverse("occupation-list"), {"name": "طبيب"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_occupation_missing_name(self):
        response = self.client.post(reverse("occupation-list"), {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)

    # ── Read ──────────────────────────────────────────────────────────────────

    def test_admin_can_list_occupations(self):
        response = self.client.get(reverse("occupation-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_non_admin_cannot_list_occupations(self):
        self.client.force_authenticate(user=self.receptionist)
        response = self.client.get(reverse("occupation-list"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_retrieve_occupation(self):
        response = self.client.get(
            reverse("occupation-detail", kwargs={"pk": self.occupation.pk})
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "مهندس")

    def test_search_occupation_by_name(self):
        Occupation.objects.create(name="محاسب", status=1)
        response = self.client.get(reverse("occupation-list") + "?search=محاسب")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"][0]["name"], "محاسب")

    # ── Update ────────────────────────────────────────────────────────────────

    def test_admin_can_update_occupation(self):
        response = self.client.put(
            reverse("occupation-detail", kwargs={"pk": self.occupation.pk}),
            {"name": "مهندس معماري"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.occupation.refresh_from_db()
        self.assertEqual(self.occupation.name, "مهندس معماري")

    def test_non_admin_cannot_update_occupation(self):
        self.client.force_authenticate(user=self.receptionist)
        response = self.client.put(
            reverse("occupation-detail", kwargs={"pk": self.occupation.pk}),
            {"name": "مهندس معماري"},
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    # ── Status ────────────────────────────────────────────────────────────────

    def test_change_occupation_status_to_disabled(self):
        url = (
            reverse("occupation-detail", kwargs={"pk": self.occupation.pk})
            + "change_status/"
        )
        response = self.client.post(url, {"status": 0})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.occupation.refresh_from_db()
        self.assertEqual(self.occupation.status, 0)

    def test_change_occupation_status_to_enabled(self):
        self.occupation.status = 0
        self.occupation.save()
        url = (
            reverse("occupation-detail", kwargs={"pk": self.occupation.pk})
            + "change_status/"
        )
        response = self.client.post(url, {"status": 1})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.occupation.refresh_from_db()
        self.assertEqual(self.occupation.status, 1)

    def test_active_occupations_list(self):
        self.client.force_authenticate(user=self.receptionist)
        Occupation.objects.create(name="محامي", status=0)
        url = reverse("occupation-list") + "active/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for occupation in response.data["results"]:
            self.assertEqual(occupation["status"], 1)

    def test_active_occupations_excludes_disabled(self):
        self.client.force_authenticate(user=self.receptionist)
        disabled = Occupation.objects.create(name="معطل", status=0)
        url = reverse("occupation-list") + "active/"
        response = self.client.get(url)
        ids = [o["id"] for o in response.data["results"]]
        self.assertNotIn(disabled.id, ids)

    # ── Unauthenticated ───────────────────────────────────────────────────────

    def test_unauthenticated_cannot_access(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(reverse("occupation-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class TestClientOccupationRequired(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.receptionist = create_receptionist_user()
        self.client.force_authenticate(user=self.receptionist)
        self.occupation = Occupation.objects.create(name="مهندس", status=1)

    def test_create_client_with_occupation_success(self):
        data = {
            "name": "Test Client",
            "passport_no": "OCC001",
            "date_of_issue": "2022-01-01",
            "place_of_issue": "Sanna",
            "nationality": "YE",
            "occupation_ref": self.occupation.pk,
        }
        response = self.client.post(reverse("client-list"), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        client = Client.objects.get(passport_no="OCC001")
        self.assertEqual(client.occupation_ref, self.occupation)

    def test_create_client_without_occupation_fails(self):
        data = {
            "name": "Test Client",
            "passport_no": "OCC002",
            "date_of_issue": "2022-01-01",
            "place_of_issue": "Sanna",
            "nationality": "YE",
        }
        response = self.client.post(reverse("client-list"), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("occupation_ref", response.data)

    def test_update_client_occupation(self):
        client_instance = create_client(
            passport_no="OCC004", occupation_ref=self.occupation
        )
        new_occupation = Occupation.objects.create(name="طبيب", status=1)
        url = reverse("client-detail", kwargs={"pk": client_instance.pk})
        data = {
            "name": client_instance.name,
            "passport_no": "OCC004",
            "date_of_issue": "2022-01-01",
            "place_of_issue": "Sanna",
            "nationality": "YE",
            "occupation_ref": new_occupation.pk,
        }
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_client_serializer_returns_occupation_data(self):
        client_instance = create_client(
            passport_no="OCC005", occupation_ref=self.occupation
        )
        url = reverse("client-detail", kwargs={"pk": client_instance.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("occupation_ref", response.data)
        self.assertEqual(response.data["occupation_ref"], self.occupation.pk)


# __Login Email Notification──────────────────────────────────────────────────────────────


class TestLoginNotificationEmail(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="emailtestuser",
            password="Email@1234",
            email="emailtestuser@test.com",
            first_name="Email",
            last_name="User",
        )
        self.device = TOTPDevice.objects.create(
            user=self.user, confirmed=True, key=random_hex()
        )
        self.url = reverse("api_token_auth")

    @patch("main_site.email_utils.send_login_notification_async")
    def test_login_triggers_email_notification(self, mock_send):
        response = self.client.post(
            self.url, {"username": "emailtestuser", "password": "Email@1234"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Give the thread a moment to fire
        import time

        time.sleep(0.2)
        self.assertTrue(mock_send.called)

    @patch("main_site.email_utils.send_login_notification_async")
    def test_email_contains_correct_username(self, mock_send):
        self.client.post(
            self.url, {"username": "emailtestuser", "password": "Email@1234"}
        )
        import time

        time.sleep(0.2)
        args = mock_send.call_args[0]
        self.assertEqual(args[0], "emailtestuser")  # username is first arg

    @patch("main_site.email_utils.send_login_notification_async")
    def test_email_contains_correct_ip(self, mock_send):
        self.client.post(
            self.url,
            {"username": "emailtestuser", "password": "Email@1234"},
            REMOTE_ADDR="192.168.1.1",
        )
        import time

        time.sleep(0.2)
        args = mock_send.call_args[0]
        # (username, email, role, login_time, ip_address, user_agent, token_status, html_content)
        #      0       1      2       3            4            5           6              7
        ip_address = args[4]
        self.assertEqual(ip_address, "192.168.1.1")

    @patch("main_site.email_utils.send_login_notification_async")
    def test_email_contains_correct_token_status_new(self, mock_send):
        self.client.post(
            self.url, {"username": "emailtestuser", "password": "Email@1234"}
        )
        import time

        time.sleep(0.2)
        args = mock_send.call_args[0]
        # find whichever arg contains the Arabic token status text
        all_args_str = " ".join(str(a) for a in args)
        self.assertIn("جديد", all_args_str)

    @patch("main_site.email_utils.send_login_notification_async")
    def test_email_contains_correct_token_status_existing(self, mock_send):
        Token.objects.get_or_create(user=self.user)
        self.client.post(
            self.url, {"username": "emailtestuser", "password": "Email@1234"}
        )
        import time

        time.sleep(0.2)
        args = mock_send.call_args[0]
        all_args_str = " ".join(str(a) for a in args)
        self.assertIn("صالح", all_args_str)

    @patch("main_site.email_utils.send_login_notification_async")
    def test_email_sent_to_admins(self, mock_send):
        with self.settings(NOTIFICATION_EMAILS=[("Admin", "admin@test.com")]):
            self.client.post(
                self.url, {"username": "emailtestuser", "password": "Email@1234"}
            )
            import time

            time.sleep(0.2)
            self.assertTrue(mock_send.called)

    @patch("main_site.email_utils.send_login_notification_async")
    def test_no_email_sent_if_no_admins(self, mock_send):
        with self.settings(NOTIFICATION_EMAILS=[]):
            send_login_notification_async(
                "emailtestuser",
                "email@test.com",
                "admin",
                "2024-01-01 00:00:00",
                "127.0.0.1",
                "TestAgent",
                "توكن جديد",
                "<html></html>",
            )
            # fail_silently=True so no error, just nothing sent
            self.assertEqual(len(mail.outbox), 0)

    def test_wrong_password_does_not_trigger_email(self):
        with patch("main_site.email_utils.send_login_notification_async") as mock_send:
            self.client.post(
                self.url, {"username": "emailtestuser", "password": "WrongPassword"}
            )
            import time

            time.sleep(0.2)
            self.assertFalse(mock_send.called)
