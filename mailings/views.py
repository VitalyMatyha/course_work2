"""
Представления приложения рассылок.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.utils import timezone
from django.core.cache import cache
from django.conf import settings

from .models import Recipient, Message, Mailing, MailingAttempt
from .forms import RecipientForm, MessageForm, MailingForm
from .services import send_mailing
from .mixins import OwnerOrManagerMixin, OwnerEditMixin, is_manager


def _get_mailing_queryset(request):
    """Получатели/рассылки с учётом прав: пользователь — свои, менеджер — все."""
    if not request.user.is_authenticated:
        return Mailing.objects.all()
    if is_manager(request.user):
        return Mailing.objects.all()
    return Mailing.objects.filter(owner=request.user)


def _get_recipient_queryset(request):
    if not request.user.is_authenticated:
        return Recipient.objects.all()
    if is_manager(request.user):
        return Recipient.objects.all()
    return Recipient.objects.filter(owner=request.user)


def _get_message_queryset(request):
    if not request.user.is_authenticated:
        return Message.objects.all()
    if is_manager(request.user):
        return Message.objects.all()
    return Message.objects.filter(owner=request.user)


def home(request):
    """Главная страница со статистикой (с кешированием)."""
    cache_key = f'home_stats_{request.user.pk if request.user.is_authenticated else "anon"}'
    context = cache.get(cache_key)
    if context is None:
        qs_m = _get_mailing_queryset(request)
        qs_r = _get_recipient_queryset(request)
        now = timezone.now()

        total_mailings = qs_m.count()
        active_mailings = qs_m.filter(
            start_time__lte=now,
            end_time__gte=now,
            is_disabled=False,
        ).count()
        unique_recipients = qs_r.values('email').distinct().count()

        context = {
            'total_mailings': total_mailings,
            'active_mailings': active_mailings,
            'unique_recipients': unique_recipients,
        }
        cache.set(cache_key, context, settings.CACHE_TIMEOUT_SECONDS)

    response = render(request, 'mailings/home.html', context)
    # Клиентское кеширование: браузер может закэшировать главную страницу.
    response['Cache-Control'] = f'public, max-age={settings.CACHE_TIMEOUT_SECONDS}'
    return response


def send_mailing_now(request, pk):
    """Отправка рассылки по требованию через UI."""
    mailing = get_object_or_404(Mailing, pk=pk)
    if mailing not in _get_mailing_queryset(request):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied()

    now = timezone.now()
    if now < mailing.start_time:
        messages.error(
            request,
            'Рассылка ещё не стартовала. Доступна с времени '
            f'{mailing.start_time|date:"d.m.Y H:i"}.',
        )
        return redirect('mailings:mailing_detail', pk=pk)

    if now > mailing.end_time:
        messages.error(request, 'Время окончания рассылки уже прошло.')
        return redirect('mailings:mailing_detail', pk=pk)

    if mailing.is_disabled:
        messages.error(request, 'Рассылка отключена менеджером.')
        return redirect('mailings:mailing_detail', pk=pk)

    result = send_mailing(mailing)
    mailing.update_status()
    messages.success(
        request,
        f'Отправлено успешно: {result["success_count"]}, '
        f'ошибок: {result["failed_count"]}'
    )
    return redirect('mailings:mailing_detail', pk=pk)


def disable_mailing(request, pk):
    """Отключение рассылки (только для менеджера)."""
    if not is_manager(request.user):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied('Только менеджер может отключать рассылки.')

    mailing = get_object_or_404(Mailing, pk=pk)
    mailing.is_disabled = True
    mailing.save(update_fields=['is_disabled'])
    messages.success(request, 'Рассылка отключена.')
    return redirect('mailings:mailing_detail', pk=pk)


# --- Recipients (CRUD) ---
class RecipientListView(ListView):
    model = Recipient
    context_object_name = 'recipients'
    template_name = 'mailings/recipient_list.html'

    def get_queryset(self):
        return _get_recipient_queryset(self.request)


class RecipientCreateView(CreateView):
    model = Recipient
    form_class = RecipientForm
    template_name = 'mailings/recipient_form.html'
    success_url = reverse_lazy('mailings:recipient_list')

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.owner = self.request.user
        messages.success(self.request, 'Получатель успешно добавлен.')
        return super().form_valid(form)


class RecipientUpdateView(OwnerEditMixin, UpdateView):
    model = Recipient
    form_class = RecipientForm
    template_name = 'mailings/recipient_form.html'
    context_object_name = 'recipient'
    success_url = reverse_lazy('mailings:recipient_list')

    def get_queryset(self):
        return _get_recipient_queryset(self.request)

    def form_valid(self, form):
        messages.success(self.request, 'Получатель успешно обновлён.')
        return super().form_valid(form)


class RecipientDeleteView(OwnerEditMixin, DeleteView):
    model = Recipient
    template_name = 'mailings/recipient_confirm_delete.html'
    context_object_name = 'recipient'
    success_url = reverse_lazy('mailings:recipient_list')

    def get_queryset(self):
        return _get_recipient_queryset(self.request)

    def form_valid(self, form):
        messages.success(self.request, 'Получатель удалён.')
        return super().form_valid(form)


class RecipientDetailView(DetailView):
    model = Recipient
    context_object_name = 'recipient'
    template_name = 'mailings/recipient_detail.html'

    def get_queryset(self):
        return _get_recipient_queryset(self.request)


# --- Messages (CRUD) ---
class MessageListView(ListView):
    model = Message
    context_object_name = 'messages'
    template_name = 'mailings/message_list.html'

    def get_queryset(self):
        return _get_message_queryset(self.request)


class MessageCreateView(CreateView):
    model = Message
    form_class = MessageForm
    template_name = 'mailings/message_form.html'
    success_url = reverse_lazy('mailings:message_list')

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.owner = self.request.user
        messages.success(self.request, 'Сообщение успешно добавлено.')
        return super().form_valid(form)


class MessageUpdateView(OwnerEditMixin, UpdateView):
    model = Message
    form_class = MessageForm
    template_name = 'mailings/message_form.html'
    context_object_name = 'message'
    success_url = reverse_lazy('mailings:message_list')

    def get_queryset(self):
        return _get_message_queryset(self.request)

    def form_valid(self, form):
        messages.success(self.request, 'Сообщение успешно обновлено.')
        return super().form_valid(form)


class MessageDeleteView(OwnerEditMixin, DeleteView):
    model = Message
    template_name = 'mailings/message_confirm_delete.html'
    context_object_name = 'message'
    success_url = reverse_lazy('mailings:message_list')

    def get_queryset(self):
        return _get_message_queryset(self.request)

    def form_valid(self, form):
        messages.success(self.request, 'Сообщение удалено.')
        return super().form_valid(form)


class MessageDetailView(DetailView):
    model = Message
    context_object_name = 'message'
    template_name = 'mailings/message_detail.html'

    def get_queryset(self):
        return _get_message_queryset(self.request)


# --- Mailings (CRUD) ---
class MailingListView(ListView):
    model = Mailing
    context_object_name = 'mailings'
    template_name = 'mailings/mailing_list.html'

    def get_queryset(self):
        qs = _get_mailing_queryset(self.request)
        # Чтобы в списке отображался актуальный статус.
        for mailing in qs:
            mailing.update_status()
        return qs


class MailingCreateView(CreateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailings/mailing_form.html'
    success_url = reverse_lazy('mailings:mailing_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['recipient_queryset'] = _get_recipient_queryset(self.request)
        kwargs['message_queryset'] = _get_message_queryset(self.request)
        return kwargs

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.owner = self.request.user
        messages.success(self.request, 'Рассылка успешно создана.')
        return super().form_valid(form)


class MailingUpdateView(OwnerEditMixin, UpdateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailings/mailing_form.html'
    context_object_name = 'mailing'
    success_url = reverse_lazy('mailings:mailing_list')

    def get_queryset(self):
        return _get_mailing_queryset(self.request)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['recipient_queryset'] = _get_recipient_queryset(self.request)
        kwargs['message_queryset'] = _get_message_queryset(self.request)
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, 'Рассылка успешно обновлена.')
        return super().form_valid(form)


class MailingDeleteView(OwnerEditMixin, DeleteView):
    model = Mailing
    template_name = 'mailings/mailing_confirm_delete.html'
    context_object_name = 'mailing'
    success_url = reverse_lazy('mailings:mailing_list')

    def get_queryset(self):
        return _get_mailing_queryset(self.request)

    def form_valid(self, form):
        messages.success(self.request, 'Рассылка удалена.')
        return super().form_valid(form)


class MailingDetailView(DetailView):
    model = Mailing
    context_object_name = 'mailing'
    template_name = 'mailings/mailing_detail.html'

    def get_queryset(self):
        return _get_mailing_queryset(self.request)

    def get_object(self, queryset=None):
        obj = super().get_object(queryset=queryset)
        obj.update_status()
        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['now'] = timezone.now()
        return context
