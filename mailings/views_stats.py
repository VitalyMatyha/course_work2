"""
Страница статистики и отчётов.
"""
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q

from .models import Mailing, MailingAttempt
from .views import _get_mailing_queryset


@login_required
def statistics(request):
    """Статистика по рассылкам пользователя."""
    qs = _get_mailing_queryset(request)
    attempts = MailingAttempt.objects.filter(mailing__in=qs)

    success_count = attempts.filter(status=MailingAttempt.STATUS_SUCCESS).count()
    failed_count = attempts.filter(status=MailingAttempt.STATUS_FAILED).count()
    total_sent = success_count

    # По рассылкам
    mailing_stats = []
    for m in qs:
        ma = m.attempts.aggregate(
            success=Count('id', filter=Q(status=MailingAttempt.STATUS_SUCCESS)),
            failed=Count('id', filter=Q(status=MailingAttempt.STATUS_FAILED)),
        )
        mailing_stats.append({
            'mailing': m,
            'success': ma['success'],
            'failed': ma['failed'],
            'total': ma['success'] + ma['failed'],
        })

    context = {
        'success_count': success_count,
        'failed_count': failed_count,
        'total_sent': total_sent,
        'mailing_stats': mailing_stats,
    }
    return render(request, 'mailings/statistics.html', context)
