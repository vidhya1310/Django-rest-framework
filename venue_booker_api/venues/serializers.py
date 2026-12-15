from rest_framework import serializers
from .models import Venue

class VenueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venue
        fields = "__all__"
        read_only_fields = ("id", "created_at", "owner")

    def validate_capacity(self, value):
        if value < 10:
            raise serializers.ValidationError("Capacity must be at least 10.")
        return value

    def validate_price_per_day(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price per day must be above 0.")
        return value

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        if request and getattr(request, "version", None) == "v2":
            data["price_per_guest"] = round(float(instance.price_per_day) / instance.capacity, 2)
        return data

class EnquirySerializer(serializers.Serializer):
    venue_id = serializers.IntegerField()
    name = serializers.CharField(max_length=120)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)
    event_date = serializers.DateField()

    def validate_venue_id(self, value):
        from .models import Venue
        if not Venue.objects.filter(pk=value).exists():
            raise serializers.ValidationError("Venue with this id does not exist.")
        return value
