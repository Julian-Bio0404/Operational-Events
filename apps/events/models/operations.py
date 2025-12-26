from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone

from apps.common.models import BaseAbstractModel


class OperationalEvent(BaseAbstractModel):
    """Records an operational activity that impacts inventory."""

    class EventType(models.TextChoices):
        """Types of operational events."""

        COLLECTION = "collection", "Collection"
        TRANSFER = "transfer", "Transfer"
        SALE = "sale", "Sale"
        ADJUSTMENT = "adjustment", "Adjustment"

    class AdjustmentDirection(models.IntegerChoices):
        """Direction of inventory adjustment."""

        IN = 1, "In"
        OUT = -1, "Out"

    license = models.ForeignKey(
        "events.License",
        on_delete=models.PROTECT,
        related_name="events",
    )

    warehouse = models.ForeignKey(
        "events.Warehouse",
        on_delete=models.PROTECT,
        related_name="events",
    )

    item = models.ForeignKey(
        "events.Item",
        on_delete=models.PROTECT,
        related_name="events",
    )

    event_type = models.CharField(
        max_length=20,
        choices=EventType.choices,
    )

    event_timestamp = models.DateTimeField(default=timezone.now)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="operational_events",
    )

    supplier = models.ForeignKey(
        "events.Supplier",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="events",
    )

    collected_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    source_warehouse = models.ForeignKey(
        "events.Warehouse",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="source_events",
    )

    target_warehouse = models.ForeignKey(
        "events.Warehouse",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="target_events",
    )

    transferred_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    customer = models.ForeignKey(
        "events.Customer",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="events",
    )

    sold_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    reason = models.CharField(
        max_length=255,
        blank=True,
        null=True,
    )

    adjusted_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
    )

    adjustment_direction = models.IntegerField(
        choices=AdjustmentDirection.choices,
        null=True,
        blank=True,
    )

    def __str__(self) -> str:
        return f"{self.get_event_type_display()} - {self.item.name}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if not self.reason:
            self.reason = None
        if is_new and not self.event_timestamp:
            self.event_timestamp = timezone.now()
        super().save(*args, **kwargs)
        if is_new:
            self.__class__.objects.filter(pk=self.pk).update(
                event_timestamp=self.created
            )
            self.event_timestamp = self.created

    class Meta:
        constraints = [
            models.CheckConstraint(
                name="ck_event_collection_required",
                condition=(
                    ~Q(event_type="collection")
                    | (
                        Q(supplier__isnull=False)
                        & Q(collected_quantity__isnull=False)
                        & Q(collected_quantity__gt=0)
                    )
                ),
            ),
            models.CheckConstraint(
                name="ck_event_collection_exclusive_fields_null",
                condition=(
                    ~Q(event_type="collection")
                    | (
                        Q(source_warehouse__isnull=True)
                        & Q(target_warehouse__isnull=True)
                        & Q(transferred_quantity__isnull=True)
                        & Q(customer__isnull=True)
                        & Q(sold_quantity__isnull=True)
                        & Q(unit_price__isnull=True)
                        & Q(reason__isnull=True)
                        & Q(adjusted_quantity__isnull=True)
                        & Q(adjustment_direction__isnull=True)
                    )
                ),
            ),
            models.CheckConstraint(
                name="ck_event_transfer_required",
                condition=(
                    ~Q(event_type="transfer")
                    | (
                        Q(source_warehouse__isnull=False)
                        & Q(target_warehouse__isnull=False)
                        & Q(transferred_quantity__isnull=False)
                        & Q(transferred_quantity__gt=0)
                    )
                ),
            ),
            models.CheckConstraint(
                name="ck_event_transfer_source_ne_target",
                condition=(
                    ~Q(event_type="transfer")
                    | ~Q(source_warehouse=F("target_warehouse"))
                ),
            ),
            models.CheckConstraint(
                name="ck_event_transfer_warehouse_matches_source",
                condition=(
                    ~Q(event_type="transfer")
                    | Q(warehouse=F("source_warehouse"))
                ),
            ),
            models.CheckConstraint(
                name="ck_event_transfer_exclusive_fields_null",
                condition=(
                    ~Q(event_type="transfer")
                    | (
                        Q(supplier__isnull=True)
                        & Q(collected_quantity__isnull=True)
                        & Q(customer__isnull=True)
                        & Q(sold_quantity__isnull=True)
                        & Q(unit_price__isnull=True)
                        & Q(reason__isnull=True)
                        & Q(adjusted_quantity__isnull=True)
                        & Q(adjustment_direction__isnull=True)
                    )
                ),
            ),
            models.CheckConstraint(
                name="ck_event_sale_required",
                condition=(
                    ~Q(event_type="sale")
                    | (
                        Q(customer__isnull=False)
                        & Q(sold_quantity__isnull=False)
                        & Q(sold_quantity__gt=0)
                        & Q(unit_price__isnull=False)
                        & Q(unit_price__gte=0)
                    )
                ),
            ),
            models.CheckConstraint(
                name="ck_event_sale_exclusive_fields_null",
                condition=(
                    ~Q(event_type="sale")
                    | (
                        Q(supplier__isnull=True)
                        & Q(collected_quantity__isnull=True)
                        & Q(source_warehouse__isnull=True)
                        & Q(target_warehouse__isnull=True)
                        & Q(transferred_quantity__isnull=True)
                        & Q(reason__isnull=True)
                        & Q(adjusted_quantity__isnull=True)
                        & Q(adjustment_direction__isnull=True)
                    )
                ),
            ),
            models.CheckConstraint(
                name="ck_event_adjustment_required",
                condition=(
                    ~Q(event_type="adjustment")
                    | (
                        Q(reason__isnull=False)
                        & ~Q(reason="")
                        & Q(adjusted_quantity__isnull=False)
                        & Q(adjusted_quantity__gt=0)
                        & Q(adjustment_direction__isnull=False)
                        & Q(adjustment_direction__in=[1, -1])
                    )
                ),
            ),
            models.CheckConstraint(
                name="ck_event_adjustment_exclusive_fields_null",
                condition=(
                    ~Q(event_type="adjustment")
                    | (
                        Q(supplier__isnull=True)
                        & Q(collected_quantity__isnull=True)
                        & Q(source_warehouse__isnull=True)
                        & Q(target_warehouse__isnull=True)
                        & Q(transferred_quantity__isnull=True)
                        & Q(customer__isnull=True)
                        & Q(sold_quantity__isnull=True)
                        & Q(unit_price__isnull=True)
                    )
                ),
            ),
        ]
        indexes = [
            models.Index(
                fields=["license", "-event_timestamp"],
                name="ix_evt_lic_ts",
            ),
            models.Index(
                fields=["license", "warehouse", "-event_timestamp"],
                name="ix_evt_lic_wh_ts",
            ),
            models.Index(
                fields=["license", "event_type", "-event_timestamp"],
                name="ix_evt_lic_type_ts",
            ),
            models.Index(
                fields=["license", "item", "-event_timestamp"],
                name="ix_evt_lic_item_ts",
            ),
        ]


class CollectionEventManager(models.Manager):
    """Manager that filters OperationalEvent to collection type."""

    def get_queryset(self):
        """Return only events tagged as collections."""
        return super().get_queryset().filter(
            event_type=OperationalEvent.EventType.COLLECTION
        )


class TransferEventManager(models.Manager):
    """Manager that filters OperationalEvent to transfer type."""

    def get_queryset(self):
        """Return only events tagged as transfers."""
        return super().get_queryset().filter(
            event_type=OperationalEvent.EventType.TRANSFER
        )


class SaleEventManager(models.Manager):
    """Manager that filters OperationalEvent to sale type."""

    def get_queryset(self):
        """Return only events tagged as sales."""
        return super().get_queryset().filter(
            event_type=OperationalEvent.EventType.SALE
        )


class AdjustmentEventManager(models.Manager):
    """Manager that filters OperationalEvent to adjustment type."""

    def get_queryset(self):
        """Return only events tagged as adjustments."""
        return super().get_queryset().filter(
            event_type=OperationalEvent.EventType.ADJUSTMENT
        )


class CollectionEvent(OperationalEvent):
    """Proxy model representing collection events."""

    objects = CollectionEventManager()

    class Meta:
        proxy = True
        verbose_name = "Collection event"
        verbose_name_plural = "Collection events"


class TransferEvent(OperationalEvent):
    """Proxy model representing transfer events."""

    objects = TransferEventManager()

    class Meta:
        proxy = True
        verbose_name = "Transfer event"
        verbose_name_plural = "Transfer events"


class SaleEvent(OperationalEvent):
    """Proxy model representing sale events."""

    objects = SaleEventManager()

    class Meta:
        proxy = True
        verbose_name = "Sale event"
        verbose_name_plural = "Sale events"


class AdjustmentEvent(OperationalEvent):
    """Proxy model representing adjustment events."""

    objects = AdjustmentEventManager()

    class Meta:
        proxy = True
        verbose_name = "Adjustment event"
        verbose_name_plural = "Adjustment events"


class InventoryMovement(BaseAbstractModel):
    """Tracks any inventory movement generated by an event."""

    class MovementType(models.TextChoices):
        """Types of inventory movements."""

        IN = "in", "Inbound"
        OUT = "out", "Outbound"
        NEUTRAL = "neutral", "Neutral"

    event = models.ForeignKey(
        "events.OperationalEvent",
        on_delete=models.CASCADE,
        related_name="inventory_movements",
    )

    license = models.ForeignKey(
        "events.License",
        on_delete=models.PROTECT,
        related_name="inventory_movements",
    )

    warehouse = models.ForeignKey(
        "events.Warehouse",
        on_delete=models.PROTECT,
        related_name="inventory_movements",
    )

    item = models.ForeignKey(
        "events.Item",
        on_delete=models.PROTECT,
        related_name="inventory_movements",
    )

    movement_type = models.CharField(
        max_length=10,
        choices=MovementType.choices,
    )

    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="inventory_movements",
    )

    def __str__(self) -> str:
        return f"{self.get_movement_type_display()} - {self.item.name}"

    class Meta:
        constraints = [
            models.CheckConstraint(
                name="ck_movement_quantity_by_type",
                condition=(
                    (Q(movement_type="neutral") & Q(quantity=0))
                    | (
                        Q(movement_type__in=["in", "out"])
                        & Q(quantity__gt=0)
                    )
                ),
            ),
        ]
        indexes = [
            models.Index(
                fields=["license", "warehouse", "item"],
                name="ix_mov_lwi"
            ),
        ]
