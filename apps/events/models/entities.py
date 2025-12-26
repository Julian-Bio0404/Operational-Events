from django.db import models

from apps.common.models import BaseAbstractModel


class License(BaseAbstractModel):
    """Represents a license that owns warehouses and items."""

    name = models.CharField(max_length=255)

    status = models.CharField(max_length=50)

    def __str__(self) -> str:
        return self.name


class Warehouse(BaseAbstractModel):
    """Physical location that stores inventory under a license."""

    license = models.ForeignKey(
        "events.License",
        on_delete=models.PROTECT,
        related_name="warehouses",
    )

    name = models.CharField(max_length=255)

    def __str__(self) -> str:
        return f"{self.name} ({self.license.name})"


class Supplier(BaseAbstractModel):
    """Vendors providing goods for the organization."""

    name = models.CharField(max_length=255)

    email = models.EmailField(unique=True)

    def __str__(self) -> str:
        return self.name


class Item(BaseAbstractModel):
    """Products tracked in the warehouses."""

    sku = models.CharField(max_length=100, unique=True)

    name = models.CharField(max_length=255)

    def __str__(self) -> str:
        return f"{self.sku} - {self.name}"


class Customer(BaseAbstractModel):
    """Customers affected by operational events."""

    name = models.CharField(max_length=255)

    email = models.EmailField(unique=True)

    def __str__(self) -> str:
        return self.name
