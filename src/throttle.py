# src/throttle.py
import time

class Throttle:
    """
    Simple throttling utility to limit how often an action can be performed.
    """
    def __init__(self, min_interval_seconds: float):
        """Initializes the throttle with a minimum interval in seconds."""
        self.min_interval = min_interval_seconds
        self.last_sent = 0.0

    def allow(self) -> bool:
        """Returns True if enough time has passed since the last allowed action."""
        now = time.time()
        if now - self.last_sent >= self.min_interval:
            self.last_sent = now
            return True
        return False
