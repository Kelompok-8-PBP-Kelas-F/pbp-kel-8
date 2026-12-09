from django.db import transaction
from django.db.models import BooleanField, Count, Exists, OuterRef, Value
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import Event
from .serializers import EventCreateSerializer, EventMapSerializer


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticatedOrReadOnly])
def event_list_api(request):
    if request.method == "POST":
        serializer = EventCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        event = serializer.save(organizer=request.user)
        event.attendee_count = 0
        event.is_attending = False
        return Response(
            EventMapSerializer(event, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )

    events = Event.objects.select_related("organizer").annotate(
        attendee_count=Count("attendees"),
    )
    if request.user.is_authenticated:
        events = events.annotate(
            is_attending=Exists(
                Event.attendees.through.objects.filter(
                    event_id=OuterRef("pk"),
                    user_id=request.user.pk,
                )
            )
        )
    else:
        events = events.annotate(
            is_attending=Value(False, output_field=BooleanField()),
        )
    events = events.order_by("date", "time", "id")
    serialized_events = EventMapSerializer(
        events,
        many=True,
        context={"request": request},
    ).data
    return Response(
        {"count": len(serialized_events), "events": serialized_events},
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def event_registration_api(request, event_id):
    action = request.data.get("action", "join")
    if not isinstance(action, str) or action not in {"join", "leave"}:
        return Response(
            {"error": "Permintaan pendaftaran tidak valid."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    with transaction.atomic():
        event = Event.objects.select_for_update().filter(pk=event_id).first()
        if event is None:
            return Response(
                {"error": "Event tidak ditemukan."},
                status=status.HTTP_404_NOT_FOUND,
            )

        already_attending = event.attendees.filter(pk=request.user.pk).exists()
        attendee_count = event.attendees.count()
        is_full = (
            event.max_attendees is not None
            and attendee_count >= event.max_attendees
            and not already_attending
        )

        if action == "join":
            if already_attending:
                message = "Kamu sudah terdaftar pada event ini."
            elif is_full:
                return Response(
                    {
                        "error": "Maaf, kuota event ini sudah penuh.",
                        "attendee_count": attendee_count,
                        "is_attending": False,
                        "is_full": True,
                    },
                    status=status.HTTP_409_CONFLICT,
                )
            else:
                event.attendees.add(request.user)
                attendee_count += 1
                already_attending = True
                message = "Kamu berhasil terdaftar pada event ini."
        elif already_attending:
            event.attendees.remove(request.user)
            attendee_count -= 1
            already_attending = False
            message = "Pendaftaran event berhasil dibatalkan."
        else:
            message = "Kamu belum terdaftar pada event ini."

    return Response(
        {
            "message": message,
            "is_attending": already_attending,
            "attendee_count": attendee_count,
            "is_full": (
                event.max_attendees is not None
                and attendee_count >= event.max_attendees
                and not already_attending
            ),
        },
        status=status.HTTP_200_OK,
    )
