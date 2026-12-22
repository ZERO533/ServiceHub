from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from .models import FaceVerification, User, VerificationDocument


class FaceVerificationTests(TestCase):
    def setUp(self):
        self.provider = User.objects.create_user(
            "providerface", password="safe-password", role="provider"
        )
        self.face = FaceVerification.objects.create(
            user=self.provider,
            consent_given=True,
            selfie_file=SimpleUploadedFile("selfie.jpg", b"face-data"),
            status=FaceVerification.Status.PENDING,
        )

    def test_face_file_is_staff_only(self):
        self.client.login(username="providerface", password="safe-password")
        response = self.client.get(
            f"/accounts/face-verification/{self.face.pk}/selfie/private-file/"
        )
        self.assertEqual(response.status_code, 404)

    def test_verified_requires_document_and_approved_face(self):
        self.face.status = FaceVerification.Status.APPROVED
        self.face.save()
        VerificationDocument.objects.create(
            user=self.provider,
            document_type="pan",
            document_number_last4="1234",
            document_file=SimpleUploadedFile("pan.pdf", b"%PDF"),
            status=VerificationDocument.Status.APPROVED,
        )
        self.assertTrue(self.provider.is_verified)


# Create your tests here.
