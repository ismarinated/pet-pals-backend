from django.db import models

from .user_model import User


class Genders(models.Model):
    title = models.CharField(max_length=50)
    name = models.CharField(max_length=50)


class Pet(models.Model):
    name = models.CharField(max_length=50)
    species = models.CharField(max_length=50)
    breed = models.CharField(max_length=100, blank=True)
    gender = models.ForeignKey(Genders, on_delete=models.PROTECT)
    birth_date = models.DateField(null=True, blank=True)
    chip_number = models.IntegerField(null=True, blank=True)
    mark_number = models.CharField(max_length=50, blank=True)
    is_sterilized = models.BooleanField(null=True, blank=True)
    weight = models.FloatField(null=True, blank=True)


class PetOwners(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
