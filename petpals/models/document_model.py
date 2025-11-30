from django.db import models

from .pet_model import Pet
from .file_model import File


class Documents(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    document_name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)


class DocumentsFiles(models.Model):
    document = models.ForeignKey(Documents, on_delete=models.CASCADE)
    file = models.ForeignKey(File, on_delete=models.CASCADE)
