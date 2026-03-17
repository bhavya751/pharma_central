from django.contrib import admin

from .models import Drug


@admin.register(Drug)
class DrugAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "quantity_on_hand", "min_quantity", "expiration_date", "unit_price")
    search_fields = ("code", "name", "description")
    list_filter = ("expiration_date",)
    ordering = ("name", "code")
