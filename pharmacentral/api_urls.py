from django.urls import include, path
from rest_framework.routers import DefaultRouter

from customers.api import CustomerViewSet, DebtorViewSet
from inventory.api import DrugViewSet, InventoryAlertView
from sales.api import SaleViewSet

router = DefaultRouter()
router.register(r"inventory/drugs", DrugViewSet, basename="drug")
router.register(r"customers", CustomerViewSet, basename="customer")
router.register(r"debtors", DebtorViewSet, basename="debtor")
router.register(r"sales", SaleViewSet, basename="sale")

urlpatterns = [
    path("", include(router.urls)),
    path("inventory/alerts/", InventoryAlertView.as_view(), name="inventory-alerts"),
]

