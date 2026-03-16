from rest_framework import permissions

from .models import User
from django_otp import user_has_device


class IsOtpVerified(permissions.BasePermission):
    """
    If user has verified TOTP device, require TOTP OTP.
    """

    message = "You do not have permission to perform this action until you verify your OTP device."

    def has_permission(self, request, view):
        if user_has_device(request.user, confirmed=True):
            return True
        else:
            return False


class IsAdmin(permissions.BasePermission):
    """
    If user has verified TOTP device, require TOTP OTP.
    """

    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        """Returns the permission based on the type of action"""
        if request.user.role != User.ADMIN:
            return False

        else:
            return True


class IsRECEPTIONIST(permissions.BasePermission):
    """
    If user has verified TOTP device, require TOTP OTP.
    """

    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        """Returns the permission based on the type of action"""
        if request.user.role == User.ADMIN:
            return True
        if request.user.role == User.DOCTOR:
            return True

        elif request.user.role == User.RECEPTIONIST:
            return True
        else:
            return False


class IsDOCTOR(permissions.BasePermission):
    """
    If user has verified TOTP device, require TOTP OTP.
    """

    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        """Returns the permission based on the type of action"""
        if request.user.role == User.ADMIN:
            return True

        elif request.user.role == User.DOCTOR:
            return True
        else:
            return False


class IsLAB(permissions.BasePermission):
    """
    If user has verified TOTP device, require TOTP OTP.
    """

    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        """Returns the permission based on the type of action"""
        if request.user.role == User.ADMIN:
            return True
        elif request.user.role == User.LAB:
            return True
        else:
            return False


class IsLABOrDOCTOR(permissions.BasePermission):
    """
    Allows access only to users with LAB or RECEPTIONIST roles.
    """

    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        return request.user.role in [User.LAB, User.DOCTOR, User.ADMIN]


class IsPasswordChangeRequired(permissions.BasePermission):
    message = {"detail": "يجب تغيير كلمة السر", "must_change_password": True}

    def has_permission(self, request, view):
        # Let the password-change endpoint through
        if getattr(view, "skip_password_change_check", False):
            return True
        user = request.user
        if not user.is_authenticated:
            return True  # let IsAuthenticated handle it
        return not getattr(user, "must_change_password", False)
