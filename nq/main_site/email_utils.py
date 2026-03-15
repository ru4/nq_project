# main_site/email_utils.py

from datetime import timedelta

from django.core.mail import EmailMultiAlternatives
from django.conf import settings
import threading
from django.utils import timezone
import pytz


def send_login_notification_async(
    username,
    email,
    role,
    login_time,
    ip_address,
    user_agent,
    token_status,
    html_content,
):
    subject = f"[تسجيل دخول] {username} — {login_time}"

    # Only send to the "Alert" admin
    admin_emails = [
        email_addr for name, email_addr in settings.ADMINS if name == "Alert"
    ]
    if not admin_emails:
        return

    msg = EmailMultiAlternatives(
        subject=subject,
        body=f"تسجيل دخول جديد من {username} — {login_time} — IP: {ip_address}",
        from_email=settings.EMAIL_HOST_USER,
        to=admin_emails,
    )
    msg.attach_alternative(html_content, "text/html")
    msg.send(fail_silently=True)


def send_login_notification(user, request, token, token_status):
    from django.template.loader import render_to_string
    from .authentication import TOKEN_EXPIRY_HOURS

    aden_tz = pytz.timezone("Asia/Aden")

    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    ip_address = (
        x_forwarded_for.split(",")[0]
        if x_forwarded_for
        else request.META.get("REMOTE_ADDR", "Unknown")
    )

    now = timezone.now().astimezone(aden_tz)

    # Calculate remaining hours
    elapsed = timezone.now() - token.created
    remaining = timedelta(hours=TOKEN_EXPIRY_HOURS) - elapsed
    remaining_hours = max(0, int(remaining.total_seconds() // 3600))
    remaining_minutes = max(0, int((remaining.total_seconds() % 3600) // 60))
    token_info = (
        f"{token_status} — متبقي {remaining_hours} ساعة و {remaining_minutes} دقيقة"
    )

    context = {
        "username": user.username,
        "email": user.email or "—",
        "role": (
            user.get_role_display() if hasattr(user, "get_role_display") else user.role
        ),
        "login_time": now.strftime("%Y-%m-%d %H:%M:%S"),
        "ip_address": ip_address,
        "user_agent": request.META.get("HTTP_USER_AGENT", "Unknown"),
        "token_status": token_info,
    }

    html_content = render_to_string("emails/login_notification.html", context)

    threading.Thread(
        target=send_login_notification_async,
        args=(
            context["username"],
            context["email"],
            context["role"],
            context["login_time"],
            context["ip_address"],
            context["user_agent"],
            token_info,
            html_content,
        ),
        daemon=True,
    ).start()
