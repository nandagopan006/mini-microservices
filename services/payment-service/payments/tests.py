import uuid

from django.db import IntegrityError
from django.test import TestCase

from .models import (
    PaymentAttempt,
    PaymentInboxMessage,
    PaymentOutboxEvent,
    Refund,
)


class PaymentAttemptTests(TestCase):
    def test_payment_attempt_creation_and_unknown_status(self):
        attempt = PaymentAttempt.objects.create(
            order_id=1001,
            amount_paise=125000,
            idempotency_key='pay-order-1001-v1',
            request_fingerprint='fingerprint-1001',
            status=PaymentAttempt.Status.UNKNOWN,
        )

        self.assertEqual(attempt.currency, 'INR')
        self.assertEqual(attempt.status, PaymentAttempt.Status.UNKNOWN)

    def test_idempotency_key_is_unique(self):
        PaymentAttempt.objects.create(
            order_id=1001,
            amount_paise=125000,
            idempotency_key='pay-order-1001-v1',
            request_fingerprint='fingerprint-1001',
        )

        with self.assertRaises(IntegrityError):
            PaymentAttempt.objects.create(
                order_id=1002,
                amount_paise=125000,
                idempotency_key='pay-order-1001-v1',
                request_fingerprint='fingerprint-1002',
            )

    def test_payment_amount_must_be_positive(self):
        with self.assertRaises(IntegrityError):
            PaymentAttempt.objects.create(
                order_id=1001,
                amount_paise=0,
                idempotency_key='pay-order-1001-v1',
                request_fingerprint='fingerprint-1001',
            )


class RefundTests(TestCase):
    def test_refund_creation_and_positive_amount(self):
        attempt = PaymentAttempt.objects.create(
            order_id=1001,
            amount_paise=125000,
            idempotency_key='pay-order-1001-v1',
            request_fingerprint='fingerprint-1001',
        )
        refund = Refund.objects.create(
            payment_attempt=attempt,
            amount_paise=50000,
            reason='Customer requested cancellation',
        )

        self.assertEqual(refund.status, Refund.Status.PENDING)
        self.assertEqual(refund.payment_attempt, attempt)

    def test_refund_amount_must_be_positive(self):
        attempt = PaymentAttempt.objects.create(
            order_id=1001,
            amount_paise=125000,
            idempotency_key='pay-order-1001-v1',
            request_fingerprint='fingerprint-1001',
        )

        with self.assertRaises(IntegrityError):
            Refund.objects.create(payment_attempt=attempt, amount_paise=0)


class PaymentEventTests(TestCase):
    def test_outbox_event_creation(self):
        attempt_id = uuid.uuid4()
        event = PaymentOutboxEvent.objects.create(
            payment_attempt_id=attempt_id,
            event_type='payment.succeeded',
            payload={'payment_attempt_id': str(attempt_id)},
        )

        self.assertEqual(event.status, PaymentOutboxEvent.Status.PENDING)

    def test_inbox_event_id_is_deduplicated(self):
        event_id = uuid.uuid4()
        PaymentInboxMessage.objects.create(
            event_id=event_id,
            event_type='order.confirmation_pending',
        )

        with self.assertRaises(IntegrityError):
            PaymentInboxMessage.objects.create(
                event_id=event_id,
                event_type='order.confirmation_pending',
            )
