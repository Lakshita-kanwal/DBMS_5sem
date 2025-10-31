from django.test import TestCase
from django.urls import reverse
from io import BytesIO


class CSVUploadTests(TestCase):
    def test_upload_basic_csv(self):
        csv_content = (
            "type,registration_number,capacity,active,last_mileage\n"
            "bus,KA01AB1234,50,True,12000\n"
            "type,name,license_number,phone\n"
            "driver,John Doe,D12345,9999999999\n"
        )
        response = self.client.post(reverse('bus:upload_csv'), {'csv_file': BytesIO(csv_content.encode('utf-8'))}, format='multipart')
        # after successful upload we expect a redirect
        self.assertIn(response.status_code, (302, 200))
from django.test import TestCase

# Create your tests here.
