from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Service(models.Model):
    class Category(models.TextChoices):
        CAR = "car", "Car"
        RUG = "rug", "Rug"
        TRICYCLE = "tricycle", "Tricycle"
        MOTORCYCLE = "motorcycle", "Motorcycle"
        BUS = "bus", "Bus"

    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category", "name"]

    def __str__(self):
        return self.name


class WashRecord(models.Model):
    class PaymentStatus(models.TextChoices):
        PAID = "paid", "Paid"
        PENDING = "pending", "Unpaid"

    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="wash_records",
    )
    customer_name = models.CharField(max_length=120, blank=True)
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    payment_status = models.CharField(
        max_length=10,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PAID,
    )
    washed_at = models.DateTimeField(default=timezone.now)
    notes = models.CharField(max_length=500, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="wash_records",
    )

    class Meta:
        ordering = ["-washed_at", "-pk"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gte=1),
                name="wash_record_quantity_at_least_one",
            ),
            models.CheckConstraint(
                condition=models.Q(unit_price__gte=0),
                name="wash_record_price_nonnegative",
            ),
        ]

    def __str__(self):
        return f"{self.service.name} - {self.washed_at:%Y-%m-%d}"

    @property
    def total_price(self):
        return self.unit_price * self.quantity
