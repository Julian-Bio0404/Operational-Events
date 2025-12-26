from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.events.models import (
    AdjustmentEvent,
    CollectionEvent,
    Customer,
    InventoryMovement,
    Item,
    License,
    OperationalEvent,
    SaleEvent,
    Supplier,
    TransferEvent,
    Warehouse,
)


@admin.register(License)
class LicenseAdmin(ModelAdmin):
    list_display = ("id", "name", "status", "created")
    search_fields = ("name", "status")


@admin.register(Warehouse)
class WarehouseAdmin(ModelAdmin):
    list_display = ("id", "name", "created")
    search_fields = ("name",)


@admin.register(Supplier)
class SupplierAdmin(ModelAdmin):
    list_display = ("id", "name", "email", "created")
    search_fields = ("name", "email")


@admin.register(Item)
class ItemAdmin(ModelAdmin):
    list_display = ("id", "sku", "name", "created")
    search_fields = ("sku", "name")


@admin.register(Customer)
class CustomerAdmin(ModelAdmin):
    list_display = ("id", "name", "email", "created")
    search_fields = ("name", "email")


class OperationalEventProxyAdmin(ModelAdmin):
    event_type_value = None
    exclude = ("event_type",)
    list_display = (
        "id",
        "event_timestamp",
        "license",
        "warehouse",
        "item",
        "created_by",
    )
    list_filter = ("license", "warehouse", "created_by")
    search_fields = ("item__name", "license__name", "warehouse__name")

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if self.event_type_value:
            return qs.filter(event_type=self.event_type_value)
        return qs

    def save_model(self, request, obj, form, change):
        if self.event_type_value:
            obj.event_type = self.event_type_value
        super().save_model(request, obj, form, change)


@admin.register(CollectionEvent)
class CollectionEventAdmin(OperationalEventProxyAdmin):
    event_type_value = OperationalEvent.EventType.COLLECTION
    fields = (
        "license",
        "warehouse",
        "item",
        "event_timestamp",
        "supplier",
        "collected_quantity",
        "created_by",
    )


@admin.register(TransferEvent)
class TransferEventAdmin(OperationalEventProxyAdmin):
    event_type_value = OperationalEvent.EventType.TRANSFER
    fields = (
        "license",
        "warehouse",
        "source_warehouse",
        "target_warehouse",
        "item",
        "event_timestamp",
        "transferred_quantity",
        "created_by",
    )


@admin.register(SaleEvent)
class SaleEventAdmin(OperationalEventProxyAdmin):
    event_type_value = OperationalEvent.EventType.SALE
    fields = (
        "license",
        "warehouse",
        "item",
        "event_timestamp",
        "customer",
        "sold_quantity",
        "unit_price",
        "created_by",
    )


@admin.register(AdjustmentEvent)
class AdjustmentEventAdmin(OperationalEventProxyAdmin):
    event_type_value = OperationalEvent.EventType.ADJUSTMENT
    fields = (
        "license",
        "warehouse",
        "item",
        "event_timestamp",
        "reason",
        "adjusted_quantity",
        "adjustment_direction",
        "created_by",
    )


@admin.register(InventoryMovement)
class InventoryMovementAdmin(ModelAdmin):
    list_display = ("id", "movement_type", "item", "warehouse", "created")
    list_filter = ("movement_type", "license")
    search_fields = ("item__name",)
