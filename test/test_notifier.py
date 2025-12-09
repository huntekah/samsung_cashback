from src.notifier import ConsoleNotifier, EmailNotifier, TelegramNotifier, NotificationManager

class DummyThrottle:
    def __init__(self, always_allow=True):
        self.always_allow = always_allow
    def allow(self):
        return self.always_allow

def test_console_notifier(monkeypatch):
    messages = []
    def fake_print(msg):
        messages.append(msg)
    monkeypatch.setattr("builtins.print", fake_print)
    notifier = ConsoleNotifier(True)
    notifier.throttle = DummyThrottle()
    notifier.send("Title", "Message")
    assert any("PROMO ALERT" in m for m in messages)

def test_email_notifier(monkeypatch):
    sent = {}
    class DummySMTP:
        def __init__(self, *a, **kw): pass
        def starttls(self): pass
        def login(self, *a, **kw): pass
        def sendmail(self, from_, to, msg): sent['msg'] = msg
        def __enter__(self): return self
        def __exit__(self, *a): pass
    monkeypatch.setattr("smtplib.SMTP", DummySMTP)
    config = {"enabled": True, "sender_email": "a@b.com", "sender_password": "x", "smtp_server": "s", "smtp_port": 1, "recipient_emails": ["b@c.com"]}
    notifier = EmailNotifier(config)
    notifier.throttle = DummyThrottle()
    notifier.send("T", "M")
    assert 'msg' in sent

def test_telegram_notifier(monkeypatch):
    called = {}
    def fake_urlopen(url, data=None, timeout=None):
        called['url'] = url
        called['data'] = data
    import src.notifier as notifier_mod
    monkeypatch.setattr(notifier_mod.urllib.request, "urlopen", fake_urlopen)
    config = {"enabled": True, "bot_token": "token", "chat_id": "chat"}
    notifier = TelegramNotifier(config)
    notifier.throttle = DummyThrottle()
    notifier.send("T", "M")
    assert 'url' in called
