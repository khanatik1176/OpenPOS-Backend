from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, default="folder-tree")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class PurchaseOrigin(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class SizeQuantifier(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class DiscountRateQuantifier(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    product_bar_code = models.CharField(max_length=100, unique=True)
    product_name = models.CharField(max_length=255)
    product_visibility = models.BooleanField(default=True)
    product_category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
    )
    product_purchase_origin = models.ForeignKey(
        PurchaseOrigin,
        on_delete=models.PROTECT,
        related_name="products",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.product_name


class ProductInventory(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="inventories",
    )
    product_batch_no = models.CharField(max_length=100)
    product_mfg_date = models.DateField()
    product_exp_date = models.DateField()
    product_purchase_date = models.DateField()
    product_purchase_rate = models.DecimalField(max_digits=12, decimal_places=2)
    product_size_quantifier = models.ForeignKey(
        SizeQuantifier,
        on_delete=models.PROTECT,
        related_name="inventories",
    )
    product_size_value = models.DecimalField(max_digits=12, decimal_places=2)
    product_sale_rate = models.DecimalField(max_digits=12, decimal_places=2)
    product_discount_rate_quantifier = models.ForeignKey(
        DiscountRateQuantifier,
        on_delete=models.PROTECT,
        related_name="inventories",
    )
    product_discount_rate = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "product inventories"

    def __str__(self):
        return f"{self.product.product_name} - {self.product_batch_no}"
