from django.contrib import admin

from .models import InboxMessage, Order, OrderItem, OrderSaga, OutboxEvent


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number',
        'customer_id',
        'status',
        'total_amount_paise',
        'currency',
        'created_at',
    )
    search_fields = ('order_number', 'customer_id')
    list_filter = ('status', 'currency')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        'order',
        'product_id',
        'product_name',
        'quantity',
        'line_total_paise',
        'created_at',
    )
    search_fields = ('order__order_number', 'product_name', 'product_sku', 'product_id')
    readonly_fields = ('created_at',)


@admin.register(OrderSaga)
class OrderSagaAdmin(admin.ModelAdmin):
    list_display = ('order', 'current_step', 'status', 'started_at', 'completed_at')
    search_fields = ('order__order_number', 'current_step')
    list_filter = ('status',)
    readonly_fields = ('started_at', 'created_at', 'updated_at')


@admin.register(OutboxEvent)
class OutboxEventAdmin(admin.ModelAdmin):
    list_display = ('id', 'aggregate_id', 'event_type', 'status', 'retry_count', 'created_at', 'published_at')
    search_fields = ('event_type', 'aggregate_id')
    list_filter = ('status', 'event_type')
    readonly_fields = ('id', 'created_at')


@admin.register(InboxMessage)
class InboxMessageAdmin(admin.ModelAdmin):
    list_display = ('event_id', 'event_type', 'processed_at', 'created_at')
    search_fields = ('event_id', 'event_type')
    list_filter = ('event_type',)
    readonly_fields = ('id', 'event_id', 'processed_at', 'created_at')
