import re

from django import forms

from .models import Order


class OrderForm(forms.ModelForm):

    class Meta:
        model = Order
        fields = ['first_name', 'last_name', 'phone', 'email', 'address_line_1', 'address_line_2',
                  'area', 'drop_point', 'order_note']

    def __init__(self, *args, **kwargs):
        super(OrderForm, self).__init__(*args, **kwargs)
        self.fields['first_name'].widget.attrs['placeholder'] = 'First name'
        self.fields['last_name'].widget.attrs['placeholder'] = 'Last name'
        self.fields['phone'].widget.attrs['placeholder'] = '01XXXXXXXXX'
        self.fields['email'].widget.attrs['placeholder'] = 'you@example.com'
        self.fields['address_line_1'].widget.attrs['placeholder'] = 'House, road'
        self.fields['address_line_2'].widget.attrs['placeholder'] = 'Building / floor (optional)'
        self.fields['area'].widget.attrs['placeholder'] = 'e.g. Mohammadpur'
        self.fields['order_note'].widget.attrs['placeholder'] = 'Anything the kitchen or pilot should know? (optional)'
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'


class DemoPaymentForm(forms.Form):
    # demo mobile wallet form for bKash and Nagad sandbox checkout
    wallet_number = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '01XXXXXXXXX',
            'autocomplete': 'off',
        }),
    )
    otp = forms.CharField(
        max_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '6-digit demo OTP (123456)',
            'autocomplete': 'off',
        }),
    )
    pin = forms.CharField(
        max_length=5,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Demo wallet PIN',
            'autocomplete': 'off',
        }),
    )

    def clean_wallet_number(self):
        number = self.cleaned_data['wallet_number'].strip().replace(' ', '').replace('-', '')
        if not re.match(r'^01[3-9]\d{8}$', number):
            raise forms.ValidationError('Enter a valid 11-digit Bangladeshi mobile number (e.g. 01700000001).')
        return number
