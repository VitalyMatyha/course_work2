"""
Админ-панель для моделей рассылок.
"""
from django.contrib import admin
from .models import Recipient, Message, Mailing, MailingAttempt


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = ['email', 'full_name', 'comment']
    search_fields = ['email', 'full_name']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['subject', 'body']
    search_fields = ['subject']


class MailingAttemptInline(admin.TabularInline):
    model = MailingAttempt
    extra = 0
    readonly_fields = ['attempt_time', 'status', 'server_response', 'recipient']


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ['id', 'message', 'status', 'start_time', 'end_time']
    list_filter = ['status']
    filter_horizontal = ['recipients']
    inlines = [MailingAttemptInline]


@admin.register(MailingAttempt)
class MailingAttemptAdmin(admin.ModelAdmin):
    list_display = ['id', 'mailing', 'recipient', 'status', 'attempt_time']
    list_filter = ['status']
