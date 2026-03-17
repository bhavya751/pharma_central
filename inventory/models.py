from django.db import models
from django.utils import timezone


class Drug(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    quantity_on_hand = models.PositiveIntegerField(default=0)
    min_quantity = models.PositiveIntegerField(default=0)

    expiration_date = models.DateField(null=True, blank=True)

    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "code"]
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["name"]),
            models.Index(fields=["expiration_date"]),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"

    @property
    def is_low_stock(self) -> bool:
        return self.quantity_on_hand <= self.min_quantity

    @property
    def is_expired(self) -> bool:
        if not self.expiration_date:
            return False
        return self.expiration_date < timezone.localdate()
