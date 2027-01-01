from django.db import models


class SignalRecord(models.Model):
    """A record created by the Q3 post_save receiver."""

    description = models.CharField(max_length=100)

    def __str__(self):
        return self.description


class AuditRecord(models.Model):
    """If the outer transaction rolls back, this receiver-created row does too."""

    message = models.CharField(max_length=100)
