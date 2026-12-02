import uuid

from django.db import models
from django.utils import timezone


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING_INVENTORY = 'PENDING_INVENTORY', 'Pending inventory'
        PAYMENT_PENDING = 'PAYMENT_PENDING', 'Payment pending'
        CONFIRMATION_PENDING = 'CONFIRMATION_PENDING', 'Confirmation pending'
        CANCELLATION_PENDING = 'CANCELLATION_PENDING', 'Cancellation pending'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'
        REJECTED = 'REJECTED', 'Rejected'

    order_number = models.CharField(max_length=32, unique=True)
    customer_id = models.PositiveBigIntegerField()
    status = models.CharField(
        max_length=24,
        choices=Status,
        default=Status.PENDING_INVENTORY,
    )
    total_amount_paise = models.PositiveBigIntegerField()
    currency = models.CharField(max_length=3, default='INR')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders'
        indexes = [
            models.Index(fields=['customer_id', 'status'], name='orders_customer_status_idx'),
            models.Index(fields=['status', 'created_at'], name='orders_status_created_idx'),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_amount_paise__gt=0),
                name='order_total_positive',
            ),
        ]

    def __str__(self):
        return f'{self.order_number} ({self.get_status_display()})'


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        related_name='items',
    )
    product_id = models.PositiveBigIntegerField()
    product_name = models.CharField(max_length=150)
    product_sku = models.CharField(max_length=50)
    unit_price_paise = models.PositiveBigIntegerField(default=0)
    quantity = models.PositiveIntegerField(default=1)
    line_total_paise = models.PositiveBigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'order_items'
        indexes = [
            models.Index(fields=['product_id'], name='order_items_product_idx'),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(unit_price_paise__gte=0),
                name='item_unit_price_nonnegative',
            ),
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0),
                name='item_quantity_positive',
            ),
            models.CheckConstraint(
                condition=models.Q(line_total_paise__gte=0),
                name='item_line_total_nonnegative',
            ),
        ]

    def __str__(self):
        return f'{self.order.order_number}: {self.product_name} x {self.quantity}'


class OrderSaga(models.Model):
    class Status(models.TextChoices):
        STARTED = 'STARTED', 'Started'
        IN_PROGRESS = 'IN_PROGRESS', 'In progress'
        COMPLETED = 'COMPLETED', 'Completed'
        COMPENSATING = 'COMPENSATING', 'Compensating'
        FAILED = 'FAILED', 'Failed'

    order = models.OneToOneField(
        Order,
        on_delete=models.PROTECT,
        related_name='saga',
    )
    current_step = models.CharField(max_length=64, default='')
    status = models.CharField(
        max_length=16,
        choices=Status,
        default=Status.STARTED,
    )
    failure_reason = models.TextField(blank=True, default='')
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'order_sagas'
        indexes = [
            models.Index(fields=['status', 'current_step'], name='sagas_status_step_idx'),
        ]

    def __str__(self):
        return f'{self.order.order_number}: {self.current_step or self.status}'


class OutboxEvent(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PUBLISHED = 'PUBLISHED', 'Published'
        FAILED = 'FAILED', 'Failed'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    aggregate_id = models.PositiveBigIntegerField()
    event_type = models.CharField(max_length=100)
    payload = models.JSONField(default=dict)
    status = models.CharField(
        max_length=10,
        choices=Status,
        default=Status.PENDING,
    )
    retry_count = models.PositiveIntegerField(default=0)
    next_retry_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'order_outbox_events'
        indexes = [
            models.Index(fields=['status', 'created_at'], name='outbox_status_created_idx'),
            models.Index(fields=['aggregate_id'], name='outbox_aggregate_idx'),
        ]

    def __str__(self):
        return f'{self.event_type} ({self.status})'


class InboxMessage(models.Model):
    id = models.BigAutoField(primary_key=True)
    event_id = models.UUIDField()
    event_type = models.CharField(max_length=100)
    processed_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'order_inbox_messages'
        constraints = [
            models.UniqueConstraint(fields=['event_id'], name='inbox_event_unique'),
        ]
        indexes = [
            models.Index(fields=['event_type', 'created_at'], name='inbox_type_created_idx'),
        ]

    def __str__(self):
        return f'{self.event_type} ({self.event_id})'
