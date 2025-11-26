import requests
from decimal import Decimal

class GoldPriceService:
    """
    Service to fetch real-time gold prices.
    Initially, this will return a mocked price.
    """
    def __init__(self, api_key=None):
        self.api_key = api_key
        self.base_url = "https://api.metals-api.com/v1/latest" # Example API

    def get_current_gold_price(self, currency='USD', unit='gram'):
        """
        Fetches the current gold price per gram in the specified currency.
        """
        # For now, return a mocked price
        # In a real scenario, this would make an API call
        # e.g., response = requests.get(f"{self.base_url}?access_key={self.api_key}&base=XAU&symbols={currency}")
        # data = response.json()
        # return Decimal(data['rates'][currency]) if unit == 'gram' else convert_to_other_unit(data['rates'][currency], unit)
        
        # Mocked price: $65 per gram (approx for 24k gold)
        return Decimal('65.00')

    def get_gold_price_per_karat_gram(self, karat_purity, currency='USD'):
        """
        Calculates the gold price per gram for a given karat purity.
        """
        if not (0 < karat_purity <= 24):
            raise ValueError("Karat purity must be between 1 and 24.")
        
        price_24k_per_gram = self.get_current_gold_price(currency=currency, unit='gram')
        price_per_karat_gram = (price_24k_per_gram / Decimal('24')) * Decimal(str(karat_purity))
        return price_per_karat_gram