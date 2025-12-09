# src/database.py
import json
import os
from typing import Dict, Any, List

class PromoDatabase:
    """
    Handles persistent storage of promotions and price history in a JSON file.
    """
    def __init__(self, db_file: str):
        """Initializes the database and loads data from file."""
        self.db_file = db_file
        self.data = self.load_db()

    def load_db(self) -> Dict[str, Any]:
        """Loads the JSON database file into a dictionary."""
        if os.path.exists(self.db_file):
            with open(self.db_file, 'r', encoding='utf-8') as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return {"promos": {}, "prices": {}}
        return {"promos": {}, "prices": {}}

    def save_db(self):
        """Saves the current state of the in-memory dictionary to the JSON file."""
        with open(self.db_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def is_new_promo(self, promo_id: str) -> bool:
        """Checks if a promotion ID is already in the database."""
        return promo_id not in self.data["promos"]

    def add_promo(self, promo_data: Dict[str, Any]):
        """Adds new promotion data to the database."""
        promo_id = promo_data["id"]
        self.data["promos"][promo_id] = promo_data
        self.save_db()

    def get_price_history(self, model: str) -> List[Dict[str, Any]]:
        """Retrieves the price history for a specific model."""
        return self.data["prices"].get(model, [])

    def update_price(self, model: str, new_price: Dict[str, Any]):
        """Updates the price for a model."""
        if model not in self.data["prices"]:
            self.data["prices"][model] = []
        self.data["prices"][model].append(new_price)
        self.save_db()
