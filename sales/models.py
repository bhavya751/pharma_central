from django.db import models
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from customers.models import Customer, Debtor
from inventory.models import Drug


class Sale(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name="sales")
    created_at = models.DateTimeField(default=timezone.now)

    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        ordering = ["-created_at"]

    @property
    def is_credit(self) -> bool:
        return self.paid_amount < self.total_amount

    def __str__(self) -> str:
        return f"Sale #{self.pk or 'new'}"


class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name="items")
    drug = models.ForeignKey(Drug, on_delete=models.PROTECT, related_name="sale_items")
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["id"]

    @property
    def line_total(self):
        return self.quantity * self.unit_price

    def __str__(self) -> str:
        return f"{self.drug.name} x {self.quantity}"


@transaction.atomic
def finalize_sale(sale: Sale) -> Sale:
    sale = Sale.objects.select_for_update().prefetch_related("items", "items__drug").get(pk=sale.pk)

    total = 0
    for item in sale.items.all():
        total += item.line_total

    sale.total_amount = total
    sale.save(update_fields=["total_amount"])

    # Decrement stock
    for item in sale.items.all():
        Drug.objects.filter(pk=item.drug_id).update(quantity_on_hand=F("quantity_on_hand") - item.quantity)

    # Update debtor balance if credit sale
    if sale.customer_id and sale.is_credit:
        debtor, _ = Debtor.objects.get_or_create(customer_id=sale.customer_id)
        debtor.balance = debtor.balance + (sale.total_amount - sale.paid_amount)
        debtor.save(update_fields=["balance", "updated_at"])

    return sale
