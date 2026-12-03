from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import PasswordResetTokenGenerator, default_token_generator
from django.core.mail import EmailMessage
from django.conf import settings
from django.urls import reverse

class ActivationTokenGenerator(PasswordResetTokenGenerator):
    key_salt = 'foodonline.account.activation'
    def _make_hash_value(self, user, timestamp):
        return f'{super()._make_hash_value(user, timestamp)}{user.is_active}{user.email_verified}'

activation_token = ActivationTokenGenerator()

def detectUser(user):
    if user.is_admin: return '/admin/'
    if user.role == user.VENDOR: return 'vendorDashboard'
    if user.role == user.CUSTOMER: return 'customerDashboard'
    return 'home'

def send_verification_email(request, user, mail_subject, email_template):
    activating = 'account_verification' in email_template
    generator = activation_token if activating else default_token_generator
    path = reverse('activate' if activating else 'reset_password_validate', kwargs={'uidb64':urlsafe_base64_encode(force_bytes(user.pk)), 'token':generator.make_token(user)})
    message = render_to_string(email_template, {'user':user, 'link':request.build_absolute_uri(path)})
    EmailMessage(mail_subject, message, settings.DEFAULT_FROM_EMAIL, [user.email]).send()
