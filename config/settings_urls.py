from django.urls import include, path
from rest_framework.routers import DefaultRouter

from accounts.settings_views import ManagedUserViewSet, RoleViewSet
from products.settings_views import (
    CategoryViewSet,
    DiscountRateQuantifierViewSet,
    PurchaseOriginViewSet,
    SizeQuantifierViewSet,
)

router = DefaultRouter()
router.register("roles", RoleViewSet, basename="settings-role")
router.register("users", ManagedUserViewSet, basename="settings-user")
router.register("categories", CategoryViewSet, basename="settings-category")
router.register("purchase-origins", PurchaseOriginViewSet, basename="settings-purchase-origin")
router.register("size-quantifiers", SizeQuantifierViewSet, basename="settings-size-quantifier")
router.register(
    "discount-quantifiers",
    DiscountRateQuantifierViewSet,
    basename="settings-discount-quantifier",
)

urlpatterns = [
    path("", include(router.urls)),
]
