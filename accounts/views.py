import logging
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages, auth
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import SetPasswordForm, PasswordChangeForm
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import PermissionDenied
from django.db import transaction, IntegrityError
from django.utils.http import urlsafe_base64_decode
from django.views.decorators.http import require_POST
from vendor.forms import VenderForm
from vendor.models import Vendor
from .forms import UserForm, UserProfileForm
from .models import User, UserProfile
from .throttle import throttle
from .utils import detectUser, send_verification_email, activation_token

logger = logging.getLogger(__name__)

def check_role_vendor(user):
    if user.role == User.VENDOR: return True
    raise PermissionDenied

def check_role_customer(user):
    if user.role == User.CUSTOMER: return True
    raise PermissionDenied

def _mail(request, user, subject, template):
    try:
        send_verification_email(request, user, subject, template)
    except Exception:
        logger.exception('Account email delivery failed')
        return False
    return True

def _register(request, vendor=False):
    if request.user.is_authenticated: return redirect('myAccount')
    form = UserForm(request.POST if request.method == 'POST' else None)
    v_form = VenderForm(request.POST or None, request.FILES or None) if vendor else None
    if request.method == 'POST':
        valid = form.is_valid()
        vendor_valid = v_form.is_valid() if vendor else True
        if valid and vendor_valid:
            try:
                with transaction.atomic():
                    user = form.save(commit=False)
                    user.role = User.VENDOR if vendor else User.CUSTOMER
                    user.set_password(form.cleaned_data['password'])
                    user.save()
                    if vendor:
                        restaurant = v_form.save(commit=False)
                        restaurant.user = user
                        restaurant.user_profile = UserProfile.objects.get(user=user)
                        restaurant.save()
            except IntegrityError:
                form.add_error(None, 'An account with these details already exists.')
            else:
                if _mail(request, user, 'Activate your account', 'accounts/emails/account_verification_email.html'):
                    messages.success(request, 'Registration successful. Check your email to activate your account.')
                else:
                    messages.warning(request, 'Account created, but email delivery failed. Use Resend activation.')
                return redirect('login')
    return render(request, 'accounts/registervendor.html' if vendor else 'accounts/registeruser.html', {'form': form, 'v_form': v_form})

@throttle("register", 15)
def registerUser(request): return _register(request)
@throttle("register", 15)
def registerVendor(request): return _register(request, vendor=True)

def _get_user(uidb64):
    try: return User.objects.get(pk=urlsafe_base64_decode(uidb64).decode())
    except (TypeError, ValueError, OverflowError, User.DoesNotExist): return None

def activate(request, uidb64, token):
    user = _get_user(uidb64)
    if user and not user.is_active and not user.email_verified and activation_token.check_token(user, token):
        user.is_active = True
        user.email_verified = True
        user.save(update_fields=['is_active','email_verified'])
        messages.success(request, 'Account activated. Please sign in.')
    else: messages.error(request, 'Invalid or expired activation link.')
    return redirect('login')

@throttle("login", 30)
def login(request):
    if request.user.is_authenticated: return redirect('myAccount')
    if request.method == 'POST':
        user = auth.authenticate(request, email=request.POST.get('email','').strip().lower(), password=request.POST.get('password',''))
        if user:
            auth.login(request, user)
            return redirect('myAccount')
        messages.error(request, 'Invalid credentials or inactive account.')
    return render(request, 'accounts/login.html')

@require_POST
def logout(request):
    auth.logout(request)
    return redirect('login')

@login_required
def myAccount(request): return redirect(detectUser(request.user))

@login_required
@user_passes_test(check_role_customer)
def customerDashboard(request):
    return render(request, 'accounts/customerDashboard.html', {'orders': request.user.orders.all()[:10]})

@login_required
@user_passes_test(check_role_vendor)
def vendorDashboard(request):
    from marketplace.models import VendorOrder
    from django.db.models import Sum
    vendor = get_object_or_404(Vendor, user=request.user)
    orders = VendorOrder.objects.filter(vendor=vendor)
    return render(request, 'accounts/vendorDashboard.html', {'vendor': vendor, 'orders': orders[:10], 'order_count': orders.count(), 'revenue': orders.filter(status='delivered',order__currency=settings.CURRENCY_CODE).aggregate(total=Sum('total'))['total'] or 0})

@throttle("reset", 10)
def forgot_password(request):
    if request.method == 'POST':
        user = User.objects.filter(email__iexact=request.POST.get('email','').strip(), is_active=True).first()
        if user: _mail(request, user, 'Reset your password', 'accounts/emails/reset_password_email.html')
        messages.info(request, 'If an eligible account exists, an email has been requested.')
        return redirect('login')
    return render(request, 'accounts/forgot_password.html')

@throttle("activation", 10)
def resend_activation(request):
    if request.method == 'POST':
        user = User.objects.filter(email__iexact=request.POST.get('email','').strip(), is_active=False, is_admin=False, email_verified=False).first()
        if user: _mail(request, user, 'Activate your account', 'accounts/emails/account_verification_email.html')
        messages.info(request, 'If an eligible account exists, an activation email has been requested.')
        return redirect('login')
    return render(request, 'accounts/resend.html')

def reset_password_validate(request, uidb64, token):
    user = _get_user(uidb64)
    if user and user.is_active and default_token_generator.check_token(user, token):
        request.session['password_reset'] = {'uid': user.pk, 'token': token}
        return redirect('reset_password')
    messages.error(request, 'Invalid or expired reset link.')
    return redirect('forgot_password')

def reset_password(request):
    data = request.session.get('password_reset', {})
    user = User.objects.filter(pk=data.get('uid'), is_active=True).first()
    if not user or not default_token_generator.check_token(user, data.get('token','')):
        request.session.pop('password_reset', None)
        return redirect('forgot_password')
    form = SetPasswordForm(user, request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        request.session.pop('password_reset', None)
        messages.success(request, 'Password reset successfully.')
        return redirect('login')
    return render(request, 'accounts/password_form.html', {'form':form, 'heading':'Reset password'})

@login_required
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        auth.update_session_auth_hash(request, user)
        messages.success(request, 'Password updated.')
        return redirect('myAccount')
    return render(request, 'accounts/password_form.html', {'form':form, 'heading':'Change password'})

@login_required
@user_passes_test(check_role_customer)
def customer_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    form = UserProfileForm(request.POST if request.method == 'POST' else None, request.FILES or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile saved.')
        return redirect('customerDashboard')
    return render(request, 'accounts/password_form.html', {'form':form, 'heading':'Edit profile'})
