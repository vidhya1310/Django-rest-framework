from django.core.management.base import BaseCommand
from venues.models import Venue

SAMPLE_VENUES = [
    ("Royal Orchid Banquet", "Ahmedabad", "HALL", 300, "45000.00", False),
    ("Green Valley Lawn", "Ahmedabad", "LAWN", 500, "60000.00", True),
    ("Skyline Terrace", "Ahmedabad", "TERRACE", 120, "25000.00", True),
    ("Lakeview Celebration Hall", "Udaipur", "HALL", 250, "50000.00", False),
    ("Aravali Garden", "Jaipur", "LAWN", 600, "70000.00", True),
    ("Pearl Convention Centre", "Surat", "HALL", 400, "55000.00", False),
    ("Sunset Rooftop", "Mumbai", "TERRACE", 150, "80000.00", True),
    ("Marigold Party Lawn", "Pune", "LAWN", 350, "42000.00", True),
    ("Heritage Banquet", "Jaipur", "HALL", 280, "48000.00", False),
    ("Riverfront Terrace", "Surat", "TERRACE", 100, "22000.00", True),
    ("Palm Grove Lawn", "Mumbai", "LAWN", 700, "95000.00", True),
    ("Celebration Square", "Pune", "HALL", 320, "52000.00", False),
    ("Royal Sapphire Hall", "Udaipur", "HALL", 450, "65000.00", False),
    ("Gardenia Open Air", "Ahmedabad", "LAWN", 800, "85000.00", True),
]

class Command(BaseCommand):
    help = "Create sample venues across Indian cities."
    def handle(self, *args, **options):
        count = 0
        for name, city, kind, capacity, price, outdoor in SAMPLE_VENUES:
            _, created = Venue.objects.get_or_create(
                name=name, city=city,
                defaults={
                    "venue_type": kind, "capacity": capacity,
                    "price_per_day": price, "is_outdoor": outdoor,
                }
            )
            count += int(created)
        self.stdout.write(self.style.SUCCESS(f"Seed complete: {count} new venues added."))
