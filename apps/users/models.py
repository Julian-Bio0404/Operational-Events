from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.common.models import BaseAbstractModel


class User(BaseAbstractModel, AbstractUser):
    """Extends Django's AbstractUser with UUID id and email login."""

    email = models.EmailField(
        unique=True,
        error_messages={
            "unique": "A user with that email already exists."
        },
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = (
        "username",
        "first_name",
        "last_name",
    )

    def __str__(self) -> str:
        return self.email
