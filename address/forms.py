import re

from django import forms

from .models import DeliveryAddress


class DeliveryAddressForm(forms.ModelForm):
    class Meta:
        model = DeliveryAddress
        fields = (
            'title',
            'recipient_name',
            'phone',
            'region',
            'district',
            'street',
            'house',
            'apartment',
            'postal_code',
            'comment',
            'is_default',
        )
        labels = {
            'title': 'Manzil nomi',
            'recipient_name': 'Qabul qiluvchi F.I.O.',
            'phone': 'Telefon raqami',
            'region': 'Viloyat / Shahar',
            'district': 'Tuman / Shahar',
            'street': "Ko'cha nomi",
            'house': 'Uy raqami',
            'apartment': 'Xonadon / Ofis (ixtiyoriy)',
            'postal_code': 'Pochta indeksi (ixtiyoriy)',
            'comment': 'Kuryer uchun izoh (ixtiyoriy)',
            'is_default': 'Asosiy manzil sifatida belgilash',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Uy, Ishxona...'}),
            'recipient_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Qabul qiluvchi ismi'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 90 123 45 67'}),
            'region': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Toshkent shahri'}),
            'district': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Chilonzor tumani'}),
            'street': forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Bunyodkor ko'chasi"}),
            'house': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '12A'}),
            'apartment': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '45'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '100000'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Podyezd kodi, mo‘ljal...'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if not re.match(r'^\+?[0-9\s\-()]{7,20}$', phone):
            raise forms.ValidationError("Telefon raqami formati noto'g'ri.")
        return phone
