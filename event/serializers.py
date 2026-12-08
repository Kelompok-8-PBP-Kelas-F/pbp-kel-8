from rest_framework import serializers

from .models import Event


class EventMapSerializer(serializers.ModelSerializer):
    attendee_count = serializers.IntegerField(read_only=True)
    registration_fee = serializers.FloatField()
    latitude = serializers.FloatField(allow_null=True)
    longitude = serializers.FloatField(allow_null=True)
    organizer_name = serializers.CharField(source="organizer.username", read_only=True)
    description = serializers.CharField(source="desc", read_only=True)

    class Meta:
        model = Event
        fields = (
            "id",
            "name",
            "category",
            "organizer_name",
            "description",
            "rules",
            "preparation_notes",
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
