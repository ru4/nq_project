from django.test import TestCase
from django.urls import reverse
from django_otp.oath import totp
from django_otp.util import random_hex
from rest_framework import status
from rest_framework.test import APIClient

from ..models import User, Client, Report, ClientHeight


class TestTOTPCreateView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.force_authenticate(user=self.user)

    def test_get_totp_create_view(self):
        url = reverse('totp-create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIsNotNone(response.data)


from django_otp.plugins.otp_totp.models import TOTPDevice


class TestTOTPVerifyView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.device = self.user.totpdevice_set.create(confirmed=False)
        self.client.force_authenticate(user=self.user)

    def test_verify_totp_device(self):
        otp = totp(self.device.bin_key)

        url = reverse('totp-login', kwargs={'token': otp})

        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data.get('token'))
        self.assertTrue(response.data.get('user'))
        self.assertTrue(self.device.verify_token(otp))


class TestLogoutView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.device = TOTPDevice.objects.create(user=self.user, confirmed=True, key=random_hex())
        self.client.force_authenticate(user=self.user)

    def test_logout_view(self):
        url = reverse('log_out')
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.device.refresh_from_db()
        self.assertFalse(self.device.confirmed)


class TestClientViewSet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpassword', role=User.RECEPTIONIST)
        self.device = TOTPDevice.objects.create(user=self.user, confirmed=True, key=random_hex())
        self.client.force_authenticate(user=self.user)

    def test_create_client(self):
        data = {
            'name': 'Test Client',
            'passport_no': '123456789',
            'date_of_issue': '2022-01-01',
            'place_of_issue': 'sanna',
            'nationality': 'YE',
            'occupation': 'Engineer',
        }
        url = reverse('client-list')
        response = self.client.post(url, data=data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Client.objects.count(), 1)


class TestReportViewSet(TestCase):
    def setUp(self):
        self.api_client = APIClient()  # Create an instance of APIClient
        self.user = User.objects.create_user(username='testuser', password='testpassword', role=User.DOCTOR)
        self.device = TOTPDevice.objects.create(user=self.user, confirmed=True, key=random_hex())
        self.api_client.force_authenticate(user=self.user)  # Authenticate the API client with the user
        self.client = Client.objects.create(name='Test Client', passport_no='123456789', date_of_issue='2022-01-01',
                                            place_of_issue='sanna', nationality='YE', occupation='Engineer')
        self.client_height = ClientHeight.objects.create(client=self.client, height=180, blood_test_uid='B123456789')

    def test_create_report(self):
        data = {
            'height_blood_sample_uid': self.client_height.blood_test_uid,
            'report_date': '2023-05-01',
            'result': 0,
            'report_doctor2': self.user.id,
        }
        url = reverse('report-list')
        response = self.api_client.post(url, data=data)  # Use the API client for making requests
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Report.objects.count(), 1)
