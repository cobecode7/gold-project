from django.core.management.base import BaseCommand
from core.services import GoldPriceService
from core.models import Product
from decimal import Decimal

class Command(BaseCommand):
    help = 'Updates the base price of gold products based on real-time gold prices.'

    def handle(self, *args, **kwargs):
        self.stdout.write("Starting gold price update...")
        
        service = GoldPriceService()
        try:
            current_24k_price_per_gram = service.get_current_gold_price()
            self.stdout.write(f"Fetched current 24K gold price per gram: ${current_24k_price_per_gram}")
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"Error fetching gold price: {e}"))
            return

        gold_products = Product.objects.filter(purity__gt=0) # Assuming purity > 0 means it's a gold product
        updated_count = 0

        for product in gold_products:
            try:
                # Calculate price per gram for product's specific purity
                price_per_gram_for_purity = service.get_gold_price_per_karat_gram(product.purity)
                
                # Calculate new base price
                new_base_price = price_per_gram_for_purity * product.weight_g
                
                if product.base_price != new_base_price:
                    product.base_price = new_base_price
                    product.save()
                    updated_count += 1
                    self.stdout.write(f"Updated {product.name} (SKU: {product.sku}) to new base price: ${new_base_price:.2f}")
            except Exception as e:
                self.stderr.write(self.style.ERROR(f"Error updating product {product.sku}: {e}"))

        self.stdout.write(self.style.SUCCESS(f"Finished gold price update. {updated_count} products updated."))