from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Venue

class VenueAPITests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="venueowner", password="StrongPass123!")
        self.other = User.objects.create_user(username="otherowner", password="StrongPass123!")
        self.venue = Venue.objects.create(
            name="Test Hall", city="Ahmedabad", venue_type="HALL",
            capacity=100, price_per_day="25000.00", is_outdoor=False,
            owner=self.owner,
        )

    def test_anonymous_list_is_unauthorized(self):
        self.assertEqual(self.client.get("/api/v1/venues/").status_code, 401)

    def test_authenticated_list(self):
        self.client.force_authenticate(user=self.owner)
        self.assertEqual(self.client.get("/api/v1/venues/").status_code, 200)

    def test_capacity_validation(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.post("/api/v1/venues/", {
            "name": "Small Hall", "city": "Ahmedabad", "venue_type": "HALL",
            "capacity": 5, "price_per_day": "1000.00", "is_outdoor": False,
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_non_owner_cannot_update(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.patch(
            f"/api/v1/venues/{self.venue.pk}/", {"name": "Changed"}, format="json"
        )
        self.assertEqual(response.status_code, 403)

    def test_v2_has_price_per_guest(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get("/api/v2/venues/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("price_per_guest", response.data["results"][0])

    def test_v3_not_allowed(self):
        self.client.force_authenticate(user=self.owner)
        self.assertEqual(self.client.get("/api/v3/venues/").status_code, 404)
