"""
Представления для менеджера: список пользователей, блокировка.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages

from mailings.mixins import is_manager


@login_required
def user_list(request):
    """Список пользователей (только для менеджера)."""
    if not is_manager(request.user):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied('Доступ только для менеджеров.')

    User = get_user_model()
    users = User.objects.all().order_by("email")
    return render(request, 'users/user_list.html', {'users': users})


@login_required
def user_block(request, pk):
    """Блокировка пользователя (только для менеджера)."""
    if not is_manager(request.user):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied('Доступ только для менеджеров.')

    User = get_user_model()
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.error(request, 'Нельзя заблокировать самого себя.')
        return redirect('users:user_list')

    user.is_active = False
    user.save(update_fields=['is_active'])
    messages.success(request, f'Пользователь {user.username} заблокирован.')
    return redirect('users:user_list')


@login_required
def user_unblock(request, pk):
    """Разблокировка пользователя."""
    if not is_manager(request.user):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied('Доступ только для менеджеров.')

    User = get_object_or_404(User, pk=pk)
    user.is_active = True
    user.save(update_fields=['is_active'])
    messages.success(request, f'Пользователь {user.username} разблокирован.')
    return redirect('users:user_list')
