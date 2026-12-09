from django.urls import path

from . import api_views

urlpatterns = [
    path("profile/", api_views.api_my_profile, name="api_my_profile"),
    path(
        "profile/<str:username>/",
        api_views.api_user_profile,
        name="api_user_profile",
    ),
]
