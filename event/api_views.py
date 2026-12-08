from django.db.models import Count
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Event
from .serializers import EventMapSerializer


@api_view(["GET"])
@permission_classes([AllowAny])
def event_list_api(request):
    events = (
        Event.objects.select_related("organizer")
        .annotate(attendee_count=Count("attendees"))
        .order_by("date", "time", "id")
    )
    serialized_events = EventMapSerializer(events, many=True).data
    return Response(
        {"count": len(serialized_events), "events": serialized_events},
    )
