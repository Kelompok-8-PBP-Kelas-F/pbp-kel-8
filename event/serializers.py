from rest_framework import serializers

from .models import Event


class EventMapSerializer(serializers.ModelSerializer):
    attendee_count = serializers.IntegerField(read_only=True)
    registration_fee = serializers.FloatField()
    latitude = serializers.FloatField(allow_null=True)
    longitude = serializers.FloatField(allow_null=True)

    class Meta:
        model = Event
        fields = (
            "id",
            "name",
            "category",
            "date",
            "time",
            "end_time",
            "location",
            "registration_fee",
            "max_attendees",
            "attendee_count",
            "latitude",
            "longitude",
        )
