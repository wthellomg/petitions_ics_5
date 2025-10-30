# petitions/models.py
from django.conf import settings
from django.db import models


class Petition(models.Model):
    STATUS_CHOICES = [
        ("open", "Open"),
        ("closed", "Closed"),
    ]
    title = models.CharField(max_length=150)
    text = models.TextField()
    status = models.CharField(max_length=6, choices=STATUS_CHOICES, default="open")
    created_at = models.DateTimeField(auto_now_add=True)
    signatures_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.title


class Signature(models.Model):
    petition = models.ForeignKey(Petition, on_delete=models.CASCADE, related_name='signatures')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    comment = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [('petition', 'user')]

    def __str__(self):
        return f"{self.full_name} → {self.petition_id}"
