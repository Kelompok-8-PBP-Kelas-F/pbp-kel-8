from django.urls import reverse
from django.utils.html import escape
from rest_framework import serializers

from .models import Comment, Forum


def _escape_if_html(value):
    if value and ("<" in value or ">" in value):
        return escape(value)
    return value


class ForumSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    detail_url = serializers.SerializerMethodField()
    author_username = serializers.CharField(read_only=True)
    title = serializers.CharField(max_length=200)
    content = serializers.CharField()
    category = serializers.ChoiceField(
        choices=Forum.CATEGORY_CHOICES,
        default="DISCUSSION",
    )
    category_code = serializers.CharField(source="category", read_only=True)
    image_url = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    image_caption = serializers.CharField(
        max_length=200,
        required=False,
        allow_blank=True,
        allow_null=True,
    )
    image_count = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    total_likes = serializers.IntegerField(read_only=True)
    total_comments = serializers.IntegerField(read_only=True)
    is_liked = serializers.SerializerMethodField()

    class Meta:
        model = Forum
        fields = [
            "id",
            "detail_url",
            "author_username",
            "title",
            "content",
            "category",
            "category_code",
            "image_url",
            "image_caption",
            "image_count",
            "created_at",
            "updated_at",
            "total_likes",
            "total_comments",
            "is_liked",
        ]

    def get_detail_url(self, obj):
        return reverse("forum:forum_detail", kwargs={"id": obj.id})

    def get_is_liked(self, obj):
        if "is_liked" in self.context:
            return bool(self.context["is_liked"])
        liked_post_ids = self.context.get("liked_post_ids")
        if liked_post_ids is not None:
            return obj.id in liked_post_ids
        request = self.context.get("request")
        if request and request.user and request.user.is_authenticated:
            return obj.is_liked_by(request.user)
        return False

    def validate_title(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("This field may not be blank.")
        return _escape_if_html(cleaned)

    def validate_content(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("This field may not be blank.")
        return _escape_if_html(cleaned)

    def validate_image_caption(self, value):
        if value is None:
            return value
        cleaned = value.strip()
        return _escape_if_html(cleaned) if cleaned else ""

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["id"] = str(instance.id)
        data["category"] = instance.get_category_display()
        data["created_at"] = instance.created_at.isoformat()
        data["updated_at"] = instance.updated_at.isoformat()
        return data


class CommentSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    forum_id = serializers.SerializerMethodField()
    author_username = serializers.CharField(read_only=True)
    content = serializers.CharField(
        trim_whitespace=True,
        error_messages={
            "blank": "Komentar tidak boleh kosong.",
            "required": "Komentar tidak boleh kosong.",
        },
    )
    created_at = serializers.DateTimeField(read_only=True)
    created_at_formatted = serializers.SerializerMethodField()
    is_post_author = serializers.SerializerMethodField()
    can_delete = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            "id",
            "forum_id",
            "author_username",
            "content",
            "created_at",
            "created_at_formatted",
            "is_post_author",
            "can_delete",
        ]

    def get_forum_id(self, obj):
        return str(obj.forum_id)

    def get_created_at_formatted(self, obj):
        return obj.created_at.strftime("%d %b %Y, %H:%M")

    def get_is_post_author(self, obj):
        return obj.author_username == obj.forum.author_username

    def get_can_delete(self, obj):
        user = self.context.get("current_user")
        if user is None:
            request = self.context.get("request")
            user = request.user if request else None
        if user and user.is_authenticated:
            return (
                user.username == obj.author_username
                or user.username == obj.forum.author_username
                or user.is_superuser
            )
        return False

    def validate_content(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Komentar tidak boleh kosong.")
        if len(cleaned) > 2000:
            raise serializers.ValidationError("Komentar maksimal 2.000 karakter.")
        return _escape_if_html(cleaned)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["id"] = str(instance.id)
        data["created_at"] = instance.created_at.isoformat()
        return data
