"""
Формы приложения рассылок.
"""
from django import forms
from django.utils import timezone
from django.core.exceptions import ValidationError
from .models import Recipient, Message, Mailing


class RecipientForm(forms.ModelForm):
    """Форма получателя рассылки."""

    class Meta:
        model = Recipient
        fields = ['email', 'full_name', 'comment']
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class MessageForm(forms.ModelForm):
    """Форма сообщения."""

    class Meta:
        model = Message
        fields = ['subject', 'body']
        widgets = {
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'body': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }


class MailingForm(forms.ModelForm):
    """Форма рассылки."""

    def __init__(self, *args, recipient_queryset=None, message_queryset=None, **kwargs):
        super().__init__(*args, **kwargs)
        if recipient_queryset is not None:
            self.fields['recipients'].queryset = recipient_queryset
        if message_queryset is not None:
            self.fields['message'].queryset = message_queryset

    def clean(self):                                           # ← внутри класса!
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if start_time and start_time < timezone.now():
            raise ValidationError({'start_time': 'Дата начала не может быть в прошлом.'})

        if start_time and end_time and start_time >= end_time:
            raise ValidationError({'end_time': 'Дата окончания должна быть позже даты начала.'})

        return cleaned_data

    class Meta:
        model = Mailing
        fields = ['start_time', 'end_time', 'status', 'message', 'recipients']
        widgets = {
            'start_time': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'}
            ),
            'end_time': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'}
            ),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'message': forms.Select(attrs={'class': 'form-select'}),
            'recipients': forms.SelectMultiple(attrs={'class': 'form-select'}),
        }