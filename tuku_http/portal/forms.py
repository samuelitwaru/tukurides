from django import forms

from core.models import Passenger, PaymentMethod, Rider, Tuku, User

_INPUT = 'w-full border border-slate-300 rounded-lg px-3 py-2 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent'
_SELECT = _INPUT + ' bg-white'


class RiderForm(forms.Form):
    name = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'Full name'}),
    )
    phone_code = forms.CharField(
        max_length=10,
        widget=forms.TextInput(attrs={'class': _INPUT, 'placeholder': '+256'}),
    )
    phone_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': _INPUT, 'placeholder': '700000000'}),
    )
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={'class': _INPUT, 'placeholder': 'Leave blank to keep current'}),
    )
    license_number = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'e.g. DL-123456'}),
    )

    def __init__(self, *args, **kwargs):
        self.rider_instance = kwargs.pop('rider_instance', None)
        super().__init__(*args, **kwargs)
        if not self.rider_instance:
            self.fields['password'].required = True
            self.fields['password'].widget.attrs['placeholder'] = 'Password'

    def clean(self):
        cleaned_data = super().clean()
        phone_code = cleaned_data.get('phone_code', '').strip()
        phone_number = cleaned_data.get('phone_number', '').strip()
        if phone_code and phone_number:
            qs = User.objects.filter(phone_code=phone_code, phone_number=phone_number)
            if self.rider_instance:
                qs = qs.exclude(pk=self.rider_instance.user.pk)
            if qs.exists():
                raise forms.ValidationError('A user with this phone number already exists.')
        return cleaned_data


class TukuForm(forms.ModelForm):
    class Meta:
        model = Tuku
        fields = ['rider', 'type', 'make', 'model', 'plate_number', 'photo_url', 'is_available']
        widgets = {
            'rider': forms.Select(attrs={'class': _SELECT}),
            'type': forms.Select(attrs={'class': _SELECT}),
            'make': forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'e.g. Toyota'}),
            'model': forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'e.g. Hiace'}),
            'plate_number': forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'e.g. UAA 123B'}),
            'photo_url': forms.URLInput(attrs={'class': _INPUT, 'placeholder': 'https://...'}),
            'is_available': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500'
            }),
        }


class PaymentMethodForm(forms.ModelForm):
    class Meta:
        model = PaymentMethod
        fields = ['passenger', 'type', 'account_number', 'is_default']
        widgets = {
            'passenger': forms.Select(attrs={'class': _SELECT}),
            'type': forms.Select(attrs={'class': _SELECT}),
            'account_number': forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'e.g. 0700000000'}),
            'is_default': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500'
            }),
        }


class PassengerForm(forms.Form):
    name = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'Full name'}),
    )
    phone_code = forms.CharField(
        max_length=10,
        widget=forms.TextInput(attrs={'class': _INPUT, 'placeholder': '+256'}),
    )
    phone_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': _INPUT, 'placeholder': '700000000'}),
    )
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={'class': _INPUT, 'placeholder': 'Leave blank to keep current'}),
    )
    otp_verified = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500'
        }),
    )
    otp_code = forms.CharField(
        max_length=6,
        required=False,
        widget=forms.TextInput(attrs={'class': _INPUT, 'placeholder': '6-digit code'}),
    )
    otp_expires_at = forms.DateTimeField(
        required=False,
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(
            attrs={'class': _INPUT, 'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M',
        ),
    )

    def __init__(self, *args, **kwargs):
        self.passenger_instance = kwargs.pop('passenger_instance', None)
        super().__init__(*args, **kwargs)
        if not self.passenger_instance:
            self.fields['password'].required = True
            self.fields['password'].widget.attrs['placeholder'] = 'Password'

    def clean(self):
        cleaned_data = super().clean()
        phone_code = cleaned_data.get('phone_code', '').strip()
        phone_number = cleaned_data.get('phone_number', '').strip()
        if phone_code and phone_number:
            qs = User.objects.filter(phone_code=phone_code, phone_number=phone_number)
            if self.passenger_instance:
                qs = qs.exclude(pk=self.passenger_instance.user.pk)
            if qs.exists():
                raise forms.ValidationError('A user with this phone number already exists.')
        return cleaned_data
