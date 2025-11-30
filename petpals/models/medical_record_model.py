from django.db import models

from .user_model import User
from .pet_model import Pet
from .file_model import File


class MedicalRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    medical_record_name = models.CharField(max_length=100, blank=True, null=True)
    date = models.DateField(null=True)
    description = models.TextField(blank=True, null=True)
    doctor = models.CharField(max_length=100, blank=True, null=True)
    clinic = models.CharField(max_length=100, blank=True, null=True)


class MedicalRecordFiles(models.Model):
    med_record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE)
    file = models.ForeignKey(File, on_delete=models.CASCADE)
