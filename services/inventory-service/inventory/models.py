from django.db import models


class Stock(models.Model):
    product_id = models.PositiveBigIntegerField(unique=True)
    available_quantity = models.PositiveIntegerField(default=0)
    reserved_quantity = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory_stock'
        constraints = [
            models.CheckConstraint(
                condition=models.Q(available_quantity__gte=0),
                name='stock_available_nonnegative',
            ),
            models.CheckConstraint(
                condition=models.Q(reserved_quantity__gte=0),
                name='stock_reserved_nonnegative',
            ),
        ]

    def __str__(self):
        return f'Product {self.product_id}: {self.available_quantity} available'


class StockReservation(models.Model):
    class Status(models.TextChoices):
        RESERVED = 'RESERVED', 'Reserved'
        COMMITTED = 'COMMITTED', 'Committed'
        RELEASED = 'RELEASED', 'Released'

    order_id = models.PositiveBigIntegerField()
    product_id = models.PositiveBigIntegerField()
    quantity = models.PositiveIntegerField()
    status = models.CharField(
        max_length=10,
        choices=Status,
        default=Status.RESERVED,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory_stock_reservations'
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0),
                name='reservation_quantity_positive',
            ),
            models.UniqueConstraint(
                fields=['order_id', 'product_id'],
                name='reservation_order_product_unique',
            ),
        ]
        indexes = [
            models.Index(
                fields=['order_id', 'status'],
                name='reservation_order_status_idx',
            ),
            models.Index(
                fields=['product_id', 'status'],
                name='reservation_product_status_idx',
            ),
        ]

    def __str__(self):
        return (
            f'Order {self.order_id} / Product {self.product_id}: '
            f'{self.quantity} ({self.get_status_display()})'
        )
