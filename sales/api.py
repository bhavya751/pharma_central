from django.db import transaction
from rest_framework import serializers, status, viewsets
from rest_framework.response import Response

from inventory.models import Drug

from .models import Sale, SaleItem, finalize_sale


class SaleItemWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = SaleItem
        fields = ["drug", "quantity", "unit_price"]

    def validate(self, attrs):
        drug: Drug = attrs["drug"]
        qty = attrs["quantity"]
        if qty <= 0:
            raise serializers.ValidationError({"quantity": "Quantity must be greater than 0."})
        if drug.quantity_on_hand < qty:
            raise serializers.ValidationError(
                {"quantity": f"Insufficient stock. On hand: {drug.quantity_on_hand}, requested: {qty}."}
            )
        return attrs


class SaleItemReadSerializer(serializers.ModelSerializer):
    drug_code = serializers.CharField(source="drug.code", read_only=True)
    drug_name = serializers.CharField(source="drug.name", read_only=True)
    line_total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = SaleItem
        fields = ["id", "drug", "drug_code", "drug_name", "quantity", "unit_price", "line_total"]


class SaleSerializer(serializers.ModelSerializer):
    items = SaleItemReadSerializer(many=True, read_only=True)

    class Meta:
        model = Sale
        fields = ["id", "customer", "created_at", "total_amount", "paid_amount", "is_credit", "items"]
        read_only_fields = ["total_amount", "is_credit"]


class SaleCreateSerializer(serializers.ModelSerializer):
    items = SaleItemWriteSerializer(many=True)

    class Meta:
        model = Sale
        fields = ["id", "customer", "created_at", "paid_amount", "items"]

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        sale = Sale.objects.create(**validated_data)
        for item in items_data:
            SaleItem.objects.create(sale=sale, **item)
        finalize_sale(sale)
        return sale


class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.prefetch_related("items", "items__drug").all()

    ordering_fields = ["created_at", "total_amount"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action in {"create"}:
            return SaleCreateSerializer
        return SaleSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        sale = serializer.save()
        return Response(SaleSerializer(sale).data, status=status.HTTP_201_CREATED)

