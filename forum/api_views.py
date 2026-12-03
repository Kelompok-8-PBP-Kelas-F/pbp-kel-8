from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import Comment, Forum
from .serializers import CommentSerializer, ForumSerializer


def serialize_comment(comment, current_user=None):
    return CommentSerializer(comment, context={"current_user": current_user}).data


def serialize_post(post, is_liked=False):
    return ForumSerializer(post, context={"is_liked": is_liked}).data


def _get_filtered_posts_queryset(request):
    posts = Forum.objects.all()
    query = request.query_params.get("title") or request.query_params.get("q")
    if query:
        query = query.strip()
        clean_query = query.lstrip("@")
        if query.startswith("@"):
            posts = posts.filter(author_username__icontains=clean_query)
        else:
            posts = posts.filter(
                Q(title__icontains=query)
                | Q(category__icontains=query)
                | Q(author_username__icontains=clean_query)
            )

    sort = request.query_params.get("sort", "latest").lower().strip()
    if sort in ("trending", "popular"):
        return posts.order_by("-total_likes", "-created_at")
    return posts.order_by("-created_at")


def _get_liked_post_ids(user):
    if user and user.is_authenticated:
        return set(user.liked_forum_posts.values_list("id", flat=True))
    return set()


def _can_manage_post(user, post):
    return user.username == post.author_username or user.is_superuser


def _can_delete_comment(user, comment):
    return (
        user.username == comment.author_username
        or user.username == comment.forum.author_username
        or user.is_superuser
    )


def _extract_first_error_message(errors, field_name="content"):
    field_errors = errors.get(field_name)
    if isinstance(field_errors, list) and field_errors:
        return str(field_errors[0])
    for value in errors.values():
        if isinstance(value, list) and value:
            return str(value[0])
    return "Input tidak valid."


# ---------------------------------------------------------------------------
# RESTful v1 API endpoints (for Flutter & external clients)
# ---------------------------------------------------------------------------


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticatedOrReadOnly])
def forum_posts_list_create(request):
    if request.method == "GET":
        posts = _get_filtered_posts_queryset(request)
        liked_post_ids = _get_liked_post_ids(request.user)
        serializer = ForumSerializer(
            posts,
            many=True,
            context={"request": request, "liked_post_ids": liked_post_ids},
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = ForumSerializer(data=request.data, context={"request": request})
    if serializer.is_valid():
        post = serializer.save(author_username=request.user.username)
        response_serializer = ForumSerializer(
            post,
            context={"request": request, "is_liked": False},
        )
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticatedOrReadOnly])
def forum_post_detail(request, id):
    post = get_object_or_404(Forum, pk=id)

    if request.method == "GET":
        serializer = ForumSerializer(post, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not _can_manage_post(request.user, post):
        return Response(
            {
                "error": (
                    "Permission denied. Hanya pemilik post atau superuser yang dapat "
                    "mengelola post ini."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    if request.method == "DELETE":
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = ForumSerializer(
        post,
        data=request.data,
        partial=(request.method == "PATCH"),
        context={"request": request},
    )
    if serializer.is_valid():
        updated_post = serializer.save()
        response_serializer = ForumSerializer(
            updated_post,
            context={"request": request, "is_liked": updated_post.is_liked_by(request.user)},
        )
        return Response(response_serializer.data, status=status.HTTP_200_OK)
    return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticatedOrReadOnly])
def forum_post_comments(request, id):
    post = get_object_or_404(Forum, pk=id)

    if request.method == "GET":
        sort = request.query_params.get("sort", "newest").lower().strip()
        order = "created_at" if sort == "oldest" else "-created_at"
        comments = post.comments.all().order_by(order)
        serializer = CommentSerializer(
            comments,
            many=True,
            context={"request": request, "current_user": request.user},
        )
        return Response(
            {
                "comments": serializer.data,
                "total_comments": post.comments.count(),
            },
            status=status.HTTP_200_OK,
        )

    serializer = CommentSerializer(
        data=request.data,
        context={"request": request, "current_user": request.user},
    )
    if not serializer.is_valid():
        return Response(
            {
                "error": _extract_first_error_message(serializer.errors),
                "errors": serializer.errors,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    comment = serializer.save(
        forum=post,
        user=request.user,
        author_username=request.user.username,
    )
    post.total_comments = post.comments.count()
    post.save(update_fields=["total_comments"])

    return Response(
        {
            "message": "Komentar berhasil ditambahkan.",
            "comment": CommentSerializer(
                comment,
                context={"request": request, "current_user": request.user},
            ).data,
            "total_comments": post.total_comments,
        },
        status=status.HTTP_201_CREATED,
    )


# ---------------------------------------------------------------------------
# Existing /api/forum/... endpoints (migrated to DRF for web + mobile parity)
# ---------------------------------------------------------------------------


@api_view(["GET"])
@permission_classes([AllowAny])
def get_posts_api(request):
    posts = _get_filtered_posts_queryset(request)
    liked_post_ids = _get_liked_post_ids(request.user)
    serializer = ForumSerializer(
        posts,
        many=True,
        context={"request": request, "liked_post_ids": liked_post_ids},
    )
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_post_api(request):
    serializer = ForumSerializer(data=request.data, context={"request": request})
    if serializer.is_valid():
        post = serializer.save(author_username=request.user.username)
        return Response(
            {
                "message": "Post created successfully",
                "post": serialize_post(post, is_liked=False),
            },
            status=status.HTTP_201_CREATED,
        )
    return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["PUT", "PATCH"])
@permission_classes([IsAuthenticated])
def edit_post_api(request, id):
    post = get_object_or_404(Forum, pk=id)
    if not _can_manage_post(request.user, post):
        return Response(
            {
                "error": (
                    "Permission denied. Hanya pemilik post atau superuser yang dapat "
                    "mengedit post ini."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    serializer = ForumSerializer(
        post,
        data=request.data,
        partial=(request.method == "PATCH"),
        context={"request": request},
    )
    if serializer.is_valid():
        updated_post = serializer.save()
        return Response(
            {
                "message": "Post updated successfully",
                "post": serialize_post(
                    updated_post,
                    is_liked=updated_post.is_liked_by(request.user),
                ),
            },
            status=status.HTTP_200_OK,
        )
    return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_post_api(request, id):
    post = get_object_or_404(Forum, pk=id)
    if not _can_manage_post(request.user, post):
        return Response(
            {
                "error": (
                    "Permission denied. Hanya pemilik post atau superuser yang dapat "
                    "menghapus post ini."
                )
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    post.delete()
    return Response(
        {
            "message": "Post deleted successfully",
            "id": str(id),
        },
        status=status.HTTP_200_OK,
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def like_post_api(request, id):
    post = get_object_or_404(Forum, pk=id)
    if post.liked_by.filter(pk=request.user.pk).exists():
        post.liked_by.remove(request.user)
        liked = False
        message = "Post unliked successfully"
    else:
        post.liked_by.add(request.user)
        liked = True
        message = "Post liked successfully"

    post.total_likes = post.liked_by.count()
    post.save(update_fields=["total_likes"])

    return Response(
        {
            "message": message,
            "liked": liked,
            "total_likes": post.total_likes,
        },
        status=status.HTTP_200_OK,
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def add_comment_api(request, id):
    post = get_object_or_404(Forum, pk=id)
    serializer = CommentSerializer(
        data=request.data,
        context={"request": request, "current_user": request.user},
    )
    if not serializer.is_valid():
        return Response(
            {
                "error": _extract_first_error_message(serializer.errors),
                "errors": serializer.errors,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    comment = serializer.save(
        forum=post,
        user=request.user,
        author_username=request.user.username,
    )
    post.total_comments = post.comments.count()
    post.save(update_fields=["total_comments"])

    return Response(
        {
            "message": "Komentar berhasil ditambahkan.",
            "comment": serialize_comment(comment, request.user),
            "total_comments": post.total_comments,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def get_comments_api(request, id):
    post = get_object_or_404(Forum, pk=id)
    sort = request.query_params.get("sort", "newest").lower().strip()
    order = "created_at" if sort == "oldest" else "-created_at"
    comments = post.comments.all().order_by(order)

    serializer = CommentSerializer(
        comments,
        many=True,
        context={"request": request, "current_user": request.user},
    )
    return Response(
        {
            "comments": serializer.data,
            "total_comments": post.comments.count(),
        },
        status=status.HTTP_200_OK,
    )


@api_view(["DELETE", "POST"])
@permission_classes([IsAuthenticated])
def delete_comment_api(request, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id)
    post = comment.forum
    if not _can_delete_comment(request.user, comment):
        return Response(
            {"error": "Permission denied. Kamu tidak dapat menghapus komentar ini."},
            status=status.HTTP_403_FORBIDDEN,
        )

    comment.delete()
    post.total_comments = post.comments.count()
    post.save(update_fields=["total_comments"])

    return Response(
        {
            "message": "Komentar berhasil dihapus.",
            "comment_id": str(comment_id),
            "total_comments": post.total_comments,
        },
        status=status.HTTP_200_OK,
    )
