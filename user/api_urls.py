from django.urls import path
from rest_framework.authtoken import views as authtoken_views

from . import api_views

urlpatterns = [
    path("auth/token/", authtoken_views.obtain_auth_token, name="api_token_auth"),
    path("auth/logout/", api_views.api_logout, name="api_logout"),
]
