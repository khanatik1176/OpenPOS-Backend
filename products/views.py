from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsAdmin
from core.audit import log_audit

from .pagination import ProductPagination

from .models import (
    Category,
    DiscountRateQuantifier,
    Product,
    ProductInventory,
    PurchaseOrigin,
    SizeQuantifier,
)
from .serializers import (
    CategorySerializer,
    DiscountRateQuantifierSerializer,
    ProductCreateSerializer,
    ProductInventoryCreateSerializer,
    ProductInventorySerializer,
    ProductSerializer,
    ProductUpdateSerializer,
    PurchaseOriginSerializer,
    SizeQuantifierSerializer,
)


class ProductViewSet(viewsets.ModelViewSet):
    pagination_class = ProductPagination
    queryset = Product.objects.select_related(
        "product_category",
        "product_purchase_origin",
    ).prefetch_related(
        "inventories__product_size_quantifier",
        "inventories__product_discount_rate_quantifier",
    )

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "disable", "enable"):
            return [IsAuthenticated(), IsAdmin()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == "create":
            return ProductCreateSerializer
        if self.action in ("update", "partial_update"):
            return ProductUpdateSerializer
        return ProductSerializer

    def perform_create(self, serializer):
        instance = serializer.save()
        log_audit(self.request, "create", instance)

    def perform_update(self, serializer):
        instance = serializer.save()
        log_audit(self.request, "update", instance)

    def perform_destroy(self, instance):
        log_audit(self.request, "delete", instance)
        instance.delete()

    @action(detail=True, methods=["post"])
    def disable(self, request, pk=None):
        product = self.get_object()
        product.product_visibility = False
        product.save(update_fields=["product_visibility", "updated_at"])
        log_audit(request, "disable", product)
        return Response(ProductSerializer(product).data)

    @action(detail=True, methods=["post"])
    def enable(self, request, pk=None):
        product = self.get_object()
        product.product_visibility = True
        product.save(update_fields=["product_visibility", "updated_at"])
        log_audit(request, "enable", product)
        return Response(ProductSerializer(product).data)

    @action(detail=True, methods=["post"])
    def add_inventory(self, request, pk=None):
        product = self.get_object()
        serializer = ProductInventoryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        inventory = ProductInventory.objects.create(
            product=product,
            **serializer.validated_data,
        )
        log_audit(request, "create", inventory)
        return Response(
            ProductInventorySerializer(inventory).data,
            status=status.HTTP_201_CREATED,
        )


class ProductLookupView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "categories": CategorySerializer(
                    Category.objects.all(),
                    many=True,
                ).data,
                "purchase_origins": PurchaseOriginSerializer(
                    PurchaseOrigin.objects.all(),
                    many=True,
                ).data,
                "size_quantifiers": SizeQuantifierSerializer(
                    SizeQuantifier.objects.all(),
                    many=True,
                ).data,
                "discount_rate_quantifiers": DiscountRateQuantifierSerializer(
                    DiscountRateQuantifier.objects.all(),
                    many=True,
                ).data,
            }
        )
