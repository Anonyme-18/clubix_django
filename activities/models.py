from django.db import models
from django.conf import settings


class Event(models.Model):
    """An event organized by a club."""

    title = models.CharField(max_length=200, verbose_name="Titre")
    description = models.TextField(verbose_name="Description")
    club = models.ForeignKey(
        'clubs.Club', on_delete=models.CASCADE, related_name='events'
    )
    date = models.DateTimeField(verbose_name="Date et heure")
    location = models.CharField(max_length=200, verbose_name="Lieu")
    image = models.ImageField(upload_to='events/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Événement'
        verbose_name_plural = 'Événements'
        ordering = ['date']

    def __str__(self):
        return self.title

    @property
    def registration_count(self):
        return self.registrations.count()


class EventRegistration(models.Model):
    """Registration of a user for an event."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='event_registrations'
    )
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name='registrations'
    )
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Inscription'
        verbose_name_plural = 'Inscriptions'
        unique_together = ('user', 'event')

    def __str__(self):
        return f"{self.user} → {self.event}"
