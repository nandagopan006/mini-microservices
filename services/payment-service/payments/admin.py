from django.contrib import admin

from .models import PaymentAttempt, PaymentInboxMessage, PaymentOutboxEvent, Refund


@admin.register(PaymentAttempt)
class PaymentAttemptAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'order_id',
        'amount_paise',
        'currency',
        'status',
        'idempotency_key',
        'created_at',
        'completed_at',
    )
    search_fields = ('id', 'order_id', 'idempotency_key', 'provider_reference')
    list_filter = ('status', 'currency')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'payment_attempt',
        'amount_paise',
        'status',
        'provider_reference',
        'created_at',
        'completed_at',
    )
    search_fields = ('id', 'payment_attempt__id', 'provider_reference')
    list_filter = ('status',)
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(PaymentOutboxEvent)
class PaymentOutboxEventAdmin(admin.ModelAdmin):
    list_display = ('id', 'payment_attempt_id', 'event_type', 'status', 'retry_count', 'created_at', 'published_at')
    search_fields = ('id', 'payment_attempt_id', 'event_type')
    list_filter = ('status', 'event_type')
    readonly_fields = ('id', 'created_at')


@admin.register(PaymentInboxMessage)
class PaymentInboxMessageAdmin(admin.ModelAdmin):
    list_display = ('event_id', 'event_type', 'processed_at', 'created_at')
    search_fields = ('event_id', 'event_type')
    list_filter = ('event_type',)
    readonly_fields = ('id', 'event_id', 'processed_at', 'created_at')
