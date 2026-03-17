from django.contrib import admin

from .models import Customer, Debtor


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "email", "updated_at")
    search_fields = ("full_name", "phone", "email")
    ordering = ("full_name",)


@admin.register(Debtor)
class DebtorAdmin(admin.ModelAdmin):
    list_display = ("customer", "balance", "updated_at")
    search_fields = ("customer__full_name", "customer__phone")
    ordering = ("-updated_at",)
