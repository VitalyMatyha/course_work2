"""
Представления аутентификации и регистрации.
"""

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordResetConfirmView,
    PasswordResetView,
)
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.generic import FormView

from .forms import RegistrationForm
from .models import User


class CustomLoginView(LoginView):
    template_name = "users/login.html"
    redirect_authenticated_user = True
    form_class = AuthenticationForm
    success_url = reverse_lazy("mailings:home")


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("mailings:home")


class RegisterView(FormView):
    template_name = "users/register.html"
    form_class = RegistrationForm
    success_url = reverse_lazy("users:login")

    def form_valid(self, form):
        user = form.save()

        uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        activation_link = self.request.build_absolute_uri(
            reverse(
                "users:email_activate",
                kwargs={"uidb64": uidb64, "token": token},
            )
        )

        send_mail(
            subject="Подтвердите ваш email",
            message=(
                "Здравствуйте! Для активации учетной записи перейдите по ссылке:\n"
                f"{activation_link}"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )

        messages.success(
            self.request,
            "На ваш email отправлено письмо для подтверждения. После активации вы сможете войти.",
        )
        return redirect(self.success_url)


def email_activate(request, uidb64: str, token: str):
    """Подтверждение email по ссылке из письма."""
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if not user.is_active:
            user.is_active = True
            user.save(update_fields=["is_active"])
        login(request, user)
        messages.success(request, "Email подтвержден. Добро пожаловать!")
        return redirect("mailings:home")

    messages.error(request, "Ссылка подтверждения недействительна или устарела.")
    return redirect("users:login")


class CustomPasswordResetView(PasswordResetView):
    template_name = "users/password_reset.html"
    email_template_name = "users/password_reset_email.html"
    success_url = reverse_lazy("users:password_reset_done")
    form_class = PasswordResetForm


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "users/password_reset_confirm.html"
    success_url = reverse_lazy("users:password_reset_complete")
    form_class = SetPasswordForm
