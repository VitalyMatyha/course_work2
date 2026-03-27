"""
Миксины для ограничения доступа.
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied

MANAGER_GROUP = 'Менеджеры'


def is_manager(user):
    """Проверка, является ли пользователь менеджером."""
    return user.is_authenticated and user.groups.filter(name=MANAGER_GROUP).exists()


def can_edit(obj, user):
    """Может ли пользователь редактировать/удалять объект. Только владелец. Менеджер — нет."""
    if not user.is_authenticated:
        return False
    if is_manager(user):
        return False  # менеджер не редактирует чужие данные
    return getattr(obj, 'owner_id', None) == user.id


class OwnerOrManagerMixin:
    """Ограничение: пользователь видит только свои объекты, менеджер — все."""

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if is_manager(user):
            return qs
        return qs.filter(owner=user)


class OwnerEditMixin:
    """Только владелец может редактировать/удалять. Менеджер — только просмотр (без редактирования чужих)."""

    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if not can_edit(obj, request.user):
            raise PermissionDenied('У вас нет прав на это действие.')
        return super().dispatch(request, *args, **kwargs)
