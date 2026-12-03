from django import forms
from django.contrib.auth.password_validation import validate_password
from .models import User, UserProfile
from .validators import allow_only_images_validator

class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password']
    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email
    def clean(self):
        data = super().clean()
        password = data.get('password')
        if password and password != data.get('confirm_password'):
            self.add_error('confirm_password', 'Passwords do not match.')
        if password:
            candidate = User(**{k: data.get(k, '') for k in ('first_name','last_name','username','email')})
            try:
                validate_password(password, candidate)
            except forms.ValidationError as exc:
                self.add_error('password', exc)
        return data

class UserProfileForm(forms.ModelForm):
    profile_picture = forms.ImageField(required=False, validators=[allow_only_images_validator])
    cover_photo = forms.ImageField(required=False, validators=[allow_only_images_validator])
    latitude = forms.DecimalField(required=False, min_value=-90, max_value=90, max_digits=9, decimal_places=6)
    longitude = forms.DecimalField(required=False, min_value=-180, max_value=180, max_digits=9, decimal_places=6)
    class Meta:
        model = UserProfile
        fields = ['profile_picture', 'cover_photo', 'address', 'country', 'state', 'city', 'pin_code', 'latitude', 'longitude']
