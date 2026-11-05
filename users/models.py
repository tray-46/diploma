from django.contrib.auth.models import AbstractUser
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


# Create your models here.
class User(AbstractUser):
    """
    Represent site user

    Inherits from AbstractUser.
    Redefine username field to phone.

    Attributes:
        password: (CharField)
        first_name: (CharField)
        last_name: (CharField)
        username: (CharField)
        email: (CharField)
        phone: (PhoneNumberField) user's phone number (unique, required)
        is_superuser: (BooleanField)
        is_staff: (BooleanField)
        is_active: (BooleanField)
        date_joined: (DateTimeField)
        last_login: (DateTimeField)
    """
    phone = PhoneNumberField(unique=True, verbose_name="Номер телефона", help_text="Введите Ваш номер телефона")

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["username",]

    class Meta:
        """Meta options for User model"""

        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ["id"]

    def __str__(self):
        return str(self.phone)
