from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
import re


class Roles(models.Model):
    title = models.CharField(max_length=50)
    name = models.CharField(max_length=50)


class User(AbstractUser):
    username = None
    last_login = None
    # is_active = None
    is_staff = None
    is_superuser = None
    date_joined = None

    first_name = models.CharField(max_length=50)
    middle_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50)
    phone = models.CharField(max_length=15, blank=True)
    role = models.ForeignKey(Roles, on_delete=models.PROTECT)
    email = models.EmailField(unique=True)
    tg_user_id = models.CharField(max_length=50, blank=True)
    tg_username = models.CharField(max_length=50, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    def clean(self):
        super().clean()

        if not re.match(
            r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", self.email
        ):
            raise ValidationError(
                {"email": _(f"{self.email}  is invalid email address")}
            )

        if self.phone and not re.match(r"^\+?\d{10,15}$", self.phone):
            raise ValidationError({"phone": _(f"{self.phone} is invalid phone number")})

        for field in ["first_name", "last_name"]:
            value = getattr(self, field, "")
            if not re.match(r"^[A-Za-zА-Яа-яЁё\s-]+$", value):
                raise ValidationError(
                    {field: _(f"{value} should contain only letters")}
                )

        if self.middle_name and not re.match(
            r"^[A-Za-zА-Яа-яЁё\s-]+$", self.middle_name
        ):
            raise ValidationError(
                {"middle_name": _(f"{self.middle_name} should contain only letters")}
            )

        if not re.match(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$", self.password):
            raise ValidationError(
                {
                    "password": _(
                        f"{self.password} must be at least 8 characters long and include at least one uppercase letter, one lowercase letter, and one number"
                    )
                }
            )
