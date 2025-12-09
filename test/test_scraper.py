import pytest
from src.scraper import Scraper

class DummyConfig(dict):
    def get(self, k, d=None):
        return super().get(k, d)

def test_parse_samsung_promos():
    html = '''<div><a href="/promo1">Promo 1 cashback</a></div>'''
    config = DummyConfig(headers={}, promo_keywords=["cashback"])
    scraper = Scraper(config)
    promos = scraper.parse_samsung_promos(html)
    assert len(promos) == 1
    assert promos[0]["id"] == "/promo1"

def test_parse_samsung_promos_no_match():
    html = '''<div><a href="/promo2">Promo 2</a></div>'''
    config = DummyConfig(headers={}, promo_keywords=["cashback"])
    scraper = Scraper(config)
    promos = scraper.parse_samsung_promos(html)
    assert promos == []
