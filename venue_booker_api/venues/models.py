from django.conf import settings
from django.db import models

class Venue(models.Model):
    class VenueType(models.TextChoices):
        HALL = "HALL", "Hall"
        LAWN = "LAWN", "Lawn"
        TERRACE = "TERRACE", "Terrace"

    name = models.CharField(max_length=150)
    city = models.CharField(max_length=100)
    venue_type = models.CharField(max_length=10, choices=VenueType.choices)
    capacity = models.PositiveIntegerField()
    price_per_day = models.DecimalField(max_digits=12, decimal_places=2)
    is_outdoor = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="owned_venues"
    )

    def __str__(self):
        return f"{self.name} - {self.city}"

class Enquiry(models.Model):
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name="enquiries")
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    event_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.venue.name}"
