from django.urls import path

from . import api_views

app_name = "event_api"

urlpatterns = [
    path("", api_views.event_list_api, name="event_list"),
    path(
        "<uuid:event_id>/registration/",
        api_views.event_registration_api,
        name="event_registration",
    ),
]
