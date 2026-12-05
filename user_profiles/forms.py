import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import PasswordChangeForm

from .models import UserProfile

User = get_user_model()


class UserInfoForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=150,
        required=True,
        label='Ism',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ismingiz'}),
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        label='Familiya',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Familiyangiz'}),
    )
    email = forms.EmailField(
        required=True,
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@mail.com'}),
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if email and User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Bu email boshqa foydalanuvchi tomonidan band qilingan.")
        return email


class UserProfileForm(forms.ModelForm):
    remove_avatar = forms.BooleanField(
        required=False,
        label="Joriy avatarni o'chirish",
    )

    class Meta:
        model = UserProfile
        fields = ('avatar', 'phone', 'birth_date', 'gender', 'bio')
        labels = {
            'avatar': 'Avatar rasmi',
            'phone': 'Telefon raqami',
            'birth_date': "Tug'ilgan sana",
            'gender': 'Jinsi',
            'bio': "Qo'shimcha ma'lumot",
        }
        widgets = {
            'avatar': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 90 123 45 67'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': "O'zingiz haqingizda..."}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone and not re.match(r'^\+?[0-9\s\-()]{7,20}$', phone):
            raise forms.ValidationError("Telefon raqami formati noto'g'ri.")
        return phone

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self.cleaned_data.get('remove_avatar') and not self.files.get('avatar'):
            if profile.avatar:
                profile.avatar.delete(save=False)
            profile.avatar = None
        if commit:
            profile.save()
        return profile


class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].label = 'Joriy parol'
        self.fields['new_password1'].label = 'Yangi parol'
        self.fields['new_password2'].label = 'Yangi parolni tasdiqlang'
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    def clean_new_password1(self):
        old_password = self.cleaned_data.get('old_password')
        new_password1 = self.cleaned_data.get('new_password1')
        if old_password and new_password1 and old_password == new_password1:
            raise forms.ValidationError("Yangi parol eski paroldan farq qilishi kerak.")
        return new_password1
