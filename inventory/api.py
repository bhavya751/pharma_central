from datetime import timedelta

from django.db.models import F, Q
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Drug


class DrugSerializer(serializers.ModelSerializer):
    is_low_stock = serializers.BooleanField(read_only=True)
    is_expired = serializers.BooleanField(read_only=True)

    class Meta:
        model = Drug
        fields = [
            "id",
            "code",
            "name",
            "description",
            "quantity_on_hand",
            "min_quantity",
            "expiration_date",
            "unit_price",
            "is_low_stock",
            "is_expired",
            "created_at",
            "updated_at",
        ]


class DrugViewSet(viewsets.ModelViewSet):
    queryset = Drug.objects.all()
    serializer_class = DrugSerializer

    filterset_fields = ["code", "name"]
    search_fields = ["name", "code", "description"]
    ordering_fields = ["name", "code", "quantity_on_hand", "expiration_date", "updated_at"]
    ordering = ["name", "code"]


class InventoryAlertView(APIView):
    def get(self, request):
        try:
            expiring_days = int(request.query_params.get("expiring_days", "30"))
        except ValueError:
            expiring_days = 30

        today = timezone.localdate()
        expiring_by = today + timedelta(days=max(0, expiring_days))

        low_stock_qs = Drug.objects.filter(quantity_on_hand__lte=F("min_quantity")).order_by("quantity_on_hand")
        expired_qs = Drug.objects.filter(expiration_date__lt=today).order_by("expiration_date")
        expiring_qs = Drug.objects.filter(
            Q(expiration_date__gte=today) & Q(expiration_date__lte=expiring_by)
        ).order_by("expiration_date")

        return Response(
            {
                "as_of": str(today),
                "expiring_days": expiring_days,
                "low_stock": DrugSerializer(low_stock_qs, many=True).data,
                "expired": DrugSerializer(expired_qs, many=True).data,
                "expiring_soon": DrugSerializer(expiring_qs, many=True).data,
            }
        )

