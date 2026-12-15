from django.contrib import admin
from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter, SimpleRouter
from venues.views import (
    VenueViewSet, VenueFeedViewSet, CityListView, VenueWeatherView, APIRootView,
    GitHubUserView, VenuePriceHintView, EnquiryCreateView,
)

venue_router = DefaultRouter()
venue_router.register("venues", VenueViewSet, basename="venue")

feed_router = SimpleRouter()
feed_router.register("feed", VenueFeedViewSet, basename="venue-feed")


urlpatterns = [
    path("admin/", admin.site.urls),

    # API Root
    path("api/", APIRootView.as_view(), name="api-root"),

    # Normal APIs - keep these before versioned URLs
    path("api/cities/", CityListView.as_view(), name="city-list"),
    path("api/feed/", include(feed_router.urls)),
    path("api/venue-weather/<int:venue_id>/", VenueWeatherView.as_view(), name="venue-weather"),
    path("api/github/<str:username>/", GitHubUserView.as_view(), name="github-user"),
    path("api/price-hint/<int:venue_id>/", VenuePriceHintView.as_view(), name="venue-price-hint"),
    path("api/token/", obtain_auth_token, name="api-token"),
    path("api/v1/enquiries/", EnquiryCreateView.as_view(), name="enquiry-create"),

    # Versioned Venue APIs - keep this after normal APIs
    path("api/<str:version>/", include(venue_router.urls)),

    path("api-auth/", include("rest_framework.urls")),
]
