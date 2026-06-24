from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdmin
from core.models import AuditLog
from core.serializers import AuditLogSerializer
from products.models import Category, Product, ProductInventory

User = get_user_model()


class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = timezone.now()
        week_ago = now - timedelta(days=6)

        products = Product.objects.select_related("product_category")
        total_products = products.count()
        active_products = products.filter(product_visibility=True).count()
        inactive_products = total_products - active_products

        categories_count = Category.objects.count()
        inventory_batches = ProductInventory.objects.count()

        latest_inventory_value = ProductInventory.objects.aggregate(
            total=Sum("product_sale_rate"),
        )["total"] or Decimal("0")

        products_by_category = (
            Category.objects.annotate(product_count=Count("products"))
            .order_by("-product_count", "name")
            .values("name", "icon", "product_count")
        )

        activity_by_day = (
            AuditLog.objects.filter(created_at__date__gte=week_ago.date())
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(count=Count("id"))
            .order_by("day")
        )

        day_map = {
            (week_ago.date() + timedelta(days=i)).isoformat(): 0
            for i in range(7)
        }
        for row in activity_by_day:
            if row["day"]:
                day_map[row["day"].isoformat()] = row["count"]

        activity_timeline = [
            {"date": date, "count": count}
            for date, count in day_map.items()
        ]

        action_breakdown = (
            AuditLog.objects.values("action")
            .annotate(count=Count("id"))
            .order_by("-count")
        )

        recent_logs = AuditLog.objects.select_related("user")[:8]
        recent_activity = AuditLogSerializer(recent_logs, many=True).data

        top_products = []
        for product in products.filter(product_visibility=True).order_by("product_name")[:5]:
            latest = product.inventories.order_by("-created_at").first()
            if latest:
                top_products.append(
                    {
                        "id": product.id,
                        "name": product.product_name,
                        "category": product.product_category.name,
                        "category_icon": product.product_category.icon,
                        "sale_rate": str(latest.product_sale_rate),
                    }
                )

        top_products.sort(
            key=lambda item: Decimal(item["sale_rate"]),
            reverse=True,
        )
        top_products = top_products[:5]

        summary = {
            "total_products": total_products,
            "active_products": active_products,
            "inactive_products": inactive_products,
            "total_categories": categories_count,
            "inventory_batches": inventory_batches,
            "inventory_sale_value": str(latest_inventory_value),
        }

        if IsAdmin().has_permission(request, self):
            summary["total_users"] = User.objects.filter(
                role__slug__in=["admin", "user"],
            ).count()
            summary["recent_logins"] = AuditLog.objects.filter(
                action=AuditLog.Action.LOGIN,
                created_at__date__gte=week_ago.date(),
            ).count()

        return Response(
            {
                "summary": summary,
                "products_by_category": [
                    {
                        "name": row["name"],
                        "icon": row["icon"],
                        "count": row["product_count"],
                    }
                    for row in products_by_category
                ],
                "activity_timeline": activity_timeline,
                "action_breakdown": list(action_breakdown),
                "recent_activity": recent_activity,
                "top_products": top_products,
            }
        )
