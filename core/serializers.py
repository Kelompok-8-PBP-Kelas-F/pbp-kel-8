from django.contrib.auth.models import User
from rest_framework import serializers

from marketplace.models import Item, Wishlist
from .models import UserProfile


class ProfileListingSerializer(serializers.ModelSerializer):
    condition_display = serializers.CharField(
        source="get_condition_display", read_only=True
    )
    category_name = serializers.SerializerMethodField()
    seller_username = serializers.CharField(
        source="seller.username", read_only=True
    )
    image_url = serializers.SerializerMethodField()
    wishlisted = serializers.SerializerMethodField()

    class Meta:
        model = Item
        fields = (
            "id",
            "title",
            "description",
            "price",
            "condition",
            "condition_display",
            "category",
            "category_name",
            "seller_username",
            "image_url",
            "is_available",
            "created_at",
            "wishlisted",
        )

    def get_category_name(self, obj):
        return obj.category.name if obj.category else ""

    def get_image_url(self, obj):
        if not obj.image:
            return None
        request = self.context.get("request")
        url = obj.image.url
        return request.build_absolute_uri(url) if request else url

    def get_wishlisted(self, obj):
        wishlisted_ids = self.context.get("wishlisted_ids")
        if wishlisted_ids is not None:
            return obj.id in wishlisted_ids
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return Wishlist.objects.filter(user=request.user, item=obj).exists()
        return False


class UserProfileSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="user.id", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.SerializerMethodField()
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    full_name = serializers.SerializerMethodField()
    date_joined = serializers.DateTimeField(
        source="user.date_joined", read_only=True
    )
    avatar_url = serializers.SerializerMethodField()
    is_owner = serializers.SerializerMethodField()
    listings_count = serializers.SerializerMethodField()
    listings = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "date_joined",
            "bio",
            "location",
            "phone",
            "line_id",
            "avatar_url",
            "is_owner",
            "listings_count",
            "listings",
        )

    def _is_owner(self, obj):
        request = self.context.get("request")
        return bool(
            request
            and request.user.is_authenticated
            and request.user.pk == obj.user_id
        )

    def get_email(self, obj):
        return obj.user.email if self._is_owner(obj) else ""

    def get_full_name(self, obj):
        return obj.user.get_full_name()

    def get_avatar_url(self, obj):
        if not obj.avatar:
            return None
        request = self.context.get("request")
        url = obj.avatar.url
        return request.build_absolute_uri(url) if request else url

    def get_is_owner(self, obj):
        return self._is_owner(obj)

    def _get_active_listings(self, obj):
        if not hasattr(self, "_cached_listings"):
            self._cached_listings = {}
        if obj.pk not in self._cached_listings:
            self._cached_listings[obj.pk] = list(
                obj.user.listings.filter(is_available=True)
                .select_related("category", "seller")
                .order_by("-created_at")
            )
        return self._cached_listings[obj.pk]

    def get_listings_count(self, obj):
        return len(self._get_active_listings(obj))

    def get_listings(self, obj):
        listings = self._get_active_listings(obj)
        request = self.context.get("request")
        wishlisted_ids = set()
        if request and request.user.is_authenticated and listings:
            item_ids = [item.id for item in listings]
            wishlisted_ids = set(
                Wishlist.objects.filter(
                    user=request.user, item_id__in=item_ids
                ).values_list("item_id", flat=True)
            )
        serializer = ProfileListingSerializer(
            listings,
            many=True,
            context={"request": request, "wishlisted_ids": wishlisted_ids},
        )
        return serializer.data


class UserProfileUpdateSerializer(serializers.Serializer):
    first_name = serializers.CharField(
        max_length=150, required=False, allow_blank=True
    )
    last_name = serializers.CharField(
        max_length=150, required=False, allow_blank=True
    )
    bio = serializers.CharField(required=False, allow_blank=True)
    location = serializers.CharField(
        max_length=100, required=False, allow_blank=True
    )
    phone = serializers.CharField(
        max_length=20, required=False, allow_blank=True
    )
    line_id = serializers.CharField(
        max_length=50, required=False, allow_blank=True
    )
    avatar = serializers.ImageField(required=False, allow_null=True)
    remove_avatar = serializers.BooleanField(required=False, default=False)

    def update(self, instance, validated_data):
        user = instance.user
        UserProfile.objects.get_or_create(user=user)

        user_updated = False
        if "first_name" in validated_data:
            user.first_name = validated_data["first_name"].strip()
            user_updated = True
        if "last_name" in validated_data:
            user.last_name = validated_data["last_name"].strip()
            user_updated = True

        if "bio" in validated_data:
            instance.bio = validated_data["bio"].strip()
        if "location" in validated_data:
            instance.location = validated_data["location"].strip()
        if "phone" in validated_data:
            instance.phone = validated_data["phone"].strip()
        if "line_id" in validated_data:
            instance.line_id = validated_data["line_id"].strip()

        if validated_data.get("remove_avatar"):
            if instance.avatar:
                instance.avatar.delete(save=False)
            instance.avatar = None
        elif "avatar" in validated_data:
            avatar = validated_data["avatar"]
            if avatar is None:
                if instance.avatar:
                    instance.avatar.delete(save=False)
                instance.avatar = None
            else:
                instance.avatar = avatar

        instance.save()
        if user_updated:
            user.save(update_fields=["first_name", "last_name"])
        return instance
