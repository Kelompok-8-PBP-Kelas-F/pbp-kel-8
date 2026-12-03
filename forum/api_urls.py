from django.urls import path

from . import api_views

app_name = "forum_api"

urlpatterns = [
    path("posts/", api_views.forum_posts_list_create, name="post_list_create"),
    path("posts/<uuid:id>/", api_views.forum_post_detail, name="post_detail"),
    path("posts/<uuid:id>/like/", api_views.like_post_api, name="post_like"),
    path("posts/<uuid:id>/comments/", api_views.forum_post_comments, name="post_comments"),
    path("comments/<uuid:comment_id>/", api_views.delete_comment_api, name="comment_delete"),
]
