import http.client
import threading
import time
from src.ui_server import run_ui_server

# This is a basic smoke test for the UI server

def test_ui_server_serves_html(monkeypatch):
    # Start server in background
    thread = threading.Thread(target=run_ui_server, kwargs={"port": 8090}, daemon=True)
    thread.start()
    time.sleep(1)  # Give server time to start
    conn = http.client.HTTPConnection("localhost", 8090)
    conn.request("GET", "/")
    resp = conn.getresponse()
    html = resp.read().decode()
    assert resp.status == 200
    assert "Samsung Cashback Promo Monitor" in html
    conn.close()
