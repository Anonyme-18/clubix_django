from django.conf import settings
from django.db import models


class ClubCategory(models.Model):
    """Category for clubs (Sport, Tech, Culture, etc.)."""

    name = models.CharField(max_length=50, verbose_name="Nom")
    icon = models.CharField(max_length=50, default='🎯', verbose_name="Icone")
    color = models.CharField(max_length=7, default='#6C63FF', verbose_name="Couleur")

    class Meta:
        verbose_name = 'Categorie'
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Club(models.Model):
    """A school club."""

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'En attente'),
        (STATUS_APPROVED, 'Approuve'),
        (STATUS_REJECTED, 'Rejete'),
    ]

    name = models.CharField(max_length=100, verbose_name="Nom du club")
    description = models.TextField(verbose_name="Description")
    category = models.ForeignKey(
        ClubCategory, on_delete=models.SET_NULL, null=True, related_name='clubs'
    )
    image = models.ImageField(upload_to='clubs/', blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_APPROVED)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_clubs',
        verbose_name='Demandeur',
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_clubs',
        verbose_name='Valide par',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Club'
        verbose_name_plural = 'Clubs'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    @property
    def member_count(self):
        return self.memberships.count()


class Membership(models.Model):
    """Membership linking users to clubs."""

    ROLE_CHOICES = [
        ('member', 'Membre'),
        ('president', 'President'),
        ('secretary', 'Secretaire'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='memberships'
    )
    club = models.ForeignKey(
        Club, on_delete=models.CASCADE, related_name='memberships'
    )
    role = models.CharField(max_length=15, choices=ROLE_CHOICES, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Adhesion'
        verbose_name_plural = 'Adhesions'
        unique_together = ('user', 'club')

    def __str__(self):
        return f"{self.user} - {self.club} ({self.get_role_display()})"
