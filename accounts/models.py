from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model for Clubix."""

    ROLE_CHOICES = [
        ('member', 'Membre'),
        ('club_manager', 'Responsable de club'),
        ('school_admin', "Administration"),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    student_id = models.CharField(max_length=20, blank=True, verbose_name="Matricule")
    bio = models.TextField(blank=True, verbose_name="Biographie")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f"{self.get_full_name() or self.username}"

    @property
    def is_school_admin(self):
        return self.role == 'school_admin' or self.is_staff or self.is_superuser

    @property
    def is_club_manager(self):
        return self.role == 'club_manager'
