from django.shortcuts import get_object_or_404, render

from .api_views import (
    add_comment_api,
    create_post_api,
    delete_comment_api,
    delete_post_api,
    edit_post_api,
    forum_post_comments,
    forum_post_detail,
    forum_posts_list_create,
    get_comments_api,
    get_posts_api,
    like_post_api,
    serialize_comment,
    serialize_post,
)
from .forms import CommentForm, ForumForm
from .models import Forum


def forum_main(request):
    form = ForumForm()
    return render(
        request,
        "pages/forum/forum_main.html",
        {
            "form": form,
        },
    )


def forum_detail(request, id):
    post = get_object_or_404(Forum, pk=id)
    can_manage = (
        request.user.is_authenticated
        and (request.user.username == post.author_username or request.user.is_superuser)
    )
    is_liked = request.user.is_authenticated and post.is_liked_by(request.user)
    comments = post.comments.all().order_by("created_at")
    comment_form = CommentForm()
    return render(
        request,
        "pages/forum/forum_detail.html",
        {
            "post": post,
            "can_manage": can_manage,
            "is_liked": is_liked,
            "comments": comments,
            "comment_form": comment_form,
        },
    )
