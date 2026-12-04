from django.urls import path

from . import api_views

app_name = "news_api"

urlpatterns = [
    path("", api_views.news_list_api, name="news_list"),
]
