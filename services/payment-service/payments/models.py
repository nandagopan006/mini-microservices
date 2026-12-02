import uuid

from django.db import models
from django.utils import timezone


class PaymentAttempt(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        SUCCEEDED = 'SUCCEEDED', 'Succeeded'
        FAILED = 'FAILED', 'Failed'
        UNKNOWN = 'UNKNOWN', 'Unknown'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_id = models.PositiveBigIntegerField()
    amount_paise = models.PositiveBigIntegerField()
    currency = models.CharField(max_length=3, default='INR')
    status = models.CharField(
        max_length=10,
        choices=Status,
        default=Status.PENDING,
    )
    idempotency_key = models.CharField(max_length=128, unique=True)
    request_fingerprint = models.CharField(max_length=128)
    provider_reference = models.CharField(max_length=128, blank=True, default='')
    failure_code = models.CharField(max_length=64, blank=True, default='')
    failure_reason = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'payment_attempts'
        indexes = [
            models.Index(fields=['order_id', 'status'], name='payments_order_status_idx'),
            models.Index(fields=['status', 'created_at'], name='payments_status_created_idx'),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount_paise__gt=0),
                name='payment_amount_positive',
            ),
        ]

    def __str__(self):
        return f'{self.order_id}: {self.amount_paise} {self.currency} ({self.status})'


class Refund(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        SUCCEEDED = 'SUCCEEDED', 'Succeeded'
        FAILED = 'FAILED', 'Failed'
        UNKNOWN = 'UNKNOWN', 'Unknown'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment_attempt = models.ForeignKey(
        PaymentAttempt,
        on_delete=models.PROTECT,
        related_name='refunds',
    )
    amount_paise = models.PositiveBigIntegerField()
    status = models.CharField(
        max_length=10,
        choices=Status,
        default=Status.PENDING,
    )
    reason = models.TextField(blank=True, default='')
    provider_reference = models.CharField(max_length=128, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'payment_refunds'
        indexes = [
            models.Index(fields=['payment_attempt', 'status'], name='refunds_payment_status_idx'),
            models.Index(fields=['status', 'created_at'], name='refunds_status_created_idx'),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount_paise__gt=0),
                name='refund_amount_positive',
            ),
        ]

    def __str__(self):
        return f'{self.payment_attempt_id}: {self.amount_paise} ({self.status})'


class PaymentOutboxEvent(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PUBLISHED = 'PUBLISHED', 'Published'
        FAILED = 'FAILED', 'Failed'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment_attempt_id = models.UUIDField()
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
        db_table = 'payment_outbox_events'
        indexes = [
            models.Index(fields=['status', 'created_at'], name='payment_outbox_status_idx'),
            models.Index(fields=['payment_attempt_id'], name='payment_outbox_attempt_idx'),
        ]

    def __str__(self):
        return f'{self.event_type} ({self.status})'


class PaymentInboxMessage(models.Model):
    id = models.BigAutoField(primary_key=True)
    event_id = models.UUIDField()
    event_type = models.CharField(max_length=100)
    processed_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payment_inbox_messages'
        constraints = [
            models.UniqueConstraint(fields=['event_id'], name='payment_inbox_event_unique'),
        ]
        indexes = [
            models.Index(fields=['event_type', 'created_at'], name='payment_inbox_type_idx'),
        ]

    def __str__(self):
        return f'{self.event_type} ({self.event_id})'
