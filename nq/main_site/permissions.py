from rest_framework import permissions
from django_otp import user_has_device
from .models import User

# --- Base Classes for Reusability ---


class BaseUserPermission(permissions.BasePermission):
    """
    Base permission that handles common security checks:
    1. Authentication
    2. Password Change requirement
    3. OTP Verification
    """

    def has_permission(self, request, view):
        # 1. Check Authentication
        if not request.user or not request.user.is_authenticated:
            return False

        # 2. Check Password Change (skip if view allows it)
        if not getattr(view, "skip_password_change_check", False):
            if getattr(request.user, "must_change_password", False):
                self.message = {
                    "detail": "يجب تغيير كلمة السر",
                    "must_change_password": True,
                }
                return False

        # 3. Check OTP
        if user_has_device(request.user, confirmed=True):
            return True

        self.message = "You must verify your OTP device."
        return False


# --- Specific Role Permissions ---


class IsAdmin(BaseUserPermission):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return request.user.role == User.ADMIN


class IsDOCTOR(BaseUserPermission):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        # Admins usually inherit Doctor permissions
        return request.user.role in [User.ADMIN, User.DOCTOR]


class IsLAB(BaseUserPermission):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return request.user.role in [User.ADMIN, User.LAB]


class IsRECEPTIONIST(BaseUserPermission):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return request.user.role in [User.ADMIN, User.DOCTOR, User.RECEPTIONIST]


class IsLABOrDOCTOR(BaseUserPermission):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return request.user.role in [User.ADMIN, User.LAB, User.DOCTOR]


# --- Special Utility Permissions ---


class IsAuthenticatedAndPasswordChanged(BaseUserPermission):
    """Simple check for auth and password only (Base class handles this)"""

    pass
