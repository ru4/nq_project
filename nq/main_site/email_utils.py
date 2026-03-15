# main_site/email_utils.py

from datetime import timedelta

from django.core.mail import EmailMultiAlternatives
from django.conf import settings
import threading
from django.utils import timezone
import pytz
from .utilis import get_client_ip, get_token_status
from django.template.loader import render_to_string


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
    notification_emails = [
        email_addr
        for name, email_addr in settings.NOTIFICATION_EMAILS
        if name == "Alert"
    ]
    if not notification_emails:
        return

    msg = EmailMultiAlternatives(
        subject=subject,
        body=f"تسجيل دخول جديد من {username} — {login_time} — IP: {ip_address}",
        from_email=settings.EMAIL_HOST_USER,
        to=notification_emails,
    )
    msg.attach_alternative(html_content, "text/html")
    msg.send(fail_silently=True)


def send_login_notification(user, request, token, token_status):

    aden_tz = pytz.timezone("Asia/Aden")

    ip_address = get_client_ip(request)

    now = timezone.now().astimezone(aden_tz)

    token_info = get_token_status(token, token_status)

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
