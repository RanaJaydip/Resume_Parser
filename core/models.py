from django.db import models


class Resume(models.Model):
    title = models.CharField(max_length=255, blank=True)
    raw_text = models.TextField()
    parsed_data = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.title or f"Resume #{self.pk}"
