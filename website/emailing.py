import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings

from .models import ContactMessage


RESEND_EMAILS_ENDPOINT = "https://api.resend.com/emails"


def send_contact_notification(contact_message):
    """Send a plain-text notification through Resend without blocking indefinitely."""
    if not all((settings.RESEND_API_KEY, settings.RESEND_FROM_EMAIL, settings.CONTACT_NOTIFICATION_EMAIL)):
        return ContactMessage.EmailStatus.NOT_CONFIGURED, "", "Resend settings are incomplete."

    body = "\n".join(
        (
            f"Name: {contact_message.full_name}",
            f"Email: {contact_message.email}",
            f"Phone: {contact_message.phone or 'Not provided'}",
            f"Service: {contact_message.service or 'Not specified'}",
            "",
            "Message:",
            contact_message.message,
        )
    )
    payload = {
        "from": settings.RESEND_FROM_EMAIL,
        "to": [settings.CONTACT_NOTIFICATION_EMAIL],
        "reply_to": contact_message.email,
        "subject": "New portfolio enquiry",
        "text": body,
    }
    request = Request(
        RESEND_EMAILS_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.RESEND_API_KEY}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=settings.RESEND_TIMEOUT_SECONDS) as response:
            result = json.loads(response.read().decode("utf-8"))
            return ContactMessage.EmailStatus.SENT, result.get("id", ""), ""
    except HTTPError as error:
        return ContactMessage.EmailStatus.FAILED, "", f"Resend returned HTTP {error.code}."
    except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError):
        return ContactMessage.EmailStatus.FAILED, "", "Could not reach Resend or parse its response."
