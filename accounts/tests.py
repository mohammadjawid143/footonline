from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from .models import User, UserProfile
from .utils import activation_token

@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class AccountTests(TestCase):
    def setUp(self):
        cache.clear()
    def data(self):
        return {'first_name':'Jane','last_name':'Example','username':'jane','email':'Jane@EXAMPLE.com','password':'Long!pass-729-Secret','confirm_password':'Long!pass-729-Secret'}
    def test_registration_activation(self):
        self.assertEqual(self.client.post(reverse('registerUser'),self.data()).status_code,302)
        user = User.objects.get(email='jane@example.com')
        self.assertFalse(user.is_active)
        self.assertTrue(user.check_password(self.data()['password']))
        self.assertTrue(UserProfile.objects.filter(user=user).exists())
        self.assertEqual(len(mail.outbox),1)
        token = activation_token.make_token(user)
        url = reverse('activate',kwargs={'uidb64':urlsafe_base64_encode(force_bytes(user.pk)),'token':token})
        self.client.get(url)
        user.refresh_from_db()
        self.assertTrue(user.is_active and user.email_verified)
        self.assertFalse(activation_token.check_token(user,token))
    def test_invalid_vendor_form_does_not_create_user(self):
        self.assertEqual(self.client.post(reverse('registerVendor'),self.data()).status_code,200)
        self.assertFalse(User.objects.exists())
    def test_weak_password_rejected(self):
        data = self.data(); data.update(password='12345678',confirm_password='12345678')
        self.client.post(reverse('registerUser'),data)
        self.assertFalse(User.objects.exists())
    def test_reset_requires_token_and_invalidates_session(self):
        user = User.objects.create_user('Jane','Example','jane','jane@example.com','Old-password!123')
        user.is_active=True; user.email_verified=True; user.save()
        payload={'new_password1':'New-strong!729Secret','new_password2':'New-strong!729Secret'}
        self.assertRedirects(self.client.post(reverse('reset_password'),payload),reverse('forgot_password'))
        token=default_token_generator.make_token(user)
        self.client.get(reverse('reset_password_validate',kwargs={'uidb64':urlsafe_base64_encode(force_bytes(user.pk)),'token':token}))
        self.assertRedirects(self.client.post(reverse('reset_password'),payload),reverse('login'))
        user.refresh_from_db(); self.assertTrue(user.check_password(payload['new_password1']))
        self.assertNotIn('password_reset',self.client.session)
        self.assertFalse(default_token_generator.check_token(user,token))
    def test_reset_token_cannot_activate_account(self):
        user=User.objects.create_user('Jane','Example','jane','jane@example.com','Secret-pass!123')
        token=default_token_generator.make_token(user)
        self.client.get(reverse('activate',kwargs={'uidb64':urlsafe_base64_encode(force_bytes(user.pk)),'token':token}))
        user.refresh_from_db(); self.assertFalse(user.is_active)
    def test_logout_requires_post(self):
        self.assertEqual(self.client.get(reverse('logout')).status_code,405)
