from django.contrib import admin

from .models import Stock, StockReservation


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = (
        'product_id',
        'available_quantity',
        'reserved_quantity',
        'created_at',
        'updated_at',
    )
    search_fields = ('product_id',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(StockReservation)
class StockReservationAdmin(admin.ModelAdmin):
    list_display = (
        'order_id',
        'product_id',
        'quantity',
        'status',
        'created_at',
        'updated_at',
    )
    search_fields = ('order_id', 'product_id')
    list_filter = ('status',)
    readonly_fields = ('created_at', 'updated_at')
