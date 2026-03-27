from django import forms
from django.contrib.auth.password_validation import validate_password

from .models import User


class RegistrationForm(forms.Form):
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(required=False, max_length=20)
    country = forms.CharField(required=False, max_length=2)
    avatar = forms.CharField(required=False, max_length=500)

    password1 = forms.CharField(
        required=True, widget=forms.PasswordInput, label="Пароль"
    )
    password2 = forms.CharField(
        required=True, widget=forms.PasswordInput, label="Повторите пароль"
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Пользователь с таким email уже существует.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Пароли не совпадают.")

        if p1:
            validate_password(p1)
        return cleaned_data

    def save(self) -> User:
        email = self.cleaned_data["email"].strip().lower()
        user = User(
            email=email,
            phone_number=self.cleaned_data.get("phone_number", "") or "",
            country=self.cleaned_data.get("country", "") or "RU",
            avatar=self.cleaned_data.get("avatar", "") or "",
            is_active=False,  # активируем после подтверждения email
        )
        # AbstractUser всё ещё хранит поле username (делаем его неиспользуемым)
        user.username = email
        user.set_password(self.cleaned_data["password1"])
        user.save()
        return user
