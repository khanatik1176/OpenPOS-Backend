from django.contrib import admin

from .models import (
    Category,
    DiscountRateQuantifier,
    Product,
    ProductInventory,
    PurchaseOrigin,
    SizeQuantifier,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(PurchaseOrigin)
class PurchaseOriginAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(SizeQuantifier)
class SizeQuantifierAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(DiscountRateQuantifier)
class DiscountRateQuantifierAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


class ProductInventoryInline(admin.TabularInline):
    model = ProductInventory
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "product_name",
        "product_bar_code",
        "product_category",
        "product_visibility",
    )
    list_filter = ("product_visibility", "product_category", "product_purchase_origin")
    search_fields = ("product_name", "product_bar_code")
    inlines = [ProductInventoryInline]


@admin.register(ProductInventory)
class ProductInventoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "product",
        "product_batch_no",
        "product_sale_rate",
        "product_exp_date",
    )
    list_filter = ("product_size_quantifier", "product_discount_rate_quantifier")
    search_fields = ("product__product_name", "product_batch_no")
