# src/notifier.py
from email.mime.text import MIMEText
from typing import Dict, Any
from src.throttle import Throttle
import smtplib
import urllib.request
import urllib.parse

class ConsoleNotifier:
    """Sends notifications to the console with throttling."""
    def __init__(self, enabled: bool, min_interval: float = 5):
        self.enabled = enabled
        self.throttle = Throttle(min_interval)

    def send(self, title: str, message: str):
        if self.enabled and self.throttle.allow():
            print(f"\n=== PROMO ALERT: {title} ===\n{message}\n============================\n")

class EmailNotifier:
    """Sends notifications via email with throttling."""
    def __init__(self, config: Dict[str, Any], min_interval: float = 60):
        self.enabled = config.get("enabled", False)
        self.cfg = config
        self.throttle = Throttle(min_interval)

    def send(self, title: str, message: str):
        if not self.enabled or not self.throttle.allow():
            return
        try:
            msg = MIMEText(message)
            msg['Subject'] = title
            msg['From'] = self.cfg["sender_email"]
            msg['To'] = ", ".join(self.cfg["recipient_emails"])
            with smtplib.SMTP(self.cfg["smtp_server"], self.cfg["smtp_port"]) as server:
                server.starttls()
                server.login(self.cfg["sender_email"], self.cfg["sender_password"])
                server.sendmail(
                    self.cfg["sender_email"],
                    self.cfg["recipient_emails"],
                    msg.as_string()
                )
        except Exception as e:
            print(f"[Email Notification Error]: {e}")

class TelegramNotifier:
    """Sends notifications via Telegram with throttling."""
    def __init__(self, config: Dict[str, Any], min_interval: float = 10):
        self.enabled = config.get("enabled", False)
        self.token = config.get("bot_token")
        self.chat_id = config.get("chat_id")
        self.throttle = Throttle(min_interval)

    def send(self, title: str, message: str):
        if not self.enabled or not self.throttle.allow():
            return
        try:
            url = f"https://api.telegram.org/bot{self.token}/sendMessage"
            data = urllib.parse.urlencode({"chat_id": self.chat_id, "text": f"{title}\n{message}"}).encode()
            urllib.request.urlopen(url, data=data, timeout=10)
        except Exception as e:
            print(f"[Telegram Notification Error]: {e}")

class NotificationManager:
    """
    Orchestrates all notification channels (console, email, telegram).
    """
    def __init__(self, config: Dict[str, Any]):
        notif_cfg = config["notifications"]
        self.console = ConsoleNotifier(notif_cfg.get("console", {}).get("enabled", False))
        self.email = EmailNotifier(notif_cfg.get("email", {}))
        self.telegram = TelegramNotifier(notif_cfg.get("telegram", {}))

    def send_alert(self, title: str, message: str):
        self.console.send(title, message)
        self.email.send(title, message)
        self.telegram.send(title, message)
