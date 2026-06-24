from rest_framework import serializers

from .category_icons import ALLOWED_CATEGORY_ICONS, DEFAULT_CATEGORY_ICON
from .models import (
    Category,
    DiscountRateQuantifier,
    Product,
    ProductInventory,
    PurchaseOrigin,
    SizeQuantifier,
)


class CategorySerializer(serializers.ModelSerializer):
    icon = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Category
        fields = ["id", "name", "icon"]

    def validate_icon(self, value):
        if not value or not value.strip():
            return DEFAULT_CATEGORY_ICON
        icon = value.strip()
        if icon not in ALLOWED_CATEGORY_ICONS:
            raise serializers.ValidationError("Invalid category icon.")
        return icon


class PurchaseOriginSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchaseOrigin
        fields = ["id", "name"]


class SizeQuantifierSerializer(serializers.ModelSerializer):
    class Meta:
        model = SizeQuantifier
        fields = ["id", "name"]


class DiscountRateQuantifierSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscountRateQuantifier
        fields = ["id", "name"]


class ProductInventorySerializer(serializers.ModelSerializer):
    product_size_quantifier_name = serializers.CharField(
        source="product_size_quantifier.name",
        read_only=True,
    )
    product_discount_rate_quantifier_name = serializers.CharField(
        source="product_discount_rate_quantifier.name",
        read_only=True,
    )

    class Meta:
        model = ProductInventory
        fields = [
            "id",
            "product_batch_no",
            "product_mfg_date",
            "product_exp_date",
            "product_purchase_date",
            "product_purchase_rate",
            "product_size_quantifier",
            "product_size_quantifier_name",
            "product_size_value",
            "product_sale_rate",
            "product_discount_rate_quantifier",
            "product_discount_rate_quantifier_name",
            "product_discount_rate",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ProductInventoryCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductInventory
        fields = [
            "product_batch_no",
            "product_mfg_date",
            "product_exp_date",
            "product_purchase_date",
            "product_purchase_rate",
            "product_size_quantifier",
            "product_size_value",
            "product_sale_rate",
            "product_discount_rate_quantifier",
            "product_discount_rate",
        ]


class ProductSerializer(serializers.ModelSerializer):
    product_category_name = serializers.CharField(
        source="product_category.name",
        read_only=True,
    )
    product_category_icon = serializers.CharField(
        source="product_category.icon",
        read_only=True,
    )
    product_purchase_origin_name = serializers.CharField(
        source="product_purchase_origin.name",
        read_only=True,
    )
    inventories = ProductInventorySerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "product_bar_code",
            "product_name",
            "product_visibility",
            "product_category",
            "product_category_name",
            "product_category_icon",
            "product_purchase_origin",
            "product_purchase_origin_name",
            "inventories",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ProductCreateSerializer(serializers.ModelSerializer):
    inventory = ProductInventoryCreateSerializer()

    class Meta:
        model = Product
        fields = [
            "product_bar_code",
            "product_name",
            "product_visibility",
            "product_category",
            "product_purchase_origin",
            "inventory",
        ]

    def create(self, validated_data):
        inventory_data = validated_data.pop("inventory")
        product = Product.objects.create(**validated_data)
        ProductInventory.objects.create(product=product, **inventory_data)
        return product

    def to_representation(self, instance):
        return ProductSerializer(instance).data


class ProductUpdateSerializer(serializers.ModelSerializer):
    inventory = ProductInventoryCreateSerializer(required=False)

    class Meta:
        model = Product
        fields = [
            "product_bar_code",
            "product_name",
            "product_visibility",
            "product_category",
            "product_purchase_origin",
            "inventory",
        ]

    def update(self, instance, validated_data):
        inventory_data = validated_data.pop("inventory", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if inventory_data:
            inventory = instance.inventories.first()
            if inventory:
                for attr, value in inventory_data.items():
                    setattr(inventory, attr, value)
                inventory.save()
            else:
                ProductInventory.objects.create(product=instance, **inventory_data)

        return instance

    def to_representation(self, instance):
        return ProductSerializer(instance).data


class ProductLookupSerializer(serializers.Serializer):
    categories = CategorySerializer(many=True)
    purchase_origins = PurchaseOriginSerializer(many=True)
    size_quantifiers = SizeQuantifierSerializer(many=True)
    discount_rate_quantifiers = DiscountRateQuantifierSerializer(many=True)
