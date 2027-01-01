import threading
import time

from django.db.models.signals import post_save
from django.dispatch import Signal, receiver

from .models import AuditRecord, SignalRecord

# These custom signals demonstrate the ordinary synchronous send() path.
sync_signal = Signal()
thread_signal = Signal()


@receiver(sync_signal)
def slow_receiver(sender, **kwargs):
    """Sleeping is deliberate: send() must wait for this handler to finish."""
    time.sleep(0.3)
    print("[Receiver] Finished 0.3-second task")


@receiver(thread_signal)
def thread_receiver(sender, **kwargs):
    caller_thread = kwargs["caller_thread"]
    receiver_thread = threading.get_ident()
    print(f"[Receiver] Thread ID: {receiver_thread}")
    print(f"[Receiver] Same thread: {caller_thread == receiver_thread}")
    # Return a result that tests can assert without parsing printed text.
    return receiver_thread


@receiver(post_save, sender=SignalRecord)
def create_audit_record(sender, instance, created, **kwargs):
    if created:
        AuditRecord.objects.create(message=f"Saved: {instance.description}")
