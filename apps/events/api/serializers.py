from django.db import transaction
from rest_framework import serializers

from apps.events.models import (
    AdjustmentEvent,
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


class LicenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = License
        fields = ("id", "name", "status")


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = ("id", "name")


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = ("id", "sku", "name")


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ("id", "name", "email")


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ("id", "name", "email")


class EventBaseSerializer(serializers.ModelSerializer):
    event_timestamp = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()

    def get_event_timestamp(self, instance):
        if instance.event_timestamp is None:
            return None
        return int(instance.event_timestamp.timestamp())

    def get_created_at(self, instance):
        return instance.created.isoformat()


class EventCreateSerializer(EventBaseSerializer):
    """Serializer used to validate and create operational events."""

    license = serializers.PrimaryKeyRelatedField(
        queryset=License.objects.all(),
        error_messages={
            "does_not_exist": "License does not exist by '{pk_value}' ID.",
            "incorrect_type": "License id must be a valid UUID.",
        },
    )
    warehouse = serializers.PrimaryKeyRelatedField(
        queryset=Warehouse.objects.all(),
        error_messages={
            "does_not_exist": "Warehouse does not exist by '{pk_value}' ID.",
            "incorrect_type": "Warehouse id must be a valid UUID.",
        },
    )
    item = serializers.PrimaryKeyRelatedField(
        queryset=Item.objects.all(),
        error_messages={
            "does_not_exist": "Item does not exist by '{pk_value}' ID.",
            "incorrect_type": "Item id must be a valid UUID.",
        },
    )

    class Meta:
        model = OperationalEvent
        fields = (
            "id",
            "license",
            "warehouse",
            "item",
            "event_type",
            "event_timestamp",
            "supplier",
            "collected_quantity",
            "source_warehouse",
            "target_warehouse",
            "transferred_quantity",
            "customer",
            "sold_quantity",
            "unit_price",
            "reason",
            "adjusted_quantity",
            "adjustment_direction",
            "created_at",
        )
        read_only_fields = ("id", "event_timestamp", "created_at")

    def validate_license(self, value):
        if value.status != License.Status.ACTIVE:
            raise serializers.ValidationError(
                f"License must be {License.Status.ACTIVE.label} to create events."
            )
        return value

    def create(self, validated_data):
        user = self.context["request"].user
        validated_data["created_by"] = user
        with transaction.atomic():
            event = OperationalEvent.objects.create(**validated_data)
            apply_inventory_impact(event)
        return event

    def validate(self, attrs):
        event_type = attrs.get("event_type")
        errors = {}

        def add_error(field, message):
            errors.setdefault(field, []).append(message)

        def validate_collection(data):
            if data.get("supplier") is None:
                add_error("supplier", "Supplier is required for collection events.")
            quantity = data.get("collected_quantity")
            if quantity is None or quantity <= 0:
                add_error(
                    "collected_quantity",
                    "Collected quantity must be provided and greater than zero.",
                )

        def validate_transfer(data):
            source = data.get("source_warehouse")
            target = data.get("target_warehouse")
            quantity = data.get("transferred_quantity")
            if source is None:
                add_error("source_warehouse", "Source warehouse is required.")
            if target is None:
                add_error("target_warehouse", "Target warehouse is required.")
            if source is not None and target is not None and source == target:
                add_error(
                    "target_warehouse",
                    "Target warehouse must be different from the source warehouse.",
                )
            if (
                source is not None
                and data.get("warehouse") is not None
                and data["warehouse"] != source
            ):
                add_error(
                    "warehouse",
                    "Warehouse must match the source warehouse for transfers.",
                )
            if quantity is None or quantity <= 0:
                add_error(
                    "transferred_quantity",
                    "Transferred quantity must be provided and greater than zero.",
                )

        def validate_sale(data):
            if data.get("customer") is None:
                add_error("customer", "Customer is required for sale events.")
            sold_quantity = data.get("sold_quantity")
            if sold_quantity is None or sold_quantity <= 0:
                add_error(
                    "sold_quantity",
                    "Sold quantity must be provided and greater than zero.",
                )
            unit_price = data.get("unit_price")
            if unit_price is None or unit_price < 0:
                add_error(
                    "unit_price",
                    "Unit price must be provided and cannot be negative.",
                )

        def validate_adjustment(data):
            reason = data.get("reason")
            if not reason:
                add_error("reason", "Reason is required for adjustments.")
            adjusted_quantity = data.get("adjusted_quantity")
            if adjusted_quantity is None or adjusted_quantity <= 0:
                add_error(
                    "adjusted_quantity",
                    "Adjusted quantity must be provided and greater than zero.",
                )
            direction = data.get("adjustment_direction")
            if direction not in (
                OperationalEvent.AdjustmentDirection.IN,
                OperationalEvent.AdjustmentDirection.OUT,
            ):
                add_error(
                    "adjustment_direction",
                    "Adjustment direction must be either IN (1) or OUT (-1).",
                )

        validators = {
            OperationalEvent.EventType.COLLECTION: validate_collection,
            OperationalEvent.EventType.TRANSFER: validate_transfer,
            OperationalEvent.EventType.SALE: validate_sale,
            OperationalEvent.EventType.ADJUSTMENT: validate_adjustment,
        }

        validator = validators.get(event_type)
        if validator:
            validator(attrs)

        if errors:
            raise serializers.ValidationError(errors)

        return attrs


class EventModelSerializer(EventBaseSerializer):
    """Serializer used when returning operational events."""

    license = LicenseSerializer(read_only=True)
    warehouse = WarehouseSerializer(read_only=True)
    item = ItemSerializer(read_only=True)
    supplier = SupplierSerializer(read_only=True)
    source_warehouse = WarehouseSerializer(read_only=True)
    target_warehouse = WarehouseSerializer(read_only=True)
    customer = CustomerSerializer(read_only=True)

    class Meta:
        model = OperationalEvent
        fields = (
            "id",
            "license",
            "warehouse",
            "item",
            "event_type",
            "event_timestamp",
            "supplier",
            "collected_quantity",
            "source_warehouse",
            "target_warehouse",
            "transferred_quantity",
            "customer",
            "sold_quantity",
            "unit_price",
            "reason",
            "adjusted_quantity",
            "adjustment_direction",
            "created_at",
        )
        read_only_fields = fields


def apply_inventory_impact(event: OperationalEvent) -> None:
    """Create inventory movement records depending on event type."""

    base_kwargs = {
        "event": event,
        "license": event.license,
        "item": event.item,
        "created_by": event.created_by,
    }

    event.refresh_from_db()

    def adjustment_handler(evt):
        adjustment = AdjustmentEvent.objects.get(pk=evt.pk)
        movement_type = (
            InventoryMovement.MovementType.IN
            if adjustment.adjustment_direction
            == OperationalEvent.AdjustmentDirection.IN
            else InventoryMovement.MovementType.OUT
        )
        return [
            {
                "warehouse": adjustment.warehouse,
                "movement_type": movement_type,
                "quantity": adjustment.adjusted_quantity,
            }
        ]

    def sale_handler(evt):
        sale = SaleEvent.objects.get(pk=evt.pk)
        return [
            {
                "warehouse": sale.warehouse,
                "movement_type": InventoryMovement.MovementType.OUT,
                "quantity": sale.sold_quantity,
            }
        ]

    def transfer_handler(evt):
        transfer = TransferEvent.objects.get(pk=evt.pk)
        return [
            {
                "movement_type": InventoryMovement.MovementType.OUT,
                "warehouse": transfer.source_warehouse,
                "quantity": transfer.transferred_quantity,
            },
            {
                "movement_type": InventoryMovement.MovementType.IN,
                "warehouse": transfer.target_warehouse,
                "quantity": transfer.transferred_quantity,
            },
        ]

    handlers = {
        OperationalEvent.EventType.COLLECTION: lambda evt: [
            {
                "warehouse": evt.warehouse,
                "movement_type": InventoryMovement.MovementType.IN,
                "quantity": evt.collected_quantity,
            }
        ],
        OperationalEvent.EventType.TRANSFER: transfer_handler,
        OperationalEvent.EventType.SALE: sale_handler,
        OperationalEvent.EventType.ADJUSTMENT: adjustment_handler,
    }

    events_data = handlers.get(event.event_type, lambda evt: [])(event)
    movements = [InventoryMovement(**data, **base_kwargs) for data in events_data]
    InventoryMovement.objects.bulk_create(movements)
