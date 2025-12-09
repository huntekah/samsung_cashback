# src/scraper.py
import logging
import httpx
from bs4 import BeautifulSoup
from typing import Dict, Any, List

class Scraper:
    """
    Handles all web scraping tasks for Samsung promotions and retailer prices.
    """
    def __init__(self, config: Dict[str, Any]):
        """Initializes the scraper with headers and keywords from config."""
        self.headers = config.get("headers", {})
        self.keywords = config.get("promo_keywords", [])
        self.logger = logging.getLogger("Scraper")

    async def fetch_html(self, url: str) -> str:
        """Fetches HTML content from a URL asynchronously."""
        try:
            async with httpx.AsyncClient(headers=self.headers, timeout=20) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                return resp.text
        except Exception as e:
            self.logger.error(f"Failed to fetch {url}: {e}")
            return ""

    def parse_samsung_promos(self, html: str) -> List[Dict[str, Any]]:
        """Parses the Samsung promotions page and extracts promo blocks."""
        soup = BeautifulSoup(html, "lxml")
        promos = []
        for promo in soup.find_all("div"):  # Adjust selector as needed
            text = promo.get_text(" ", strip=True).lower()
            if any(kw in text for kw in self.keywords):
                link = promo.find("a", href=True)
                if link:
                    promo_id = link['href']
                    promos.append({
                        "id": promo_id,
                        "title": promo.get_text(" ", strip=True),
                        "url": link['href']
                    })
        return promos

    async def scrape_promo_details(self, promo_url: str) -> List[str]:
        """Scrapes a promo subpage for eligible product models."""
        html = await self.fetch_html(promo_url)
        if not html:
            return []
        soup = BeautifulSoup(html, "lxml")
        models = []
        for tag in soup.find_all("span", class_="model-name"):
            models.append(tag.get_text(strip=True))
        return models

    async def find_lowest_price(self, model_name: str, retailer_urls: Dict[str, str]) -> Dict[str, Any]:
        """Finds the lowest price for a model across all retailers."""
        results = []
        async with httpx.AsyncClient(headers=self.headers, timeout=20) as client:
            for store, base_url in retailer_urls.items():
                search_url = base_url + model_name
                try:
                    resp = await client.get(search_url)
                    resp.raise_for_status()
                    price, url = self._parse_price(store, resp.text)
                    if price is not None:
                        results.append({"store": store, "price": price, "url": url})
                except Exception as e:
                    self.logger.warning(f"Failed to fetch price for {model_name} from {store}: {e}")
                    continue
        if not results:
            return {}
        return min(results, key=lambda x: x["price"])

    def _parse_price(self, store: str, html: str):
        """Custom parsing logic for each retailer's search results."""
        soup = BeautifulSoup(html, "lxml")
        def safe_link(item):
            if item:
                parent = item.find_parent("a")
                if parent and parent.has_attr("href"):
                    return parent["href"]
            return None
        if store == "x-kom":
            item = soup.find("span", class_="sc-6n68ef-0")
            price = self._extract_price(item)
            link = safe_link(item)
            return price, link
        elif store == "rtv_euro_agd":
            item = soup.find("div", class_="product-price")
            price = self._extract_price(item)
            link = safe_link(item)
            return price, link
        elif store == "mediamarkt":
            item = soup.find("span", class_="price")
            price = self._extract_price(item)
            link = safe_link(item)
            return price, link
        elif store == "mediaexpert":
            item = soup.find("span", class_="prices__price")
            price = self._extract_price(item)
            link = safe_link(item)
            return price, link
        elif store == "samsung_shop":
            item = soup.find("span", class_="product-card__price--final")
            price = self._extract_price(item)
            link = safe_link(item)
            return price, link
        return None, None

    def _extract_price(self, tag):
        """Extracts a float price from a BeautifulSoup tag."""
        if tag and tag.get_text():
            text = tag.get_text().replace(" ", "").replace("zł", "").replace(",", ".")
            try:
                return float(''.join(filter(lambda c: c.isdigit() or c == '.', text)))
            except Exception:
                return None
        return None
