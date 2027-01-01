import threading
import time

from django.db import transaction
from django.test import TestCase

from .models import AuditRecord, SignalRecord
from .rectangle import Rectangle
from .signals import sync_signal, thread_signal


class DjangoSignalTests(TestCase):
    def test_q1_send_waits_for_receiver(self):
        start = time.perf_counter()
        responses = sync_signal.send(sender=self.__class__)
        elapsed = time.perf_counter() - start
        self.assertEqual(len(responses), 1)
        self.assertGreaterEqual(elapsed, 0.28)

    def test_q2_sync_receiver_uses_caller_thread(self):
        current_thread = threading.get_ident()
        responses = thread_signal.send(sender=self.__class__, caller_thread=current_thread)
        self.assertEqual(len(responses), 1)
        self.assertEqual(responses[0][1], current_thread)

    def test_q3_signal_db_insert_rolls_back_with_caller(self):
        initial_records = SignalRecord.objects.count()
        initial_audits = AuditRecord.objects.count()
        with self.assertRaises(ValueError):
            with transaction.atomic():
                SignalRecord.objects.create(description="test rollback")
                self.assertEqual(SignalRecord.objects.count(), initial_records + 1)
                self.assertEqual(AuditRecord.objects.count(), initial_audits + 1)
                raise ValueError("rollback")
        self.assertEqual(SignalRecord.objects.count(), initial_records)
        self.assertEqual(AuditRecord.objects.count(), initial_audits)


class RectangleTests(TestCase):
    def test_order_and_values(self):
        self.assertEqual(list(Rectangle(10, 5)), [{"length": 10}, {"width": 5}])

    def test_reusable_iteration(self):
        rectangle = Rectangle(4, 3)
        self.assertEqual(list(rectangle), list(rectangle))

    def test_rejects_non_integer_values(self):
        with self.assertRaises(TypeError):
            Rectangle("10", 5)
        with self.assertRaises(TypeError):
            Rectangle(10, 5.0)
