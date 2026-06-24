from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProductLookupView, ProductViewSet

router = DefaultRouter()
router.register("", ProductViewSet, basename="product")

urlpatterns = [
    path("lookups/", ProductLookupView.as_view(), name="product-lookups"),
    path("", include(router.urls)),
]
