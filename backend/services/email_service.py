"""
Async email service using aiosmtplib + Jinja2 templates.
"""

import os
import aiosmtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from jinja2 import Environment, FileSystemLoader, select_autoescape
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

_template_dir = Path(__file__).parent.parent / "templates" / "email"
_env = Environment(
    loader=FileSystemLoader(str(_template_dir)),
    autoescape=select_autoescape(["html"])
)


async def send_game_report(to_email: str, context: dict) -> None:
    """
    context keys:
        player_name, opponent_name, color,
        result, elo_before, elo_after, elo_delta,
        white_name, black_name,
        white_accuracy, black_accuracy,
        white_blunders, black_blunders,
        key_moments (list),
        game_id, frontend_url
    """
    if not to_email:
        return

    html = _env.get_template("game_report.html").render(**context)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = (
        f"Game Report — {context['white_name']} vs {context['black_name']}"
    )
    msg["From"] = os.getenv("FROM_EMAIL", "chess@company.com")
    msg["To"] = to_email
    msg.attach(MIMEText(html, "html"))

    try:
        await aiosmtplib.send(
            msg,
            hostname=os.getenv("SMTP_HOST", "smtp.gmail.com"),
            port=int(os.getenv("SMTP_PORT", "587")),
            username=os.getenv("SMTP_USER"),
            password=os.getenv("SMTP_PASSWORD"),
            start_tls=True,
        )
    except Exception as exc:
        print(f"[email] Failed to send to {to_email}: {exc}")


async def send_tournament_notification(to_email: str, context: dict) -> None:
    html = _env.get_template("tournament_notification.html").render(**context)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Tournament Update — {context['tournament_name']}"
    msg["From"] = os.getenv("FROM_EMAIL", "chess@company.com")
    msg["To"] = to_email
    msg.attach(MIMEText(html, "html"))

    try:
        await aiosmtplib.send(
            msg,
            hostname=os.getenv("SMTP_HOST", "smtp.gmail.com"),
            port=int(os.getenv("SMTP_PORT", "587")),
            username=os.getenv("SMTP_USER"),
            password=os.getenv("SMTP_PASSWORD"),
            start_tls=True,
        )
    except Exception as exc:
        print(f"[email] Tournament notify failed for {to_email}: {exc}")