from django.db.models import Count
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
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
        return Response(
            EventMapSerializer(event, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )

    events = (
        Event.objects.select_related("organizer")
        .annotate(attendee_count=Count("attendees"))
        .order_by("date", "time", "id")
    )
    serialized_events = EventMapSerializer(events, many=True).data
    return Response(
        {"count": len(serialized_events), "events": serialized_events},
    )
