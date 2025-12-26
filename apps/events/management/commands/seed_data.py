from django.contrib.auth import get_user_model
from django.core.management import BaseCommand, call_command

from apps.events.models import Customer, Item, License, Supplier, Warehouse


class Command(BaseCommand):
    help = "Flushes the database and seeds demo data for development."

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("Flushing database..."))
        call_command("flush", interactive=False)

        licenses = [License(name=f"License {idx}") for idx in range(1, 4)]
        License.objects.bulk_create(licenses)
        self.stdout.write(self.style.SUCCESS("Created 3 licenses."))

        warehouses = [Warehouse(name=f"Warehouse {idx}") for idx in range(1, 4)]
        Warehouse.objects.bulk_create(warehouses)
        self.stdout.write(self.style.SUCCESS("Created 3 warehouses."))

        customers = [
            Customer(name=f"Customer {idx}", email=f"customer{idx}@example.com")
            for idx in range(1, 4)
        ]
        Customer.objects.bulk_create(customers)
        self.stdout.write(self.style.SUCCESS("Created 3 customers."))

        suppliers = [
            Supplier(name=f"Supplier {idx}", email=f"supplier{idx}@example.com")
            for idx in range(1, 4)
        ]
        Supplier.objects.bulk_create(suppliers)
        self.stdout.write(self.style.SUCCESS("Created 3 suppliers."))

        items = [Item(sku=f"SKU-{idx}", name=f"Item {idx}") for idx in range(1, 4)]
        Item.objects.bulk_create(items)
        self.stdout.write(self.style.SUCCESS("Created 3 items."))

        users_data = [
            {
                "email": "admin@example.com",
                "username": "admin@example.com",
                "password": "AdminPass123",
                "first_name": "Admin",
                "last_name": "User",
                "is_staff": True,
                "is_superuser": True,
            },
            {
                "email": "operator@example.com",
                "username": "operator@example.com",
                "password": "OperatorPass123",
                "first_name": "Operator",
                "last_name": "User",
                "is_staff": True,
                "is_superuser": True,
            },
        ]

        User = get_user_model()
        for data in users_data:
            password = data.pop("password")
            user, created = User.objects.get_or_create(email=data["email"], defaults=data)
            if created:
                user.set_password(password)
                user.save()
        self.stdout.write(self.style.SUCCESS("Created demo admin and operator users."))

        self.stdout.write(self.style.SUCCESS("Demo data seeding completed."))
