import uuid

from django.db import IntegrityError
from django.test import TestCase

from .models import InboxMessage, Order, OrderItem, OrderSaga, OutboxEvent


class OrderModelTests(TestCase):
    def test_order_creation_uses_inr_and_pending_inventory_by_default(self):
        order = Order.objects.create(
            order_number='ORD-1001',
            customer_id=501,
            total_amount_paise=150000,
        )

        self.assertEqual(order.currency, 'INR')
        self.assertEqual(order.status, Order.Status.PENDING_INVENTORY)
        self.assertEqual(str(order), 'ORD-1001 (Pending inventory)')

    def test_order_number_is_unique(self):
        Order.objects.create(
            order_number='ORD-1001',
            customer_id=501,
            total_amount_paise=150000,
        )

        with self.assertRaises(IntegrityError):
            Order.objects.create(
                order_number='ORD-1001',
                customer_id=502,
                total_amount_paise=200000,
            )

    def test_total_amount_must_be_positive(self):
        with self.assertRaises(IntegrityError):
            Order.objects.create(
                order_number='ORD-1001',
                customer_id=501,
                total_amount_paise=0,
            )

    def test_order_item_creation_and_relationship(self):
        order = Order.objects.create(
            order_number='ORD-1001',
            customer_id=501,
            total_amount_paise=150000,
        )
        item = OrderItem.objects.create(
            order=order,
            product_id=9001,
            product_name='Keyboard',
            product_sku='KB-001',
            unit_price_paise=250000,
            quantity=2,
            line_total_paise=500000,
        )

        self.assertEqual(list(order.items.all()), [item])
        self.assertEqual(str(item), 'ORD-1001: Keyboard x 2')

    def test_order_item_quantity_must_be_positive(self):
        order = Order.objects.create(
            order_number='ORD-1001',
            customer_id=501,
            total_amount_paise=150000,
        )

        with self.assertRaises(IntegrityError):
            OrderItem.objects.create(
                order=order,
                product_id=9001,
                product_name='Keyboard',
                product_sku='KB-001',
                quantity=0,
            )


class OrderWorkflowRecordTests(TestCase):
    def test_saga_and_outbox_event_creation(self):
        order = Order.objects.create(
            order_number='ORD-1001',
            customer_id=501,
            total_amount_paise=150000,
        )
        saga = OrderSaga.objects.create(order=order, current_step='reserve_inventory')
        event = OutboxEvent.objects.create(
            aggregate_id=order.pk,
            event_type='order.created',
            payload={'order_id': order.pk},
        )

        self.assertEqual(saga.status, OrderSaga.Status.STARTED)
        self.assertEqual(event.status, OutboxEvent.Status.PENDING)

    def test_outbox_event_ids_are_unique(self):
        event_id = uuid.uuid4()
        OutboxEvent.objects.create(
            id=event_id,
            aggregate_id=1,
            event_type='order.created',
        )

        with self.assertRaises(IntegrityError):
            OutboxEvent.objects.create(
                id=event_id,
                aggregate_id=2,
                event_type='order.updated',
            )

    def test_inbox_event_id_is_deduplicated(self):
        event_id = uuid.uuid4()
        InboxMessage.objects.create(event_id=event_id, event_type='payment.succeeded')

        with self.assertRaises(IntegrityError):
            InboxMessage.objects.create(event_id=event_id, event_type='payment.succeeded')
