from decimal import Decimal, InvalidOperation

import requests
from rest_framework import serializers

from .forms import _geocode_location
from .models import Event


class EventCreateSerializer(serializers.ModelSerializer):
    description = serializers.CharField(source="desc")
    cover_image = serializers.ImageField(required=False, allow_null=True)
    registration_fee = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0"),
        required=False,
        default=Decimal("0"),
    )
    max_attendees = serializers.IntegerField(
        min_value=1,
        required=False,
        allow_null=True,
    )
    end_time = serializers.TimeField(required=False, allow_null=True)

    class Meta:
        model = Event
        fields = (
            "name",
            "category",
            "description",
            "rules",
            "preparation_notes",
            "date",
            "time",
            "end_time",
            "location",
            "cover_image",
            "registration_fee",
            "max_attendees",
        )

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Nama event wajib diisi.")
        return value

    def validate_location(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Lokasi wajib diisi.")
        try:
            _, result = _geocode_location(value)
        except requests.RequestException as error:
            raise serializers.ValidationError(
                "Lokasi belum dapat diverifikasi. Periksa koneksi internet lalu coba lagi."
            ) from error
        except ValueError as error:
            raise serializers.ValidationError(
                "Layanan pencarian lokasi memberikan respons yang tidak valid."
            ) from error
        if not result:
            raise serializers.ValidationError(
                "Lokasi tidak ditemukan. Masukkan nama tempat dan kota atau alamat yang lebih lengkap."
            )
        try:
            latitude = Decimal(result["lat"])
            longitude = Decimal(result["lon"])
        except (KeyError, InvalidOperation, TypeError) as error:
            raise serializers.ValidationError(
                "Koordinat lokasi tidak valid. Coba masukkan alamat yang lebih spesifik."
            ) from error

        if (
            not latitude.is_finite()
            or not longitude.is_finite()
            or not -90 <= latitude <= 90
            or not -180 <= longitude <= 180
        ):
            raise serializers.ValidationError(
                "Koordinat lokasi berada di luar rentang yang valid."
            )
        self._coordinates = (latitude, longitude)
        return value

    def validate(self, attrs):
        start_time = attrs.get("time")
        end_time = attrs.get("end_time")
        if start_time is not None and end_time is not None and end_time <= start_time:
            raise serializers.ValidationError(
                {"end_time": "Waktu selesai harus setelah waktu mulai."}
            )
        return attrs

    def create(self, validated_data):
        latitude, longitude = self._coordinates
        return Event.objects.create(
            **validated_data,
            latitude=latitude,
            longitude=longitude,
        )


class EventMapSerializer(serializers.ModelSerializer):
    attendee_count = serializers.IntegerField(read_only=True)
    is_attending = serializers.BooleanField(read_only=True)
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
            "is_attending",
            "latitude",
            "longitude",
        )
