import re
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

class BootstrapAuthenticationForm(AuthenticationForm):
    username = forms.CharField(max_length=254,
                               widget=forms.TextInput({
                                   'class': 'form-control',
                                   'placeholder': 'Email или телефон'}))
    password = forms.CharField(label=_("Password"),
                               widget=forms.PasswordInput({
                                   'class': 'form-control',
                                   'placeholder': 'Пароль'}))

class RegistrationForm(forms.Form):
    login_id = forms.CharField(
        max_length=100, 
        label="Email или номер телефона",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите email или телефон'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Пароль'}),
        label="Пароль"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Повторите пароль'}),
        label="Подтверждение пароля"
    )

    def clean_login_id(self):
        val = self.cleaned_data.get('login_id', '').strip()
        is_email = '@' in val
        if is_email:
            if not re.match(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$', val):
                raise ValidationError("Введите корректный адрес электронной почты.")
            if User.objects.filter(email__iexact=val).exists():
                raise ValidationError("Этот email уже зарегистрирован в системе.")
        else:
            phone_digits = re.sub(r'\D', '', val)
            if len(phone_digits) != 11 or not (phone_digits.startswith('7') or phone_digits.startswith('8')):
                raise ValidationError("Введите корректный номер телефона (11 цифр, начиная с 7 или 8) или email.")
            
            normalized_phone = '7' + phone_digits[1:]
            if User.objects.filter(username__iexact=normalized_phone).exists():
                raise ValidationError("Этот номер телефона уже зарегистрирован.")
        return val

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('confirm_password')

        if p1 and p2 and p1 != p2:
            raise ValidationError("Введенные пароли не совпадают.")

        if p1:
            if len(p1) < 8:
                raise ValidationError("Пароль должен содержать не менее 8 символов.")
            if not re.search(r'[A-ZА-ЯЁ]', p1):
                raise ValidationError("Пароль должен содержать хотя бы одну заглавную букву.")
            if not re.search(r'[0-9]', p1):
                raise ValidationError("Пароль должен содержать хотя бы одну цифру.")
            if not re.search(r'[!@#$%^&*(),.?":{}|<>]', p1):
                raise ValidationError("Пароль должен содержать хотя бы один специальный символ (!@#$%^&*...).")
        return cleaned_data