from django.contrib import admin
from .models import Venue, Enquiry

@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "city", "venue_type", "capacity", "price_per_day", "is_outdoor", "owner")
    search_fields = ("name", "city")
    list_filter = ("city", "venue_type", "is_outdoor")

@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ("id", "venue", "name", "email", "phone", "event_date", "created_at")
    search_fields = ("name", "email", "phone", "venue__name")
    list_filter = ("event_date", "created_at")
