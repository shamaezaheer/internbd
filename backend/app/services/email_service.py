"""Email sending via Resend API."""

import httpx

from app.core.config import settings


async def send_email(*, to: str, subject: str, html: str) -> bool:
    """Send a transactional email via Resend. Returns True on success."""
    if not settings.RESEND_API_KEY:
        # NOTE: In dev without a key, just log and skip.
        print(f"[email] (no key) To: {to} | Subject: {subject}")
        return True

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {settings.RESEND_API_KEY}"},
            json={
                "from": settings.EMAIL_FROM,
                "to": [to],
                "subject": subject,
                "html": html,
            },
        )
        return resp.status_code == 200


async def send_application_confirmation(student_email: str, internship_title: str) -> bool:
    return await send_email(
        to=student_email,
        subject=f"Application submitted: {internship_title}",
        html=f"""
        <p>Your application for <strong>{internship_title}</strong> has been submitted successfully.</p>
        <p>We'll notify you when there's an update from the employer.</p>
        <p>Good luck!</p>
        """,
    )


async def send_status_update_email(
    student_email: str, internship_title: str, new_status: str
) -> bool:
    labels = {
        "viewed": "Your application has been viewed by the employer.",
        "shortlisted": "Congratulations! You've been shortlisted.",
        "rejected": "Unfortunately, your application was not selected.",
        "accepted": "Congratulations! Your application has been accepted.",
    }
    message = labels.get(new_status, f"Your application status is now: {new_status}")

    return await send_email(
        to=student_email,
        subject=f"Application update: {internship_title}",
        html=f"<p>{message}</p><p>Internship: <strong>{internship_title}</strong></p>",
    )
