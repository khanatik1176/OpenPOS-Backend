from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand

from products.models import (
    Category,
    DiscountRateQuantifier,
    Product,
    ProductInventory,
    PurchaseOrigin,
    SizeQuantifier,
)


class Command(BaseCommand):
    help = "Seed sample Bangladeshi products with inventory"

    def handle(self, *args, **options):
        today = date.today()

        def get_lookup(model, name):
            return model.objects.get(name=name)

        products_data = [
            {
                "bar_code": "BD-PRAN-JUICE-1L",
                "name": "PRAN Mango Juice",
                "category": "Beverages",
                "origin": "Local",
                "batch": "PRAN-2026-01",
                "size_q": "litre",
                "size_v": "1",
                "purchase": "85.00",
                "sale": "110.00",
                "discount_q": "Percentage",
                "discount": "5.00",
            },
            {
                "bar_code": "BD-AKIJ-BISCUIT",
                "name": "Bakemans Butter Biscuit",
                "category": "Confectionery",
                "origin": "Manufacturer",
                "batch": "AKIJ-2026-02",
                "size_q": "pack",
                "size_v": "1",
                "purchase": "35.00",
                "sale": "45.00",
                "discount_q": "Percentage",
                "discount": "0.00",
            },
            {
                "bar_code": "BD-MILK-FRESH-1L",
                "name": "Milk Vita Full Cream Milk",
                "category": "Dairy",
                "origin": "Local",
                "batch": "MV-2026-03",
                "size_q": "litre",
                "size_v": "1",
                "purchase": "95.00",
                "sale": "115.00",
                "discount_q": "Rate",
                "discount": "0.00",
            },
            {
                "bar_code": "BD-MGI-ATTA-2KG",
                "name": "MGI Fortified Atta",
                "category": "Grocery",
                "origin": "Wholesale",
                "batch": "MGI-2026-04",
                "size_q": "kg",
                "size_v": "2",
                "purchase": "110.00",
                "sale": "135.00",
                "discount_q": "Percentage",
                "discount": "3.00",
            },
            {
                "bar_code": "BD-SQUARE-SOAP",
                "name": "Meril Soap",
                "category": "Personal Care",
                "origin": "Distributor",
                "batch": "SQ-2026-05",
                "size_q": "piece",
                "size_v": "1",
                "purchase": "28.00",
                "sale": "35.00",
                "discount_q": "Percentage",
                "discount": "0.00",
            },
            {
                "bar_code": "BD-ACI-SALT-1KG",
                "name": "ACI Pure Salt",
                "category": "Grocery",
                "origin": "Wholesale",
                "batch": "ACI-2026-06",
                "size_q": "kg",
                "size_v": "1",
                "purchase": "22.00",
                "sale": "28.00",
                "discount_q": "Rate",
                "discount": "0.00",
            },
            {
                "bar_code": "BD-TEA-ISTEAK",
                "name": "Ispahani Mirzapore Tea",
                "category": "Beverages",
                "origin": "Import",
                "batch": "ISP-2026-07",
                "size_q": "pack",
                "size_v": "1",
                "purchase": "180.00",
                "sale": "210.00",
                "discount_q": "Percentage",
                "discount": "2.00",
            },
            {
                "bar_code": "BD-CHIPS-BP",
                "name": "Bombay Sweets Potato Chips",
                "category": "Snacks",
                "origin": "Local",
                "batch": "BS-2026-08",
                "size_q": "pack",
                "size_v": "1",
                "purchase": "18.00",
                "sale": "25.00",
                "discount_q": "Percentage",
                "discount": "0.00",
            },
        ]

        created = 0
        for item in products_data:
            if Product.objects.filter(product_bar_code=item["bar_code"]).exists():
                continue

            product = Product.objects.create(
                product_bar_code=item["bar_code"],
                product_name=item["name"],
                product_visibility=True,
                product_category=get_lookup(Category, item["category"]),
                product_purchase_origin=get_lookup(PurchaseOrigin, item["origin"]),
            )
            ProductInventory.objects.create(
                product=product,
                product_batch_no=item["batch"],
                product_mfg_date=today.replace(month=1, day=1),
                product_exp_date=today.replace(month=12, day=31),
                product_purchase_date=today,
                product_purchase_rate=Decimal(item["purchase"]),
                product_size_quantifier=get_lookup(SizeQuantifier, item["size_q"]),
                product_size_value=Decimal(item["size_v"]),
                product_sale_rate=Decimal(item["sale"]),
                product_discount_rate_quantifier=get_lookup(
                    DiscountRateQuantifier,
                    item["discount_q"],
                ),
                product_discount_rate=Decimal(item["discount"]),
            )
            created += 1

        self.stdout.write(
            self.style.SUCCESS(f"Seeded {created} Bangladeshi products.")
        )
