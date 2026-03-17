from rest_framework import serializers, viewsets
from .models import Customer, Debtor


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            "id",
            "full_name",
            "phone",
            "email",
            "address",
            "created_at",
            "updated_at",
        ]


class DebtorSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)

    class Meta:
        model = Debtor
        fields = ["id", "customer", "customer_name", "balance", "notes", "updated_at"]


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

    search_fields = ["full_name", "phone", "email"]
    ordering_fields = ["full_name", "updated_at", "created_at"]
    ordering = ["full_name"]


class DebtorViewSet(viewsets.ModelViewSet):
    queryset = Debtor.objects.select_related("customer").all()
    serializer_class = DebtorSerializer

    ordering_fields = ["balance", "updated_at"]
    ordering = ["-updated_at"]

