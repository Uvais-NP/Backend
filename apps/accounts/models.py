from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('USER', 'Job Seeker'),
        ('HR', 'HR'),
    )
    role = models.CharField(max_length=5, choices=ROLE_CHOICES, default='USER')
    
    def __str__(self):
        return f"{self.username} ({self.role})"
