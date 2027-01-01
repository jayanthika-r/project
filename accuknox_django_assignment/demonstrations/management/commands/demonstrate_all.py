import threading
import time

from django.core.management.base import BaseCommand
from django.db import transaction

from demonstrations.models import AuditRecord, SignalRecord
from demonstrations.rectangle import Rectangle
from demonstrations.signals import sync_signal, thread_signal


class DemoRollback(Exception):
    """Raised intentionally to demonstrate transaction rollback."""


class Command(BaseCommand):
    help = "Run all three Django Signals demonstrations and the Rectangle example"

    def handle(self, *args, **options):
        self.stdout.write("\nQUESTION 1: Are Django signals synchronous by default?")
        start = time.perf_counter()
        self.stdout.write("[Caller] Before send()")
        sync_signal.send(sender=self.__class__)
        elapsed = time.perf_counter() - start
        self.stdout.write(f"[Caller] After send(); elapsed={elapsed:.3f}s")
        self.stdout.write("Conclusion: send() blocks until this synchronous receiver finishes.")

        self.stdout.write("\nQUESTION 2: Are signal receivers in the caller's thread?")
        caller_thread = threading.get_ident()
        self.stdout.write(f"[Caller] Thread ID: {caller_thread}")
        responses = thread_signal.send(sender=self.__class__, caller_thread=caller_thread)
        same_thread = all(value == caller_thread for _, value in responses)
        self.stdout.write(f"Conclusion: Same thread for sync send()/sync receiver: {same_thread}")

        self.stdout.write("\nQUESTION 3: Do receivers participate in the caller's transaction?")
        before_records = SignalRecord.objects.count()
        before_audits = AuditRecord.objects.count()
        try:
            with transaction.atomic():
                SignalRecord.objects.create(description="Rollback demonstration")
                self.stdout.write(
                    f"[Inside atomic] in_atomic_block={transaction.get_connection().in_atomic_block}"
                )
                self.stdout.write(
                    f"[Inside atomic] audit rows now={AuditRecord.objects.count()}"
                )
                raise DemoRollback("Roll back both rows")
        except DemoRollback:
            self.stdout.write("[Caller] Intentional rollback completed")
        after_records = SignalRecord.objects.count()
        after_audits = AuditRecord.objects.count()
        self.stdout.write(f"SignalRecord rows before/after: {before_records}/{after_records}")
        self.stdout.write(f"AuditRecord rows before/after: {before_audits}/{after_audits}")
        assert (before_records, before_audits) == (after_records, after_audits)
        self.stdout.write("Conclusion: The receiver's database write was rolled back too.")
        self.stdout.write("Note: Outside atomic(), Django normally uses autocommit.")

        self.stdout.write("\nRECTANGLE CLASS")
        rectangle = Rectangle(10, 5)
        for item in rectangle:
            self.stdout.write(str(item))
