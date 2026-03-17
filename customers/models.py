from django.db import models


class Customer(models.Model):
    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["full_name"]
        indexes = [models.Index(fields=["full_name"]), models.Index(fields=["phone"])]

    def __str__(self) -> str:
        return self.full_name


class Debtor(models.Model):
    customer = models.OneToOneField(Customer, on_delete=models.CASCADE, related_name="debtor")
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        return f"{self.customer.full_name} - {self.balance}"
