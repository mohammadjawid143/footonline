from django import forms
from django.core.validators import RegexValidator

class QuantityForm(forms.Form):
    quantity = forms.IntegerField(min_value=0,max_value=99)

class CheckoutForm(forms.Form):
    recipient = forms.CharField(max_length=100)
    phone = forms.CharField(max_length=30, validators=[RegexValidator(r'^\+?[0-9 ()-]{6,30}$','Enter a valid phone number.')])
    address = forms.CharField(max_length=500,widget=forms.Textarea(attrs={'rows':3}))
    checkout_key = forms.UUIDField(widget=forms.HiddenInput)
