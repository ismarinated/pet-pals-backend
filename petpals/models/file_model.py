from uuid import uuid4
from django.db import models


class File(models.Model):
    name = models.CharField(max_length=100)
    uuid_text = models.UUIDField(default=uuid4, editable=True)
    upload_date = models.DateField()
    file_hash = models.CharField(max_length=64, blank=True, null=True)
