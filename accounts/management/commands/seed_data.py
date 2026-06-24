from django.core.management.base import BaseCommand

from accounts.models import Role
from products.category_icons import DEFAULT_CATEGORY_ICON, SEED_CATEGORY_ICONS
from products.models import (
    Category,
    DiscountRateQuantifier,
    PurchaseOrigin,
    SizeQuantifier,
)


class Command(BaseCommand):
    help = "Seed roles and product lookup tables"

    def handle(self, *args, **options):
        roles = [
            ("Super Admin", "superadmin"),
            ("Admin", "admin"),
            ("User", "user"),
        ]
        for name, slug in roles:
            Role.objects.get_or_create(name=name, slug=slug)

        categories = [
            "Confectionery",
            "Dairy",
            "Beverages",
            "Snacks",
            "Grocery",
            "Frozen Foods",
            "Personal Care",
        ]
        for name in categories:
            Category.objects.get_or_create(
                name=name,
                defaults={
                    "icon": SEED_CATEGORY_ICONS.get(name, DEFAULT_CATEGORY_ICON),
                },
            )

        origins = ["Local", "Distributor", "Wholesale", "Import", "Manufacturer"]
        for name in origins:
            PurchaseOrigin.objects.get_or_create(name=name)

        sizes = ["gm", "kg", "ml", "litre", "piece", "pack", "dozen"]
        for name in sizes:
            SizeQuantifier.objects.get_or_create(name=name)

        discount_types = ["Percentage", "Rate"]
        for name in discount_types:
            DiscountRateQuantifier.objects.get_or_create(name=name)

        self.stdout.write(self.style.SUCCESS("Seed data created successfully."))
