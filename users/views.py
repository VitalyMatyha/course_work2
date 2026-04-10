"""
Представления аутентификации и регистрации.
"""
from django.shortcuts import redirect
from django.contrib.auth import login, get_user_model
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordResetView, PasswordResetConfirmView
)
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.tokens import default_token_generator
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str

User = get_user_model()


class CustomLoginView(LoginView):
    template_name = 'users/login.html'
    redirect_authenticated_user = True
    success_url = reverse_lazy('mailings:home')


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('mailings:home')


class RegisterView(CreateView):
    model = User
    form_class = None
    template_name = 'users/register.html'
    success_url = reverse_lazy('mailings:home')

    def get_form_class(self):
        from .forms import ExtendedUserCreationForm
        return ExtendedUserCreationForm

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False  # не активен до подтверждения email
        user.save()

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        confirm_url = self.request.build_absolute_uri(
            reverse_lazy('users:confirm_email', kwargs={'uidb64': uid, 'token': token})
        )

        send_mail(
            subject='Подтверждение email',
            message=f'Перейдите по ссылке для подтверждения: {confirm_url}',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )

        messages.info(self.request, 'На вашу почту отправлено письмо с подтверждением.')
        return redirect(reverse_lazy('users:login'))


class CustomPasswordResetView(PasswordResetView):
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    success_url = reverse_lazy('users:password_reset_done')
    form_class = PasswordResetForm


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'users/password_reset_confirm.html'
    success_url = reverse_lazy('users:password_reset_complete')
    form_class = SetPasswordForm


class ProfileView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'users/profile.html'
    context_object_name = 'user'

    def get_object(self):
        return self.request.user


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    template_name = 'users/profile_edit.html'
    success_url = reverse_lazy('users:profile')
    fields = ['username', 'email', 'avatar', 'phone', 'country']

    def get_object(self):
        return self.request.user


def confirm_email(request, uidb64, token):
    """Подтверждение email по ссылке из письма."""
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except Exception:
        user = None

    if user and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        login(request, user)
        messages.success(request, 'Email подтверждён! Добро пожаловать.')
        return redirect('mailings:home')
    else:
        messages.error(request, 'Ссылка недействительна.')
        return redirect('users:register')