import os
import pytest
from src.database import PromoDatabase

def test_database_add_and_check_promo(tmp_path):
    db_file = tmp_path / "test_db.json"
    db = PromoDatabase(str(db_file))
    promo = {"id": "promo1", "title": "Test Promo", "url": "http://example.com"}
    assert db.is_new_promo("promo1")
    db.add_promo(promo)
    assert not db.is_new_promo("promo1")
    assert db.data["promos"]["promo1"]["title"] == "Test Promo"

def test_database_price_history(tmp_path):
    db_file = tmp_path / "test_db.json"
    db = PromoDatabase(str(db_file))
    model = "model1"
    price1 = {"store": "store1", "price": 100, "url": "url1"}
    price2 = {"store": "store2", "price": 90, "url": "url2"}
    db.update_price(model, price1)
    db.update_price(model, price2)
    history = db.get_price_history(model)
    assert len(history) == 2
    assert history[1]["price"] == 90
