import io
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import UserProfile

User = get_user_model()
TEMP_MEDIA_ROOT = tempfile.mkdtemp()


def make_test_image(name='avatar.png'):
    file_obj = io.BytesIO()
    image = Image.new('RGB', (40, 40), color=(37, 99, 235))
    image.save(file_obj, 'PNG')
    file_obj.seek(0)
    return SimpleUploadedFile(name, file_obj.read(), content_type='image/png')


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class UserProfileModuleTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user = User.objects.create_user(
            username='abdurahmon',
            email='abdurahmon@example.com',
            password='OldPassword123!',
            first_name='Abdurahmon',
            last_name='Rahimov',
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='OtherPassword123!',
        )
        self.profile_url = reverse('user_profiles:profile')
        self.password_url = reverse('user_profiles:change_password')

    def test_profile_requires_authentication(self):
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, 401)

    def test_profile_auto_created_on_user_creation(self):
        self.assertTrue(UserProfile.objects.filter(user=self.user).exists())

    def test_get_and_patch_user_info_json(self):
        self.client.force_login(self.user)
        get_resp = self.client.get(self.profile_url)
        self.assertEqual(get_resp.status_code, 200)
        self.assertEqual(get_resp.json()['username'], 'abdurahmon')

        patch_resp = self.client.patch(
            self.profile_url,
            data={
                'first_name': 'Abdurahmonbek',
                'last_name': 'Rahimjonov',
                'phone': '+998901234567',
                'bio': 'Toshkentlik mijoz',
            },
            content_type='application/json',
        )
        self.assertEqual(patch_resp.status_code, 200)
        self.user.refresh_from_db()
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Abdurahmonbek')
        self.assertEqual(self.user.profile.phone, '+998901234567')
        self.assertEqual(self.user.profile.bio, 'Toshkentlik mijoz')

    def test_upload_and_remove_avatar_multipart(self):
        self.client.force_login(self.user)
        avatar_file = make_test_image('me.png')
        upload_resp = self.client.post(
            self.profile_url,
            data={
                'first_name': 'Abdurahmon',
                'last_name': 'Rahimov',
                'email': 'abdurahmon@example.com',
                'avatar': avatar_file,
            },
        )
        self.assertEqual(upload_resp.status_code, 200)
        self.user.profile.refresh_from_db()
        self.assertTrue(bool(self.user.profile.avatar))
        self.assertIsNotNone(upload_resp.json()['profile']['avatar'])

        remove_resp = self.client.patch(
            self.profile_url,
            data={'remove_avatar': True},
            content_type='application/json',
        )
        self.assertEqual(remove_resp.status_code, 200)
        self.user.profile.refresh_from_db()
        self.assertFalse(bool(self.user.profile.avatar))

    def test_update_email_rejects_duplicate(self):
        self.client.force_login(self.user)
        resp = self.client.patch(
            self.profile_url,
            data={'email': 'other@example.com'},
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn('email', resp.json()['errors'])

    def test_change_password_success_keeps_session(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            self.password_url,
            data={
                'old_password': 'OldPassword123!',
                'new_password': 'NewStrongPass456!',
                'confirm_password': 'NewStrongPass456!',
            },
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('NewStrongPass456!'))
        self.assertEqual(self.client.get(self.profile_url).status_code, 200)

    def test_change_password_rejects_wrong_old_password(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            self.password_url,
            data={
                'old_password': 'WrongPassword!',
                'new_password': 'NewStrongPass456!',
                'confirm_password': 'NewStrongPass456!',
            },
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 400)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('OldPassword123!'))
