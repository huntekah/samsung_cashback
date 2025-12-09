import time
from src.throttle import Throttle

def test_throttle_allows_once():
    t = Throttle(0.1)
    assert t.allow() is True
    assert t.allow() is False
    time.sleep(0.11)
    assert t.allow() is True
