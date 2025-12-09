# src/main.py
import logging
import json
from src.scraper import Scraper
from src.database import PromoDatabase
from src.notifier import NotificationManager
from src.ui_server import run_ui_server
import threading
import asyncio

class PromoMonitor:
    """
    Orchestrates the scraping, notification, and UI serving for Samsung cashback promotions.
    """
    def __init__(self):
        """Initializes the monitor with config, scraper, database, notifier, and logger."""
        with open("config.json", "r", encoding="utf-8") as f:
            self.config = json.load(f)
        self.scraper = Scraper(self.config)
        self.db = PromoDatabase(self.config["database_file"])
        self.notifier = NotificationManager(self.config)
        self.interval = self.config["monitoring_interval_seconds"]
        self.retailer_urls = self.config["retailer_urls"]
        self.samsung_url = self.config["samsung_promo_url"]
        logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
        self.logger = logging.getLogger("PromoMonitor")

    async def check_for_new_promos(self) -> None:
        """Checks for new promotions and sends notifications if found."""
        try:
            html = await self.scraper.fetch_html(self.samsung_url)
            promos = self.scraper.parse_samsung_promos(html)
            for promo in promos:
                if self.db.is_new_promo(promo["id"]):
                    self.logger.info(f"New promo found: {promo['title']}")
                    self.notifier.send_alert(
                        f"New Samsung Promo: {promo['title']}",
                        f"Promo page: {promo['url']}"
                    )
                    models = await self.scraper.scrape_promo_details(promo["url"])
                    promo['models'] = models
                    for model in models:
                        price_info = await self.scraper.find_lowest_price(model, self.retailer_urls)
                        if not price_info:
                            continue
                        price_history = self.db.get_price_history(model)
                        if price_history and price_info["price"] > min(p["price"] for p in price_history):
                            continue
                        alert_msg = (
                            f"Model: {model}\n"
                            f"Store: {price_info['store']}\n"
                            f"Price: {price_info['price']} PLN\n"
                            f"URL: {price_info['url']}"
                        )
                        self.notifier.send_alert(f"Deal found: {model}", alert_msg)
                        self.db.update_price(model, price_info)
                    self.db.add_promo(promo)
        except Exception as e:
            self.logger.error(f"Error in check_for_new_promos: {e}")
            self.notifier.send_alert("Monitor Error", str(e))

    async def run(self) -> None:
        """Main loop: runs the monitor and UI server."""
        ui_thread = threading.Thread(target=run_ui_server, kwargs={"port": 8080}, daemon=True)
        ui_thread.start()
        while True:
            await self.check_for_new_promos()
            await asyncio.sleep(self.interval)
