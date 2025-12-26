import uuid

from django.db import models


class BaseAbstractModel(models.Model):
    """Base class with UUID primary key and timestamps."""

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    created = models.DateTimeField(
        verbose_name="created at",
        auto_now_add=True,
    )

    updated = models.DateTimeField(
        verbose_name="updated at",
        auto_now=True,
    )

    class Meta:
        """Meta options for the abstract base."""

        abstract = True
        get_latest_by = "created"
        ordering = ("-created",)
