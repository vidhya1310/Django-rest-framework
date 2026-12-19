import requests
from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404
from rest_framework import filters, status
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from .models import Venue, Enquiry
from .serializers import VenueSerializer, EnquirySerializer
from .permissions import IsOwnerOrReadOnly
from .pagination import VenueCursorPagination, VenueLimitOffsetPagination

class VenueViewSet(ModelViewSet):
    queryset = Venue.objects.all().order_by("id")
    serializer_class = VenueSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "city"]
    ordering_fields = ["price_per_day", "capacity", "name"]
    pagination_class = VenueLimitOffsetPagination

    def get_permissions(self):
        if self.action == "destroy":
            return [IsAdminUser()]
        return [IsAuthenticated(), IsOwnerOrReadOnly()]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class VenueFeedViewSet(ReadOnlyModelViewSet):
    versioning_class = None
    queryset = Venue.objects.all().order_by("-created_at")
    serializer_class = VenueSerializer
    pagination_class = VenueCursorPagination

class CityListView(APIView):
    versioning_class = None
    permission_classes = [AllowAny]
    def get(self, request):
        cities = list(Venue.objects.order_by("city").values_list("city", flat=True).distinct())
        return Response({"cities": cities})

class VenueWeatherView(APIView):
    versioning_class = None
    def get(self, request, venue_id):
        venue = get_object_or_404(Venue, pk=venue_id)
        api_key = getattr(settings, "OPENWEATHER_API_KEY", "")
        if not api_key:
            return Response({"detail": "Weather service unavailable"}, status=503)
        try:
            response = requests.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"q": venue.city, "appid": api_key, "units": "metric"},
                timeout=5,
            )
            if response.status_code == 404:
                return Response({"detail": "City not found"}, status=404)
            if response.status_code != 200:
                return Response({"detail": "Weather service unavailable"}, status=503)
            data = response.json()
            condition = data.get("weather", [{}])[0].get("main", "Unknown")
            outdoor_bad_weather = condition in ["Rain", "Drizzle", "Thunderstorm"]
            return Response({
                "venue": venue.name,
                "city": venue.city,
                "temp_c": data.get("main", {}).get("temp"),
                "condition": condition,
                "outdoor_ok": not (venue.is_outdoor and outdoor_bad_weather),
            })
        except requests.exceptions.RequestException:
            return Response({"detail": "Weather service unavailable"}, status=503)

class GitHubUserView(APIView):
    versioning_class = None
    def get(self, request, username):
        try:
            response = requests.get(
                f"https://api.github.com/users/{username}", timeout=5,
                headers={"Accept": "application/vnd.github+json"}
            )
            if response.status_code == 404:
                return Response({"detail": "GitHub user not found"}, status=404)
            if response.status_code != 200:
                return Response({"detail": "GitHub service unavailable"}, status=503)
            data = response.json()
            return Response({
                "login": data.get("login"),
                "public_repos": data.get("public_repos"),
                "followers": data.get("followers"),
            })
        except requests.exceptions.RequestException:
            return Response({"detail": "GitHub service unavailable"}, status=503)

class VenuePriceHintView(APIView):
    versioning_class = None
    def get(self, request, venue_id):
        venue = get_object_or_404(Venue, pk=venue_id)
        try:
            response = requests.post(
                settings.FASTAPI_PRICE_URL,
                json={"capacity": venue.capacity, "is_outdoor": venue.is_outdoor},
                timeout=5,
            )
            if response.status_code != 200:
                return Response({"detail": "Price service unavailable"}, status=503)
            result = response.json()
            suggested = float(result["suggested_price"])
            current = float(venue.price_per_day)
            return Response({
                "venue": venue.name,
                "current_price": current,
                "suggestion": suggested,
                "difference": round(suggested - current, 2),
            })
        except (requests.exceptions.RequestException, ValueError, KeyError):
            return Response({"detail": "Price service unavailable"}, status=503)

class EnquiryCreateView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = EnquirySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        venue = Venue.objects.get(pk=data["venue_id"])
        enquiry = Enquiry.objects.create(
            venue=venue, name=data["name"], email=data["email"],
            phone=data["phone"], event_date=data["event_date"]
        )
        send_mail(
            subject=f"Venue enquiry received: {venue.name}",
            message=f"Hello {enquiry.name}, we received your enquiry for {venue.name} on {enquiry.event_date}.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[enquiry.email],
            fail_silently=False,
        )
        # SMS is optional; configure the destination as your own verified Twilio trial number.
        sid = settings.TWILIO_ACCOUNT_SID
        token = settings.TWILIO_AUTH_TOKEN
        sender = settings.TWILIO_FROM_NUMBER
        recipient = settings.TWILIO_TO_NUMBER
        if sid and token and sender and recipient:
            try:
                from twilio.rest import Client
                Client(sid, token).messages.create(
                    body=f"Venue enquiry received for {venue.name}.",
                    from_=sender, to=recipient
                )
            except Exception:
                pass
        return Response(
            {"success": True, "message": "Enquiry received"},
            status=status.HTTP_201_CREATED
        )


class APIRootView(APIView):
    versioning_class = None
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({
            "venues_v1": request.build_absolute_uri("/api/v1/venues/"),
            "venues_v2": request.build_absolute_uri("/api/v2/venues/"),
            "feed": request.build_absolute_uri("/api/feed/"),
            "cities": request.build_absolute_uri("/api/cities/"),
        })
