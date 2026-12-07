from rest_framework import serializers

from .models import Category, Item, Wishlist


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class ItemSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        allow_null=True,
        required=False,
    )
    category_name = serializers.SerializerMethodField()
    seller_username = serializers.CharField(source="seller.username", read_only=True)
    condition_display = serializers.CharField(source="get_condition_display", read_only=True)
    image_url = serializers.SerializerMethodField()
    detail_url = serializers.SerializerMethodField()
    wishlisted = serializers.SerializerMethodField()

    class Meta:
        model = Item
        fields = [
            "id",
            "title",
            "description",
            "price",
            "condition",
            "condition_display",
            "category",
            "category_name",
            "seller_username",
            "image",
            "image_url",
            "is_available",
            "created_at",
            "detail_url",
            "wishlisted",
        ]
        read_only_fields = ["id", "seller_username", "created_at"]
        extra_kwargs = {
            "image": {"required": False, "allow_null": True},
        }

    def get_category_name(self, obj):
        return obj.category.name if obj.category else None

    def get_image_url(self, obj):
        if not obj.image:
            return None
        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(obj.image.url)
        return obj.image.url

    def get_detail_url(self, obj):
        request = self.context.get("request")
        path = f"/marketplace/{obj.id}/"
        return request.build_absolute_uri(path) if request else path

    def get_wishlisted(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return Wishlist.objects.filter(user=request.user, item=obj).exists()

    def validate_title(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Judul tidak boleh kosong.")
        return value

    def validate_description(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Deskripsi tidak boleh kosong.")
        return value

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Harga harus lebih besar dari 0.")
        return value

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["id"] = str(instance.id)
        data["category"] = str(instance.category_id) if instance.category_id else None
        data["created_at"] = instance.created_at.isoformat()
        return data


class WishlistSerializer(serializers.ModelSerializer):
    item = serializers.PrimaryKeyRelatedField(queryset=Item.objects.all())
    item_detail = ItemSerializer(source="item", read_only=True)

    class Meta:
        model = Wishlist
        fields = ["id", "item", "item_detail", "created_at"]
        read_only_fields = ["id", "created_at"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["id"] = str(instance.id)
        data["created_at"] = instance.created_at.isoformat()
        return data
