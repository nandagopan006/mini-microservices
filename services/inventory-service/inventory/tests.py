from django.db import IntegrityError
from django.test import TestCase

from .models import Stock, StockReservation


class StockTests(TestCase):
    def test_stock_creation(self):
        stock = Stock.objects.create(
            product_id=1001,
            available_quantity=25,
            reserved_quantity=5,
        )

        self.assertEqual(stock.product_id, 1001)
        self.assertEqual(str(stock), 'Product 1001: 25 available')

    def test_product_id_is_unique(self):
        Stock.objects.create(product_id=1001)

        with self.assertRaises(IntegrityError):
            Stock.objects.create(product_id=1001)

    def test_quantities_cannot_be_negative(self):
        with self.assertRaises(IntegrityError):
            Stock.objects.create(product_id=1001, available_quantity=-1)

        with self.assertRaises(IntegrityError):
            Stock.objects.create(product_id=1002, reserved_quantity=-1)


class StockReservationTests(TestCase):
    def test_reservation_creation_and_status(self):
        reservation = StockReservation.objects.create(
            order_id=2001,
            product_id=1001,
            quantity=3,
            status=StockReservation.Status.RESERVED,
        )

        self.assertEqual(reservation.status, StockReservation.Status.RESERVED)
        self.assertEqual(reservation.get_status_display(), 'Reserved')

    def test_quantity_must_be_positive(self):
        with self.assertRaises(IntegrityError):
            StockReservation.objects.create(
                order_id=2001,
                product_id=1001,
                quantity=0,
            )

    def test_order_product_combination_is_unique(self):
        StockReservation.objects.create(
            order_id=2001,
            product_id=1001,
            quantity=3,
        )

        with self.assertRaises(IntegrityError):
            StockReservation.objects.create(
                order_id=2001,
                product_id=1001,
                quantity=2,
            )
