from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    """
    Standard custom user model.
    Extends Django's AbstractUser, inheriting fields like username, email, password etc.
    This pattern allows for future customization if needed.
    """
    # You can add custom fields here in the future
    # For example:
    # date_of_birth = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.username
