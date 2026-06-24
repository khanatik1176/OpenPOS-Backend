from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdmin
from core.audit import log_audit
from products.models import (
    Category,
    DiscountRateQuantifier,
    PurchaseOrigin,
    SizeQuantifier,
)
from products.serializers import (
    CategorySerializer,
    DiscountRateQuantifierSerializer,
    PurchaseOriginSerializer,
    SizeQuantifierSerializer,
)


class AuditedLookupViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, IsAdmin]

    def perform_create(self, serializer):
        instance = serializer.save()
        log_audit(self.request, "create", instance)

    def perform_update(self, serializer):
        instance = serializer.save()
        log_audit(self.request, "update", instance)

    def perform_destroy(self, instance):
        log_audit(self.request, "delete", instance)
        instance.delete()


class CategoryViewSet(AuditedLookupViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class PurchaseOriginViewSet(AuditedLookupViewSet):
    queryset = PurchaseOrigin.objects.all()
    serializer_class = PurchaseOriginSerializer


class SizeQuantifierViewSet(AuditedLookupViewSet):
    queryset = SizeQuantifier.objects.all()
    serializer_class = SizeQuantifierSerializer


class DiscountRateQuantifierViewSet(AuditedLookupViewSet):
    queryset = DiscountRateQuantifier.objects.all()
    serializer_class = DiscountRateQuantifierSerializer
